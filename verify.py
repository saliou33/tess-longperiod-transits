#!/usr/bin/env python3
"""Check the release against TESS data yourself.

For each chosen target this script downloads the public TESS light curves
from MAST and does two things.

1. Refits every catalogue and new transit listed in data/transit_times.csv,
   using a trapezoid on a local quadratic baseline, and compares the result
   with the table.
   - PASS: mid-time within 3 sigma + 10 min, and depth within 25 %.
2. With --aliases, redoes the alias test. The data are flattened with a
   biweight filter over a window of 3 x T14 (at least 1 d). For each
   period P = S/n, every predicted transit that falls in the data, other than
   the measured events, is checked. An alias dies if one of those transits is
   more than 4 sigma shallower than the template, with
   sigma = red noise (+) 15 % of the depth.
   - PASS: the surviving periods equal data/periods.csv (all rows: the
     `status` column then says which of them the later audit still allows).
   Predicted transits that fall on cadences with a quality flag are tested
   separately, on the raw flux, and printed. v1.0 skipped them silently.

Products, best first in each sector: SPOC 2-min PDCSAP, TESS-SPOC FFI
PDCSAP, QLP SYS_RM_FLUX.

Usage:
  python verify.py --tic 300394149
  python verify.py --random 5 --aliases
  python verify.py --all
Needs: numpy scipy pandas astropy astroquery wotan (pip install -r requirements.txt)
"""
import argparse, sys, time, urllib.request
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
CACHE = HERE / "cache"


def products(tic):
    from astroquery.mast import Observations
    for i in range(4):
        try:
            obs = Observations.query_criteria(target_name=str(tic), dataproduct_type="timeseries"); break
        except Exception:
            if i == 3: raise
            time.sleep(15 * (i + 1))
    out = []
    for r in obs:
        u, p = str(r["dataURL"]), r["provenance_name"]
        if p == "SPOC" and u.endswith("-s_lc.fits"): out.append(("SPOC2m", u))
        elif p == "TESS-SPOC" and u.endswith("_lc.fits"): out.append(("TESS-SPOC", u))
        elif p == "QLP" and u.endswith("_llc.fits"): out.append(("QLP", u))
    return out


def read(path, prod):
    from astropy.io import fits
    with fits.open(path) as h:
        d = h[1].data; s = int(h[0].header["SECTOR"]); cols = d.columns.names
        col = ("SYS_RM_FLUX" if "SYS_RM_FLUX" in cols else "KSPSAP_FLUX") if prod == "QLP" else "PDCSAP_FLUX"
        t = np.array(d["TIME"], float); f = np.array(d[col], float); q = np.array(d["QUALITY"])
        ok = np.isfinite(t) & np.isfinite(f) & (q == 0) & (f > 0)
        r = np.array(d["SAP_FLUX"], float); k = np.isfinite(t) & np.isfinite(r) & (r > 0)     # every cadence, flagged ones too
        return s, dict(t=t[ok], f=f[ok] / np.nanmedian(f[ok]), prod=prod, detrended=col == "KSPSAP_FLUX", ta=t[k], fa=r[k] / np.nanmedian(r[k]))


def load(tic):
    d = CACHE / str(tic); d.mkdir(parents=True, exist_ok=True)
    rank = {"SPOC2m": 0, "TESS-SPOC": 1, "QLP": 2}; best = {}
    for prod, uri in products(tic):
        f = d / uri.split("/")[-1]
        if not f.exists():
            try:
                with urllib.request.urlopen("https://mast.stsci.edu/api/v0.1/Download/file?uri=" + uri, timeout=120) as r:
                    f.write_bytes(r.read())
            except Exception:
                continue
        try:
            s, x = read(f, prod)
        except Exception:
            continue
        if len(x["t"]) < 200: continue
        key = (rank[prod], x["detrended"])
        if s not in best or key < (rank[best[s]["prod"]], best[s]["detrended"]):
            best[s] = x
    return best


def trap(t, tc, depth, t14, t12):
    x = np.abs(t - tc); t12 = np.clip(t12, 1e-3, t14 / 2)
    return 1 - depth * np.where(x <= t14 / 2 - t12, 1.0, np.clip((t14 / 2 - x) / t12, 0, 1))


def local(t, f, tc, half, span=1.2):
    w = np.abs(t - tc) < half + span; tt, ff = t[w], f[w]; o = np.abs(tt - tc) > half
    if o.sum() < 20 or (tt[o] < tc).sum() < 8 or (tt[o] > tc).sum() < 8: return None
    c = np.polyfit(tt[o] - tc, ff[o], 2)
    return tt, ff / np.polyval(c, tt - tc)


def fit_event(t, f, tc0, dur_h, depth0):
    from scipy.optimize import least_squares
    lo = local(t, f, tc0, max(dur_h / 24, 0.15))
    if lo is None: return None
    tt, ff = lo; best = None
    for k in (0.8, 1.0, 1.25):
        p0 = [tc0, max(depth0, 1e-4), dur_h / 24 * k, dur_h / 240]
        try:
            r = least_squares(lambda p: trap(tt, *p) - ff, p0, bounds=([tc0 - 0.15, 0, 0.03, 0.001], [tc0 + 0.15, 0.5, 1.5, 0.75]))
        except Exception:
            continue
        if best is None or r.cost < best.cost: best = r
    if best is None: return None
    cov = np.linalg.pinv(best.jac.T @ best.jac) * 2 * best.cost / max(len(tt) - 4, 1)
    return dict(tc=best.x[0], tc_err=np.sqrt(abs(cov[0, 0])), depth=best.x[1], t14=best.x[2])


def red_err(t, f, width):
    nb = np.floor((t - t[0]) / width).astype(int); cnt = np.bincount(nb); sm = np.bincount(nb, f)
    ok = cnt >= max(3, 0.5 * np.median(cnt[cnt > 0])); mu = sm[ok] / cnt[ok]
    return 1.4826 * np.median(np.abs(mu - np.median(mu))) if ok.sum() > 8 else np.nan


def alias_test(data, T0, S, depth, t14, exclude, pmin=1.0, nmax=400):
    from wotan import flatten
    for x in data.values():
        x["fl"] = flatten(x["t"], x["f"], method="biweight", window_length=max(1.0, 3 * t14), break_tolerance=0.5)
        x["err"] = red_err(x["t"][np.isfinite(x["fl"])], x["fl"][np.isfinite(x["fl"])], 0.8 * t14)
    alive = []
    for n in range(1, nmax + 1):
        P = S / n
        if P < pmin: break
        worst = 0.0
        for x in data.values():
            t, f = x["t"], x["f"]; cad = np.median(np.diff(t))
            for k in range(int(np.ceil((t[0] - T0) / P)), int(np.floor((t[-1] - T0) / P)) + 1):
                tc = T0 + k * P
                if any(abs(tc - e) < 0.5 for e in exclude): continue
                if (np.abs(t - tc) < 0.4 * t14).sum() * cad < 0.48 * t14: continue
                lo = local(t, f, tc, 0.75 * t14)
                if lo is None: continue
                tt, ff = lo; m = np.abs(tt - tc) < 0.4 * t14
                if m.sum() < 3: continue
                worst = max(worst, (depth - (1 - ff[m].mean())) / np.hypot(x["err"], 0.15 * depth))
        if worst <= 4: alive.append(P)
    return alive


def flagged_test(data, T0, periods, depth, t14, exclude):
    """Predicted transits that only flagged cadences cover: (P, sector, time, depth, sigma, missing sigma)."""
    out = []
    for P in periods:
        for s, x in data.items():
            t, f, ta, fa = x["t"], x["f"], x["ta"], x["fa"]; cad = np.median(np.diff(t))
            for k in range(int(np.ceil((ta[0] - T0) / P)), int(np.floor((ta[-1] - T0) / P)) + 1):
                tc = T0 + k * P
                if any(abs(tc - e) < 0.5 for e in exclude): continue
                if (np.abs(t - tc) < 0.4 * t14).sum() * cad >= 0.48 * t14: continue            # good cadences cover it: alias_test
                if (np.abs(ta - tc) < 0.4 * t14).sum() * np.median(np.diff(ta)) < 0.48 * t14: continue
                v = []
                for h in (0, -4, -3.2, -2.4, 2.4, 3.2, 4):                                     # the noise comes from the same stretch
                    lo = local(ta, fa, tc + h * t14, 0.75 * t14)
                    m = np.abs(lo[0] - tc - h * t14) < 0.4 * t14 if lo else np.array([])
                    v.append(1 - lo[1][m].mean() if m.sum() > 2 else np.nan)
                near = np.array(v[1:])[np.isfinite(v[1:])]
                if not np.isfinite(v[0]) or len(near) < 3: continue
                sig = np.hypot(np.sqrt(np.mean(near ** 2)), 0.15 * depth)
                if sig < depth: out.append((P, s, tc, v[0], sig, (depth - v[0]) / sig))
    return out


def check(tic, C, T, P, aliases):
    row = C.loc[tic]; ev = T[T.tic == tic]
    print(f"\nTIC {tic} ({row.catalogue_id}), category {row.category}, confidence {row.confidence}")
    data = load(tic)
    if not data:
        print("  no light curves downloaded"); return False
    ok_all = True
    tmpl_d, tmpl_t14 = row.template_depth_ppm * 1e-6, row.template_t14_h / 24
    for e in ev.itertuples():
        if e.kind not in ("catalogue", "new"): continue
        x = next((x for x in data.values() if x["t"][0] - 0.3 < e.tc < x["t"][-1] + 0.3), None)
        if x is None:
            print(f"  {e.kind:9s} BTJD {e.tc:.4f}: no data downloaded"); ok_all = False; continue
        r = fit_event(x["t"], x["f"], e.tc, tmpl_t14 * 24, tmpl_d)
        if r is None:
            print(f"  {e.kind:9s} BTJD {e.tc:.4f}: fit failed"); ok_all = False; continue
        dt = (r["tc"] - e.tc) * 1440; tol = 3 * np.hypot(e.tc_err, r["tc_err"]) * 1440 + 10
        dr = r["depth"] * 1e6 / e.depth_ppm
        ok = abs(dt) < tol and 0.75 < dr < 1.25; ok_all &= ok
        print(f"  {e.kind:9s} S{int(e.sector)} {x['prod']:9s} BTJD {e.tc:.4f}: dt {dt:+6.1f} min (tol {tol:.0f}), depth {r['depth']*1e6:6.0f} / {e.depth_ppm:6.0f} ppm  {'PASS' if ok else 'FAIL'}")
    if aliases and np.isfinite(row.spacing_d):
        use = ev[ev.kind.isin(["catalogue", "catalogue_epoch_only", "new"])]
        got = alias_test(data, use.tc.min(), row.spacing_d, tmpl_d, tmpl_t14, list(use.tc))
        want = sorted(P[P.tic == tic].period_d)
        same = len(got) == len(want) and np.allclose(sorted(got), want, rtol=1e-4)
        ok_all &= same
        print(f"  aliases: {len(got)} survive here, {len(want)} in periods.csv  {'PASS' if same else 'DIFFERENT'}")
        st = P[P.tic == tic].status.value_counts().to_dict(); print("  after the audit:", ", ".join(f"{v} {k}" for k, v in st.items()))
        for p, s, tc, d, sg, z in flagged_test(data, use.tc.min(), want, tmpl_d, tmpl_t14, list(use.tc)):
            if z > 4 or d > 0.5 * tmpl_d: print(f"  flagged cadences S{s} BTJD {tc:.3f}, P = {p:.4f} d: depth {d*1e6:.0f} +- {sg*1e6:.0f} ppm  {'MISSING' if z > 4 else 'dip seen'}")
    return ok_all


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tic", type=int, action="append"); ap.add_argument("--random", type=int)
    ap.add_argument("--all", action="store_true"); ap.add_argument("--aliases", action="store_true")
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    C = pd.read_csv(DATA / "candidates.csv").set_index("tic"); T = pd.read_csv(DATA / "transit_times.csv")
    P = pd.read_csv(DATA / "periods.csv")
    tics = a.tic or (list(C.index) if a.all else list(np.random.default_rng(a.seed).choice(
        C[C.category != "inconsistent"].index, a.random or 3, replace=False)))
    res = {int(t): check(int(t), C, T, P, a.aliases) for t in tics}
    print(f"\n{sum(res.values())}/{len(res)} targets pass")
    sys.exit(0 if all(res.values()) else 1)


if __name__ == "__main__":
    main()
