# Changelog

## 1.2 (December 2026)

Samarth Yallapragada, who was fitting the same star, told us that two of our durations for TIC 456769317 were too long. That was right, so every dip in the list has been measured again.

**What was wrong**

The first fit took the trend of the star from 1.2 d on each side of a dip, fixed it, and only then fitted the dip. Where the star itself varies, or another dip lies close by, one simple curve cannot follow 2.4 d of data, and the dip came out too long or too short. For TIC 456769317 the dip at BTJD 4341.43 was listed at 4.85 h; it lasts about 3.6 h.

**How much it matters**

- Most values hold. Of the 504 dips, 458 change by less than 10 % in duration, 33 by 10 to 20 %, and 13 by more than 20 %.
- Mid-times move by less than 4 min for 95 % of the dips, and by more than 10 min for 8 of them.
- **No verdict changes, and the list of allowed periods is the same.**
- The next shared transit moves by 1 min for the typical target. It moves by more than 3 of the old errors for three: TIC 397986100 (91 min), 231340540 (66 min) and 22442522 (9 min).

**What changed**

- The trend and the dip are fitted together, on 0.5 d on each side or one duration if that is longer (METHOD.md, section 12).
- `transit_times.csv`: new values of `tc`, `depth_ppm` and `t14_h`, and new columns for their errors and for the width at half depth. The old values stay in `tc_v11`, `depth_ppm_v11` and `t14_h_v11`.
- Errors now include the choice of window and trend, so they are larger. Those of 1.1 were too small.
- `candidates.csv` and `periods.csv`: spacings, periods and dates follow the new mid-times.
- `verify.py` uses the new fit and also checks the durations. The fit is in `dipfit.py`.

**What did not change**

- `template_depth_ppm` and `template_t14_h` are still those of the first fit, because the search and the period test used them.
- Repeated with the new template, the period test gives the same list for all but three targets:
  - TIC 98794593 would keep 6 more short periods (S/17, 34, 51, 68, 82 and 85), on a test that moves from 4.2σ to 3.8σ.
  - TIC 389968073 is a binary whose period comes from Gaia.
  - TIC 300394149 would lose its only period, at 4.0σ, because the transit predicted at BTJD 3014.88 looks shallow in TESS-SPOC data. It lies at the start of Sector 63, where that product bends. QLP shows a dip of the expected depth at that time, so the period stays.

## 1.1 (December 2026)

Version 1.0 had serious mistakes. We found them on 23 December 2026, when we checked the results again with separate code before sending anything to ExoFOP. Nothing had been submitted.

**What was wrong**

1. **Dates.** In `candidates.csv`, all 106 dates in `next_common_bjd_tdb` were rounded to 10 days (2461425.84 was written 2.46143e+06). One number format was used for the whole table. The UTC column, `periods.csv` and `transit_times.csv` were right.
2. **Binary stars listed as candidates.** 62 of the 130 targets are binary stars. We had not looked at the Gaia orbit tables, although they were public. They give an orbit with the period of the dips for 52 of the 62. Of the 38 results we called high-confidence, 19 are binaries.
3. **Period lists that ignored part of the data.** The test skipped predicted transits on cadences with a quality flag, and did not say so. It also never asked whether each period explains the other dips in the data, most of them in sectors before 70, where we did not search. Those dips shorten the list of 17 targets.
4. **A literature check that was too narrow.** It missed McBee 2026 (RNAAS 10, 347), who had already shown that two of our 38 targets are binaries.

**What changed**

- Dates have six decimals.
- Each target has a verdict: 62 `binary`, 6 `confirmed_planet`, 33 `candidate`, 25 `doubtful`, 4 `no_period`.
- Of the 38 high-confidence results, 11 remain planet candidates. Of the 13 with a single period, 4 survive.
- Of the 1 508 listed periods, 453 are still allowed and 24 are in doubt. The others stay in `periods.csv` with the reason.
- New columns for the Gaia orbit, the signs of a companion and the verdict. New tables `epoch_checks.csv` and `other_dips.csv`.
- `verify.py` also tests the flagged cadences. `tests/test_data.py` fails on the v1.0 tables.

**What did not change**

- The new dips. The second fit confirms 283 of the 284, and the last one could not be measured.
- The event times in `transit_times.csv` and the periods and dates in `periods.csv`.

## 1.0 (20 December 2026)

First release. Do not use its `candidates.csv`.
