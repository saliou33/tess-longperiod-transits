#!/usr/bin/env python3
"""Consistency tests for the tables. No download needed.

They fail on the two faults found in v1.0:
  1. dates written with too few digits (2461425.84 became 2.46143e+06);
  2. a period kept although TESS covered a predicted transit and saw nothing, or
     saw a dip that the period cannot explain, with no flag saying so.

Usage: python tests/test_data.py [folder with candidates.csv and periods.csv]   (or: pytest)
"""
import csv, math, re, sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
DATA = Path(sys.argv[1]) if __name__ == "__main__" and len(sys.argv) > 1 else HERE / "data"


def rows(name):
    p = DATA / name
    return list(csv.DictReader(open(p if p.exists() else HERE / "data" / name)))


C = {r["tic"]: r for r in rows("candidates.csv")}
P = defaultdict(list)
for _r in rows("periods.csv"):
    P[_r["tic"]].append(_r)


def status(r): return r.get("status") or "allowed"          # v1.0 had no status: every row was claimed as allowed
def jd(utc): return (datetime.strptime(utc, "%Y-%m-%d %H:%M") - datetime(2000, 1, 1, 12)).total_seconds() / 86400 + 2451545


def test_dates_have_full_precision():
    bad = []
    for name in ("candidates.csv", "periods.csv", "transit_times.csv", "epoch_checks.csv", "other_dips.csv"):
        for i, r in enumerate(rows(name), 2):
            for k, v in r.items():
                if "bjd" in k and v and not re.fullmatch(r"\d{7}\.\d{3,}", v):
                    bad.append(f"{name}:{i} {k}={v}")
    assert not bad, f"{len(bad)} dates with too few digits, e.g. {bad[:3]}"


def test_bjd_agrees_with_utc():
    bad = []
    for t, r in C.items():
        if r["next_common_bjd_tdb"] and abs(float(r["next_common_bjd_tdb"]) - 69.2 / 86400 - jd(r["next_common_utc"])) > 2 / 1440:
            bad.append(f"TIC {t}: {r['next_common_bjd_tdb']} is not {r['next_common_utc']}")
    for t in P:
        for r in P[t]:
            if abs(float(r["first_2027_bjd_tdb"]) - 69.2 / 86400 - jd(r["first_2027_utc"])) > 2 / 1440:
                bad.append(f"TIC {t} n={r['n']}")
    assert not bad, f"{len(bad)} dates disagree with their UTC, e.g. {bad[:3]}"


def test_shared_transit_is_shared():
    bad = []
    for t, r in C.items():
        for p in P[t]:
            if status(p) != "allowed" or not r["next_common_bjd_tdb"]: continue
            per = float(p["period_d"]); k = (float(r["next_common_bjd_tdb"]) - float(p["first_2027_bjd_tdb"])) / per
            if abs(k - round(k)) * per > 0.02: bad.append(f"TIC {t} P={per}")
    assert not bad, f"{len(bad)} periods miss the shared transit, e.g. {bad[:3]}"


def test_no_silent_contradiction_with_a_covered_epoch():
    flag = {(t, r["n"]): (status(r), r.get("contradiction") or "") for t in P for r in P[t]}; bad = []
    for e in rows("epoch_checks.csv"):
        st, why = flag.get((e["tic"], e["n"]), ("absent", ""))
        if st not in ("allowed", "questioned"): continue
        d0, s = float(C[e["tic"]]["template_depth_ppm"]), float(e["sigma_ppm"])
        if e["cadences"] == "flagged" and s >= d0: continue          # too noisy to say anything
        miss = (d0 - float(e["depth_ppm"])) / s
        assert abs(miss - float(e["missing_sigma"])) < 0.05 + 0.02 * abs(miss), e
        if miss > 4.02 and f"missing_transit_{e['cadences']}_cadences" not in why:
            bad.append(f"TIC {e['tic']} P={float(C[e['tic']]['spacing_d']) / int(e['n']):.3f} S{e['sector']} ({e['cadences']}) {miss:.1f} sigma")
    assert not bad, f"{len(bad)} covered epochs contradict a period that carries no flag, e.g. {bad[:3]}"


def test_no_silent_contradiction_with_another_dip():
    bad = []
    ev = defaultdict(list)
    for r in rows("transit_times.csv"):
        if r["kind"] != "new_set_aside_coincident": ev[r["tic"]].append((float(r["tc_err"]), float(r["tc"])))
    for d in rows("other_dips.csv"):
        t = d["tic"]
        if d["kind"] != "same_depth" or d["trusted"] != "True": continue
        if C[t].get("other_dips_fit_list") == "no" or C[t].get("audit_verdict") in ("binary", "confirmed_planet"): continue   # flagged in candidates.csv
        t0 = min(ev[t])[1]; tol = max(0.12, float(C[t]["template_t14_h"]) / 24 * 0.35)
        for p in P[t]:
            per = float(p["period_d"]); k = (float(d["tc_btjd"]) - t0) / per
            if status(p) == "allowed" and abs(k - round(k)) * per > tol: bad.append(f"TIC {t} P={per} dip {d['tc_btjd']}")
    assert not bad, f"{len(bad)} periods do not explain a dip of the same depth, e.g. {bad[:3]}"


def test_counts():
    for t, r in C.items():
        n = sum(status(p) == "allowed" for p in P[t])
        assert int(r["n_periods"]) == n, f"TIC {t}: n_periods {r['n_periods']} but {n} allowed rows"
    txt = (HERE / "README.md").read_text()
    for v in ("binary", "confirmed_planet", "candidate", "doubtful", "no_period"):
        n = sum(r.get("audit_verdict") == v for r in C.values())
        assert re.search(rf"\| `{v}` \| {n} \|", txt), f"README does not say {n} {v}"


def test_every_measured_dip_has_a_duration_with_an_error():
    n = 0
    for r in rows("transit_times.csv"):
        if r["kind"] == "catalogue_epoch_only": continue
        T, e, h = float(r["t14_h"]), float(r["t14_err_h"]), float(r["half_depth_width_h"]); n += 1
        assert 0 < e < T and T / 2 - 1e-6 <= h <= T and float(r["depth_err_ppm"]) > 0, r
        assert float(r["tc_v11"]) and abs(float(r["tc"]) - float(r["tc_v11"])) < 0.1, r
    assert n == 504, n


def test_mean_new_values_come_from_the_events():
    ev = defaultdict(list)
    for r in rows("transit_times.csv"):
        if r["kind"] == "new": ev[r["tic"]].append(float(r["t14_h"]))
    for t, r in C.items(): assert abs(sum(ev[t]) / len(ev[t]) - float(r["new_t14_h"])) < 0.006, t


if __name__ == "__main__":
    fail = 0
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            try: f(); print("PASS", name)
            except AssertionError as e: fail += 1; print("FAIL", name, "-", str(e)[:260])
    sys.exit(1 if fail else 0)
