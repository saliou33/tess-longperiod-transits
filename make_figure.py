#!/usr/bin/env python3
"""Figure 1 of the research note, from data/ only (no light curves needed).

(a) Surviving periods of every target whose new transits leave at least one
    period, sorted by shortest period. Orange: solved or narrowed, high
    confidence; light orange: medium; grey: a period is already on ExoFOP;
    black crosses: the ExoFOP period.
(b) Periods already posted on ExoFOP or the Exoplanet Archive against the
    nearest period our blind search kept, coloured by how they relate.
Usage: python make_figure.py  ->  figures/fig1.pdf, figures/fig1.png
"""
import re
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

H = Path(__file__).resolve().parent
C = pd.read_csv(H / "data/candidates.csv"); P = pd.read_csv(H / "data/periods.csv")
C = C[C.n_periods > 0].sort_values("period_min_d").reset_index(drop=True)


def posted(s):
    return [float(m) for m in re.findall(r"\s([0-9.]+)(?:;|$)", " " + str(s))] if isinstance(s, str) else []


fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 3.6), gridspec_kw=dict(width_ratios=[1.6, 1]))
for i, r in C.iterrows():
    ps = P[P.tic == r.tic].period_d
    if r.category == "period_on_exofop": col = "0.6"
    elif r.category in ("solved", "narrowed") and r.confidence == "high": col = "#d9480f"
    elif r.category in ("solved", "narrowed"): col = "#ffa94d"
    else: col = "0.85"
    a.plot(ps, np.full(len(ps), i), "|", color=col, ms=3.5, mew=0.8)
    for v in posted(r.exofop_periods_matching):
        a.plot(v, i, "x", color="k", ms=2.5, mew=0.6)
a.set_xscale("log"); a.set_xlabel("allowed period (d)"); a.set_ylabel("target (sorted by shortest period)")
a.set_xlim(1, 4000); a.set_ylim(-1, len(C)); a.set_yticks([])
from matplotlib.lines import Line2D
a.legend([Line2D([], [], marker="|", ls="", color=c, ms=8, mew=1.5) for c in ("#d9480f", "#ffa94d", "0.6", "0.85")] + [Line2D([], [], marker="x", ls="", color="k")],
         ["new: high confidence", "new: medium", "period already on ExoFOP", "known EB or ExoFOP conflict", "ExoFOP period"], fontsize=6.5, loc="upper left", frameon=False)
a.set_title("(a) periods left after the new transits", fontsize=8, loc="left")

col = {"agrees": "#2b8a3e", "divides_spacing_but_rejected_by_alias_test": "#c92a2a", "posted_period_is_multiple_of_ours": "#1971c2"}
lab = {"agrees": "among our periods", "divides_spacing_but_rejected_by_alias_test": "rejected by our alias test",
       "posted_period_is_multiple_of_ours": "multiple of one of ours"}
A = pd.read_csv(H / "data/candidates.csv")
seen = set()
for r in A[A.exofop_relation.notna()].itertuples():
    rels = r.exofop_relation.split(";")
    rel = next((x for x in rels if x in col), None)
    if rel is None: continue
    vs = posted(r.exofop_periods_matching) if rel == "agrees" else posted(r.exofop_periods_other)
    ours = P[P.tic == r.tic].period_d.values
    for v in vs[:1]:
        near = ours[np.argmin(abs(np.log(ours / v)))] if len(ours) else r.spacing_d if np.isfinite(r.spacing_d) else np.nan
        if not np.isfinite(near): continue
        b.plot(v, near, "o", ms=3.5, color=col[rel], label=None if rel in seen else lab[rel]); seen.add(rel)
b.plot([1, 4000], [1, 4000], color="0.7", lw=0.6, zorder=0)
b.set_xscale("log"); b.set_yscale("log"); b.set_xlim(3, 3000); b.set_ylim(3, 3000)
b.set_xlabel("posted period (d)"); b.set_ylabel("nearest period we kept (d)")
b.legend(fontsize=6.5, frameon=False, loc="upper left"); b.set_title("(b) blind check against posted periods", fontsize=8, loc="left")
for ax in (a, b): ax.tick_params(labelsize=7); ax.xaxis.label.set_size(8); ax.yaxis.label.set_size(8)
fig.tight_layout(); (H / "figures").mkdir(exist_ok=True)
fig.savefig(H / "figures/fig1.pdf"); fig.savefig(H / "figures/fig1.png", dpi=200)
print("wrote figures/fig1.pdf, figures/fig1.png")
