# Method

Every rule in sections 1 to 9 was fixed before any target was looked at. Section 11 describes the audit, which was done afterwards. The thresholds are the ones the code uses.

## 1. Input lists (fetched 20 Dec 2026)

| Source | Rows |
|---|---|
| Hawthorn et al. 2024, MNRAS 528, 1841: the duotransit tables of the arXiv:2310.17268v2 source | 85 |
| ExoFOP TOI table: TOIs with no period, or a comment saying single or duo transit; not FP/FA | 136 |
| ExoFOP CTOI table: CTOIs with no period; not FP/FA | 934 |

Cleaning removed:

- epochs outside BTJD 1300–4500;
- depths outside 300–100 000 ppm;
- durations outside 1–30 h;
- stars fainter than Tmag 13.5;
- TOIs that have since been given a period.

After cleaning, one row per TIC was kept, and each target had to be re-observed in sectors 70–106 according to tess-point. A rough noise model then had to predict a per-transit SNR of at least 6. That leaves **663 targets**.

## 2. Light curves

For each sector, the best available product:

1. SPOC 2-min PDCSAP;
2. TESS-SPOC FFI PDCSAP;
3. QLP `SYS_RM_FLUX` (systematics removed, not detrended).

QLP `KSPSAP_FLUX` is used only as a last resort and is flagged, because its spline can shave the long, shallow transits this search is about. Only cadences with quality flag 0 are kept.

## 3. Template

Each catalogue event that falls in TESS data is refitted. The model is a trapezoid times a quadratic baseline fitted out of transit, within ±1.2 d. The median depth and duration of these fits are the template. If no catalogue event could be refitted, the catalogue values are used and the target is flagged `template_from_catalogue`.

## 4. Search of the new sectors

Each sector from 70 onwards is processed as follows:

1. Flatten it with a biweight filter whose window is the larger of 3 × T14 and 1 d.
2. Scan it with a box of width T14 in steps of 10 min. The SNR is the box depth divided by the red-noise scatter of box-width means in that sector.

A trigger needs:

- SNR ≥ 7;
- a box depth between 0.5 and 2 × the template;
- at least 1 d of separation from any catalogue event.

## 5. Checks on each trigger

A trigger becomes a hit only if it passes all of these:

- a trapezoid refit with depth 0.6–1.6 × the template and T14 0.7–1.4 × the template;
- a shape test: flat shoulders, a symmetric dip, and no step;
- centroid (x, y) and background shifts with robust |z| < 5, measured against 300 random times in the same sector;
- at least 0.5 d from a data gap;
- for duotransits only: the hit must fall on one of the allowed periods (Δt/n) within 3σ + 1 h.

**Cross-target filter.** A hit is set aside if any other of the 663 targets triggers in the same sector within 0.15 d. A spacecraft event produces dips on many stars at once. The filter is deliberately conservative: it set aside 92 hits, including one that a direct test later showed to be real (TOI-7602). Set-aside dips stay in `transit_times.csv` as `new_set_aside_coincident` and are not used for periods.

## 6. Periods

The event times used are the catalogue events plus the kept hits. S is the largest spacing such that every event falls on a multiple of S within 1 h + 0.01 d. The allowed periods are S/n with P ≥ 1 d.

Each allowed period predicts transits in other sectors, and each predicted transit that falls in data is measured. The measurement is the mean of the flux in the central 0.8 × T14, on a local quadratic baseline. A transit counts as covered when that window is at least 60 % filled. A period is **excluded** if any covered predicted transit is more than 4σ shallower than the template, with σ = red noise ⊕ 15 % of the depth.

The test has two blind spots, both corrected in section 11. It used only cadences with quality flag 0, so a predicted transit on flagged cadences was skipped without a note. And it looked only for missing transits, not for further dips.

This test cannot use transits that fell in gaps. If a planet's depth varies, or the true period has a covered transit that happened to land on a systematic, the test can exclude the true period. The blind check shows this happens: 3 of the 50 periods posted on ExoFOP are excluded by it.

## 7. Ephemeris and windows

The fit is a weighted least-squares line through all used event times against their cycle number on S. It gives S ± σ_S and a reference epoch. Catalogue epochs that could not be refitted get a 0.01 d error.

- **Next shared transit:** the first epoch after 2027-01-01 of the longest surviving period. Every surviving period predicts a transit at that time.
- **Its error:** propagated from the covariance of the fit.
- **`periods.csv`:** gives the first 2027 transit of every surviving period in the same way.

## 8. Classification and cross-matches

The ExoFOP target pages (TOIs, CTOIs and planet-parameter uploads, which include Exoplanet Archive values) were read on 20 Dec 2026. Each posted period is compared with ours, and labelled in `exofop_relation` with the first of these that applies:

1. `agrees`: within 0.5 % of a surviving period.
2. `divides_spacing_but_rejected_by_alias_test`: it is S/n for some n, but our test excluded it.
3. `posted_period_is_multiple_of_ours`: it is m × one of our periods. Our new transit falls between the posted ones.
4. `other_planet_in_system`: the posted period belongs to another planet of the same star, checked by hand for four targets.

Other cross-matches:

- **TESS EB catalogue** (Prša et al. 2022), matched on TIC.
- **AAVSO VSX**, within 60″. An eclipsing type with a period equal to ours, or to twice ours, makes the target `known_eb`.

## 9. Eye check

The figures of the 40 targets that were high-confidence `solved` or `narrowed` after step 6 were looked at. Two were downgraded to medium: one has a trend under the new transit (`baseline_ramp`), and in the other the new transit is cut by a short gap (`partial_transit`). That leaves 38. The other 90 figures have not been checked by eye.

## 10. Literature check

On 20 Dec 2026 SciX (formerly ADS) was searched in full text for the TIC numbers of 38 targets, and only the source catalogues came back. That check was incomplete. It missed McBee 2026 (RNAAS 10, 347), which gives the periods of TIC 230130556 and 231969683 and shows that both are binaries. It also did not cover Gaia orbits, which are not papers.

## 11. Audit of 23 Dec 2026

All 130 targets were checked again with separate code. The code is in the research repository, in `exo/audit-2026-12-23/`.

1. **New dips.** Each new dip was refitted in every light curve available (SPOC, TESS-SPOC, QLP). 283 of the 284 are confirmed, within 30 minutes and with a matching depth; the last one, for the binary TIC 235996401, could not be measured. For 224 of them at least three nearby stars were measured at the same time. They show no common dip, except in one case (TIC 218430451, Sector 93), where the neighbours are noisy; the other dips of that star fall on its period.
2. **Period test, done again.** The rule is that of section 6. It gives the same list for most targets, and it rejects none of the 56 known periods it could test (432 transits). A listed period that fails the second test is `questioned`.
3. **Flagged cadences.** Predicted transits that only flagged cadences cover are tested apart, on raw flux, with the noise measured in the same stretch. Where two products exist, both must show the transit missing. This marks 48 periods. As a check, 29 of the 65 periods known from Gaia, papers or ExoFOP have such transits (55 in all): the test wrongly rejects one of them, TIC 233056078, at 4.04σ. So this test only puts a period in doubt; it does not exclude it.
4. **Other dips.** Every sector was scanned for further dips. A dip counts when it has 0.6 to 1.6 times the template depth and is confirmed by a second product, or reaches 9σ in the only one. Every allowed period must explain all of them. Deeper dips at another phase are eclipses of a binary.
5. **Gaia.** The stars were matched to DR3 and DR4. We read the orbit tables (`nss_two_body_orbit`, its supplement, `rvs_two_body_orbit`), the acceleration solutions, RUWE and the scatter of the radial velocities. An orbit with the period of the dips makes the target a `binary`; where Gaia gives a velocity amplitude (46 of 52) it is 4.9 km/s or more, far above that of a planet at these periods.
6. **Literature and ExoFOP.** SciX was searched again for all 130, and the tables of the papers found were read. All ExoFOP pages were read again, including the public notes of each period.

A target is `doubtful` if one of these holds: RUWE above 1.4, a goodness-of-fit of the Gaia velocities above 10, an acceleration above 10σ, a radius above 1.7 times that of Jupiter for the catalogue star, more light from neighbours than half that of the star, or dips that no listed period explains.

## 12. Durations measured again (25 Dec 2026)

Sections 3 and 5 fit the trend first and the dip after. Since v1.2 the published times, depths and durations come from one fit of both (`dipfit.py`).

- **Model:** a trapezoid, averaged over the exposure, times a quadratic trend. Data at 2 min or 200 s are binned to 10 min, or less for short dips.
- **Window:** 0.5 d on each side of the dip, or one duration if that is longer.
- **Errors:** the residuals are shifted along the light curve 30 times and fitted again, which keeps slow noise. The spread between other windows (0.6 and 1.6 times) and trends (degree 1 and 3) is added in quadrature.
- **Known-answer test:** 487 dips of known time, depth and duration were added to quiet parts of the same light curves. The fit shows no bias. Durations come back within 4 % for 68 % of them and within 15 % for 95 %. The errors were 1.3 times too small to hold 95 % within two errors, so all published errors are multiplied by 1.3.

The old method also shows no bias in that test, and does about as well there. It fails on stars that vary strongly or have another dip close by, and the test avoids those places.

A duration is the time from first to last contact of the trapezoid. A limb-darkened transit model gives a total duration about 0.1 h longer for TIC 456769317. The width at half depth depends less on the model.

## What this does not do

- **No false-positive probabilities.** With one to three events for each period they are not meaningful. `candidate` means that we found no sign of a companion, not that there is none.
- **No dilution correction.** Depths are as measured in each product, so the same event can differ by about 20 % between SPOC and QLP.
- **No eccentricity or stellar-density test.** The density each period would need is a useful ranking, but it is not applied here.
