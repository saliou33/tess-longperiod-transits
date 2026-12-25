"""Mid-time, depth and duration of one dip: trapezoid (averaged over the exposure) and trend fitted together.

`final(t, f, tc, T0)` takes times in days, a normalised flux, a first guess of the mid-time and of the duration in days. It returns
p = (mid-time, depth, T14, share of T14 spent in one edge), e = errors from shifted residuals, sy = spread when the window (0.6 and 1.6 times)
and the trend (degree 1 and 3) are changed, h and he = the width at half depth and its error. Releases use SCALE * hypot(e, sy); see METHOD.md 12.
"""
import numpy as np
from scipy.optimize import least_squares
SCALE = 1.3


def dip(t,tc,d,T,k):  # k = share of T in one edge
    return d*np.clip((T/2-np.abs(t-tc))/(np.clip(k,1e-3,.5)*T),0,1)
def bins(t,f,w):
    k=np.floor((t-t[0])/w).astype(int); c=np.bincount(k); m=c>0; return np.bincount(k,t)[m]/c[m],np.bincount(k,f)[m]/c[m]
def expo(t,ex,n,p):
    if n<2: return 1-dip(t,*p)
    o=((np.arange(n)+.5)/n-.5)*ex; return 1-dip(t[:,None]+o,*p).mean(1)
def joint(t,f,tc,T0,side,order=2,shifts=30):
    w=np.abs(t-tc)<T0/2+side; t,f=t[w],f[w]
    if len(t)<20: return None
    ex=np.median(np.diff(t)); W=min(10/1440,T0/20)
    if ex<W*.8: t,f=bins(t,f,W); ex=W
    n=1 if ex<T0/60 else 5; s=T0/2+side; X=((t-tc)/s)[:,None]**np.arange(order+1)
    l,r=(t<tc-T0/2).sum()*ex,(t>tc+T0/2).sum()*ex
    if min(l,r)<.1: return None
    e=max(1.4826*np.median(np.abs(np.diff(f)))/2**.5,1e-6)
    def trend(p,ff): g=expo(t,ex,n,p)[:,None]*X; return g@np.linalg.lstsq(g,ff,rcond=None)[0]
    lo,hi=[tc-.25*max(T0,.2),1e-5,.3*T0,.01],[tc+.25*max(T0,.2),.7,2.0*T0,.5]
    L,H=np.array(lo),np.array(hi)
    def solve(ff,st):
        B=None
        for p in st:
            q=least_squares(lambda p:(ff-trend(p,ff))/e,np.clip(p,L+1e-3*(H-L),H-1e-3*(H-L)),bounds=(lo,hi),x_scale=[.01*T0,1e-3,.05*T0,.1],loss="soft_l1",f_scale=3)
            if B is None or q.cost<B.cost: B=q
        return B
    i=np.abs(t-tc)<T0/3
    if i.sum()<3: return None
    d0=max(np.median(f[~i])-np.median(f[i]),1e-4); b=solve(f,[[tc,d0,T0*a,k] for a in(.75,1,1.2) for k in(.08,.3)]); M=trend(b.x,f); res=f-M
    out=np.abs(res)>5*1.4826*np.median(np.abs(res)); res=np.where(out,0,res); R=[solve(M+np.roll(res,j),[b.x]).x for j in np.linspace(0,len(t),shifts+2,dtype=int)[1:-1]] if shifts else []
    err=np.std(R,0) if shifts else np.zeros(4); hw=[x[2]*(1-x[3]) for x in R]
    return dict(p=b.x,e=err,h=b.x[2]*(1-b.x[3]),he=np.std(hw) if shifts else 0,edge=bool(b.x[2]>hi[2]*.99 or b.x[2]<lo[2]*1.01),l=l,r=r)
def final(t,f,tc,T0,shifts=30):
    """Fit, start again from the answer, then the same with other windows and trends: their spread is part of the error."""
    s0=max(.5,T0); a=joint(t,f,tc,T0,s0,2,0)
    if a is None: s0=max(.3,.5*T0); a=joint(t,f,tc,T0,s0,2,0)
    if a is None: return None
    T1=float(np.clip(a["p"][2],.5*T0,1.6*T0)); s=max(.5,T1) if s0>=.5 else s0; a=joint(t,f,a["p"][0],T1,s,2,shifts)
    if a is None: return None
    V=[v for v in(joint(t,f,a["p"][0],T1,s*k,o,0) for k,o in((.6,2),(1.6,2),(1,1),(1,3))) if v]
    sy=lambda g:float(1.4826*np.median(np.abs(np.array([g(v) for v in V])-g(a)))) if V else 0.
    a["sy"]=[sy(lambda v,k=k:v["p"][k]) for k in range(3)]+[sy(lambda v:v["h"])]; return a
