# New TESS transits of published long-period candidates

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25450517.svg)](https://doi.org/10.5281/zenodo.25450517)

Many TESS planet candidates were published with only one or two transits, so their orbital periods are unknown. This release takes every such candidate we could find (663 targets) and searches the newer TESS sectors (70–106, observed 2023–2026) for more transits.

For each target where a new transit passes every check, the release gives:

- the new transit times;
- the periods that are still allowed once every TESS sector is taken into account;
- the next date on which all of those periods predict a transit, with its uncertainty.

Data release of 20 December 2026. ExoFOP and the NASA Exoplanet Archive were checked live that day.

## What is in it

| File | Content |
|---|---|
| `data/candidates.csv` | One row for each of the 130 targets with a new transit that passed every check: category, confidence, flags, new transit times, depth and duration against the earlier events, surviving periods (min, max, count), common spacing, next shared transit (BJD_TDB, UTC, ± minutes), periods posted on ExoFOP and how they relate to ours, and TESS EB catalogue and VSX matches. |
| `data/transit_times.csv` | Every event (506 rows). Kinds: `catalogue` (an earlier event refitted in TESS data), `catalogue_epoch_only` (no usable data), `new`, and `new_set_aside_coincident` (a dip that passed the per-target checks but coincides with another target's trigger, so it is not used). |
| `data/periods.csv` | Every surviving period with its error and the first transit after 2027-01-01 (1 508 rows). |
| `data/targets_searched.csv` | All 663 targets searched, with sector counts and whether they reached the table. |
| `figures/TIC<tic>.png` | Each earlier event (blue), new transit (orange) and set-aside dip (grey), on the same scale, in 30-min bins. |
| `figures/fig1.pdf` | The summary figure of the research note. Rebuild it with `make_figure.py`. |
| `paper/` | A draft Research Note of the AAS describing the release. Not submitted. |
| `verify.py` | Re-downloads the TESS light curves and checks the table yourself (see below). |
| `METHOD.md` | The full method, every threshold, and what it cannot do. |

### Categories (`category`)

| Category | Targets | Meaning |
|---|---|---|
| `solved` | 14 | One period left, and nothing is posted on ExoFOP. |
| `narrowed` | 40 | Several periods left, fewer than before. |
| `period_on_exofop` | 42 | A posted period is among the periods we kept. These are the blind check. |
| `conflicts_with_exofop` | 3 | A posted period is not among ours. Flagged, not claimed. |
| `known_eb` | 7 | The TESS EB catalogue or an eclipsing VSX star has a period that fits one of ours. |
| `no_period_survives` | 24 | Every period is excluded by TESS data. The new dip and the earlier events do not form one periodic signal. |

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

`possible_eb` is set when the template depth is above 1 %, which is deep enough for an eclipsing binary rather than a planet. Nine of the 38 high-confidence `solved`/`narrowed` targets carry it. For these the release reports timing only.

## Headline numbers

- **Searched:** 663 targets, 657 with data in the new sectors.
- **New transit found:** 130 targets have one that passes every check.
- **High-confidence results:** 38 targets are `solved` or `narrowed` with high confidence. Of these, 13 now have a single period and 25 have fewer possible periods.
- **Blind check:** for 50 targets a period of the same object was already posted. The search never used these periods.
  - **45 agree:** the posted period is among our surviving periods, and in 18 of these it is the only one left.
  - **3 rejected by our alias test:** the posted period divides our spacing, but the test excludes it. So the 4σ rule can exclude a true period: up to 3 cases in 50.
  - **2 are multiples of one of our periods:** our new transit falls between two posted transits.

## Check it yourself

```bash
pip install -r requirements.txt
python verify.py --tic 300394149             # refit every listed event of one target
python verify.py --random 5 --aliases        # five random targets, and redo the alias test
```

`verify.py` downloads the public light curves from MAST, refits every catalogue and new transit, and compares the results with the table. With `--aliases` it also repeats the period test. It prints PASS or FAIL for each event.

## Credit: where the candidates come from

Every candidate here was found by someone else first. This release adds only the newer-sector transits and the period test. Please cite the original source of any candidate you use (`source` and `catalogue_id` columns):

- **Hawthorn et al. 2024**, MNRAS 528, 1841 ([arXiv:2310.17268](https://arxiv.org/abs/2310.17268)): TESS duotransit candidates. Rows with `catalogue_id` HW24-<n> are their candidate n.
- **ExoFOP-TESS community TOIs (CTOIs)** and **TOIs** with no period ([exofop.ipac.caltech.edu/tess](https://exofop.ipac.caltech.edu/tess/)). The uploader is named on each target's ExoFOP page. The lists include the TESS Single Transit Planet Candidate working group (TSTPC), Planet Hunters TESS, WINE, Salinas et al. 2025 (MNRAS, doi:10.1093/mnras/staf347), in-house single-transit finders, and the TESS Science Office.

This work uses TESS data from MAST (SPOC: Jenkins et al. 2016; TESS-SPOC: Caldwell et al. 2020; QLP: Huang et al. 2020; Kunimoto et al. 2021), the TESS EB catalogue (Prša et al. 2022), AAVSO VSX, ExoFOP-TESS, and the NASA Exoplanet Archive.

## Contact

Serigne Saliou Lo, saliou@zaleo.dev, ORCID [0009-0002-6889-5042](https://orcid.org/0009-0002-6889-5042). Corrections and new transits are welcome as issues.

## Licence

- **Data** (`data/`, `figures/`): [CC BY 4.0](LICENSE-DATA).
- **Code** (`*.py`): [Apache-2.0](LICENSE).

## How to cite

Lo, S. S. 2026, *New TESS transits of published long-period candidates*, v1.0, Zenodo, doi:[10.5281/zenodo.25450517](https://doi.org/10.5281/zenodo.25450517). The same reference is in `CITATION.cff`. Please also cite the original source of each candidate you use.

## Status

Nothing in this release has been submitted to ExoFOP. These are timing results for known candidates; none of them is a confirmed planet.
