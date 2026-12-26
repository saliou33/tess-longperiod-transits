# New TESS transits of published long-period candidates

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25450516.svg)](https://doi.org/10.5281/zenodo.25450516)

Many TESS planet candidates were published with only one or two transits, so their orbital periods are unknown. This release takes every such candidate we could find (663 targets) and searches the newer TESS sectors (70–106, observed 2023–2026) for more transits.

A new transit was found for 130 of them. **Most of those 130 are not planet candidates any more: 62 are binary stars, and 33 remain as planet candidates.** The table below gives the full count.

For each target the release gives:

- the new transit times;
- the periods that are still allowed, and why the others are not;
- the next date on which all allowed periods predict a transit, with its uncertainty;
- what Gaia, the literature and the older TESS sectors say about a stellar companion.

**Version 1.2 (December 2026) measures every dip again.** Some durations were too long or too short: 46 of 504 change by more than 10 %. No verdict and no list of allowed periods changes.

**Version 1.1 (December 2026) corrected version 1.0. Please do not use the v1.0 tables:** most of the dates in its `candidates.csv` are rounded to 10 days, and it listed binary stars as candidates. See [CHANGELOG.md](CHANGELOG.md).

## Verdicts (`audit_verdict`)

| Verdict | Targets | Meaning |
|---|---|---|
| `binary` | 62 | An eclipsing binary star. For 52 of them Gaia DR3 or DR4 gives an orbit with the period of the dips. The other 10 show a second set of eclipses or are in an eclipsing-binary list, a paper or a public ExoFOP note. |
| `confirmed_planet` | 6 | A published planet with a known period (TOI-2447 b, TOI-2589 b, TOI-5153 b, HD 21520 b, HD 148797 c), or the two planets of TOI-6695. |
| `candidate` | 33 | Still a planet candidate. We found no sign of a stellar companion. |
| `doubtful` | 25 | Signs of a companion or a blend, or dips that no listed period explains. The reason is in `companion_evidence`. |
| `no_period` | 4 | The dips do not form one periodic signal. |

Of the 33 candidates, 22 have one period left. For 19 of the 33 a period had already been posted on ExoFOP by others.

## What is in it

| File | Content |
|---|---|
| `data/candidates.csv` | One row for each of the 130 targets with a new transit that passed every check: verdict, Gaia orbit, signs of a companion, category, confidence, flags, new transit times, depth and duration against the earlier events, surviving periods (min, max, count), common spacing, next shared transit (BJD_TDB, UTC, ± minutes), periods posted on ExoFOP and how they relate to ours, and TESS EB catalogue and VSX matches. |
| `data/transit_times.csv` | Every event (506 rows). Kinds: `catalogue` (an earlier event refitted in TESS data), `catalogue_epoch_only` (no usable data), `new`, and `new_set_aside_coincident` (a dip that passed the per-target checks but coincides with another target's trigger, so it is not used). |
| `data/periods.csv` | The 1 508 periods that passed the first test, with their errors, the first transit after 2027-01-01, and a `status`: 453 are still `allowed` and 24 are `questioned`. |
| `data/epoch_checks.csv` | Every predicted transit that TESS covered, for every listed period: depth, noise, and whether it rests on good or flagged cadences. |
| `data/other_dips.csv` | Dips found in all sectors that are not among the listed events. |
| `data/targets_searched.csv` | All 663 targets searched, with sector counts and whether they reached the table. |
| `figures/TIC<tic>.png` | Each earlier event (blue), new transit (orange) and set-aside dip (grey), on the same scale, in 30-min bins. |
| `figures/fig1.pdf` | The summary figure of the research note. Rebuild it with `make_figure.py`. |
| `dipfit.py` | The fit of one dip: time, depth and duration, with errors. Used by `verify.py`. |
| `verify.py` | Re-downloads the TESS light curves and checks the table yourself (see below). |
| `tests/test_data.py` | Checks the tables against themselves. It fails on short dates and on a period that contradicts the data without a flag. |
| `METHOD.md` | The full method, every threshold, and what it cannot do. |

### New columns in v1.1

| Column | Content |
|---|---|
| `gaia_binary`, `gaia_period_d`, `gaia_period_err_d`, `gaia_source`, `gaia_k_km_s`, `gaia_period_matches` | The Gaia DR3 or DR4 orbit of the star, its table, its velocity amplitude, and whether the period is that of the dips. For 5 of the 57 stars with an orbit it is not. |
| `companion_evidence` | Every sign of a stellar companion or a blend, in words. |
| `audit_period_d`, `audit_period_from` | The period, when one can be given, and what it rests on. |
| `n_periods`, `n_periods_questioned`, `n_periods_v1` | Periods allowed, periods in doubt, and the number listed in v1.0. |

`status` in `periods.csv` is one of these. `contradiction` names the test that failed.

| Status | Meaning |
|---|---|
| `allowed` | Nothing we have contradicts it. |
| `questioned` | A covered transit is missing, but only on flagged cadences or only in the second test. |
| `excluded_other_dip` | It does not explain a dip of the same depth in another sector. |
| `excluded_gaia_orbit`, `excluded_eclipses`, `excluded_published_orbit` | The period of the system is known, and it is another one. |

### New columns in v1.2 (`transit_times.csv`)

| Column | Content |
|---|---|
| `depth_err_ppm`, `t14_err_h` | Errors of the depth and of the duration. `tc_err` is new too, and larger than before. |
| `half_depth_width_h`, `half_depth_width_err_h` | Width of the dip at half its depth. It depends less on the model than `t14_h`. |
| `tc_v11`, `depth_ppm_v11`, `t14_h_v11` | The values of version 1.1. |

### Categories (`category`)

These are the labels of the first search, kept so that v1.0 can be compared. Use `audit_verdict` instead.

| Category | Targets | Meaning |
|---|---|---|
| `solved` | 14 | One period left after the first test, and nothing posted on ExoFOP. |
| `narrowed` | 40 | Several periods left after the first test. |
| `period_on_exofop` | 42 | A posted period is among the periods we kept. These are the blind check. |
| `conflicts_with_exofop` | 3 | A posted period is not among ours. Flagged, not claimed. |
| `known_eb` | 7 | The TESS EB catalogue or an eclipsing VSX star has a period that fits one of ours. |
| `no_period_survives` | 24 | The first test excluded every period. The audit shows why for 20 of them: 16 are binaries, 1 is a two-planet system, and 3 have dips whose depth or spacing changes. |

### Confidence and flags

`confidence` is `high` when the target has none of the flags below except `some_hits_set_aside_coincident`. It is `medium` otherwise, and `rejected` for `no_period_survives`.

| Flag | Meaning |
|---|---|
| `template_from_catalogue` | The earlier events could not be refitted in TESS data, so the catalogue depth and duration are used instead. |
| `snr_below_10` | The strongest new transit has SNR below 10. |
| `depth_ratio_outside_0.75_1.33` | The new depth does not match the earlier events within that ratio. |
| `baseline_ramp`, `partial_transit` | The eye check found the new transit sitting on a trend, or cut by a gap. |
| `qlp_detrended_flux` | A new transit is measured only in spline-detrended QLP flux. |
| `some_hits_set_aside_coincident` | At least one other dip was set aside; see `transit_times.csv`. |

`possible_eb` is set when the template depth is above 1 %, which is deep enough for an eclipsing binary rather than a planet. Nine of the 38 high-confidence `solved`/`narrowed` targets carry it: 7 are binaries and 2 are doubtful.

## Headline numbers

- **Searched:** 663 targets, 657 with data in the new sectors.
- **New transit found:** 130 targets have one that passes every check.
- **What they are:** 62 binaries, 6 stars with confirmed planets, 33 planet candidates, 25 doubtful, 4 with no period.
- **The 38 high-confidence results of v1.0:** 19 are binaries, 8 are doubtful, and **11 remain planet candidates**.
- **Single periods:** v1.0 gave one period for 13 of those 38. Of the 13, 6 are binaries, 3 are doubtful and **4 survive**: TIC 300394149, 85668557, 1504460 and 218977148. Two more candidates now have one period because older dips settle it: TIC 451134562 (24.118 d) and 381553868 (23.009 d).
- **Blind check:** for 50 targets a period of the same object was already posted. The search never used these periods.
  - **45 agree:** the posted period is among our surviving periods, and in 18 of these it is the only one left.
  - **3 rejected by our alias test:** the posted period divides our spacing, but the test excludes it. So the 4σ rule can exclude a true period: up to 3 cases in 50.
  - **2 are multiples of one of our periods:** our new transit falls between two posted transits.

## Check it yourself

```bash
pip install -r requirements-lock.txt         # the exact versions; requirements.txt gives the minimum ones
python tests/test_data.py                    # the tables against themselves, no download
python verify.py --tic 300394149             # refit every listed event of one target
python verify.py --random 5 --aliases        # five random targets, and redo the alias test
```

`verify.py` downloads the public light curves from MAST, refits every catalogue and new transit, and compares the results with the table. With `--aliases` it also repeats the period test. It prints PASS or FAIL for each event, and lists the predicted transits that only flagged cadences cover.

## Credit: where the candidates come from

Every candidate here was found by someone else first. This release adds only the newer-sector transits and the period test. Please cite the original source of any candidate you use (`source` and `catalogue_id` columns):

- **Hawthorn et al. 2024**, MNRAS 528, 1841 ([arXiv:2310.17268](https://arxiv.org/abs/2310.17268)): TESS duotransit candidates. Rows with `catalogue_id` HW24-<n> are their candidate n.
- **ExoFOP-TESS community TOIs (CTOIs)** and **TOIs** with no period ([exofop.ipac.caltech.edu/tess](https://exofop.ipac.caltech.edu/tess/)). The uploader is named on each target's ExoFOP page. The lists include the TESS Single Transit Planet Candidate working group (TSTPC), Planet Hunters TESS, WINE, Salinas et al. 2025 (MNRAS, doi:10.1093/mnras/staf347), in-house single-transit finders, and the TESS Science Office.

This work uses TESS data from MAST (SPOC: Jenkins et al. 2016; TESS-SPOC: Caldwell et al. 2020; QLP: Huang et al. 2020; Kunimoto et al. 2021), the TESS EB catalogue (Prša et al. 2022), AAVSO VSX, ExoFOP-TESS, the NASA Exoplanet Archive, and Gaia DR3 and DR4 (ESA/Gaia/DPAC).

## How this was made

Serigne Saliou Lo directed the work and is responsible for the results. The searches, programs and text were made
with AI assistance (Claude, Anthropic). The tables were checked by an independent second pass and by the scripts above; a reader found two wrong durations in v1.1, see the changelog. This release has not been peer-reviewed.

## Contact

Serigne Saliou Lo, saliou@zaleo.dev, ORCID [0009-0002-6889-5042](https://orcid.org/0009-0002-6889-5042). Corrections and new transits are welcome as issues.

## Licence

- **Data** (`data/`, `figures/`): [CC BY 4.0](LICENSE-DATA).
- **Code** (`*.py`): [Apache-2.0](LICENSE).

## How to cite

Lo, S. S. 2026, *New TESS transits of published long-period candidates*, v1.2, Zenodo, [10.5281/zenodo.25637562](https://doi.org/10.5281/zenodo.25637562). The reference is in `CITATION.cff`. The DOI at the top, [10.5281/zenodo.25450516](https://doi.org/10.5281/zenodo.25450516), always leads to the latest version. Please also cite the original source of each candidate you use.

## Status

Only the timing of TOI-7602 has been posted on ExoFOP; nothing else in this release has been submitted there. These are timing results for candidates that others found.
