# Changelog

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
