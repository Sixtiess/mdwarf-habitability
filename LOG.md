# Report notes — mdwarf-habitability

Running collection of lines, numbers, explanations and caveats to use in the
report. Organized by report section. Last updated 2026-12-17 (Week 3: L 98-59 Sector 2 iterative BLS).

---

## Data

- TESS 2-min cadence, SPOC pipeline, **PDCSAP** flux (systematics-corrected).
  - Why PDCSAP: SAP drifts with spacecraft systematics (trends shared across
    many stars); PDCSAP removes them, at the cost of also removing some
    long-period stellar variability (fine for short transits).
- LHS 3844: 11 sectors — 1, 27, 28, 67, 68, 94, 95, 101, 102, 103, 104.
  Stitched: 167,889 cadences over **2879 days (~7.9 yr)**.
- Per-point scatter 0.30–0.35 % in every sector → consistent data quality over 8 years.
- Default lightkurve quality mask applied (drops flagged cadences).
- **Sector 1 exclusion:** BTJD 1347.25–1349.5 removed — 714 of 1440 cadences
  flagged there; the gaps broke the flattening. Cite: TESS Sector 1 Data Release Notes.
- Momentum dumps every ~2.5 d (Sector 1) — harmless.
- Gap at ~BTJD 1338.5–1339.7 = mid-sector data downlink (normal).
- **Sector 67:** lost 5,048 cadences in cleaning (28 %, others ~1–2.5k).
  Probably a NaN stretch in the pipeline flux (scattered light?) — cause not yet checked.
- Two upward spikes in Sector 1 (~BTJD 1337.8 and 1343.5) — possibly small
  stellar flares. Worth a sentence in the habitability discussion (M-dwarf activity).

## Methods

### Cleaning
- Remove NaNs; clip only **upward** outliers (sigma_upper = 4, no lower clip),
  so transits (dips) can never be removed by the cleaning.

### Detrending (flattening)
- Savitzky–Golay flatten, window **401 cadences ≈ 13.4 h**, much longer than the
  ~31-min transit, so the transit survives as a short blip the trend can't follow.
- Week 1 test: a 31-cadence window with no mask erased ~80 % of the transit
  (depth 0.080 % vs 0.414 %) → radius would be ~44 % too small.
- **Blind search uses NO transit mask.** Masking with the published P/T0 would be
  circular (using the answer to find the answer), and impossible for a new planet.
- Standard loop: **detect blind → mask with own P/T0 → re-flatten → measure.**
- Honesty note: 401 was chosen partly knowing the transit is short. Blind
  justification: transits of short-period planets around small M dwarfs last at
  most a few hours, so a ~13-h window is safely longer.
- Flatten **per sector**, then stitch (a window across months-long gaps is meaningless).
- Mask width for re-flattening: 3 × BLS duration ≈ 0.06 d (~86 min) — a slightly
  too-wide mask is safe, too narrow leaks ingress/egress into the trend.

### Transit search: BLS
- Box Least Squares (Kovács, Zucker & Mazeh 2002): models transit as a box
  (flux H outside, L inside, duration D, period P, epoch T0). For each trial
  period: fold, slide boxes of each trial duration, keep the best χ² improvement.
- Why it works: at the true period every transit stacks at the same phase; at wrong
  periods they smear out. Noise averages down ~1/√N with N stacked transits.
- Why not Lomb–Scargle: fits sine waves; a transit fills only ~5 % of the orbit
  (31 min of ~11 h), a poor match to a sine.
- **Power** (astropy default, likelihood objective) = ½ Δχ² ≈ ½ (δ/σ_δ)²
  → **S/N ≈ √(2 × power)**. Power only ranks periods; it doesn't prove a signal is real.
- **Period grid rule: ΔP/P ≲ D/T** (D = duration, T = baseline). A trial period off by
  ΔP drifts by (T/P)·ΔP over the data; that must stay < D or the stack smears.
  - Sector 1 (T ≈ 27 d): D/T ≈ 7×10⁻⁴ → ≥ ~6,000 log-spaced periods; used 20,000.
  - All sectors (T = 2879 d): ΔP ≲ 3×10⁻⁶ d (0.26 s); used 1/10 of that.
- Log-spaced grid = constant fractional step (matches the ΔP/P rule).
- Range 0.2–13 d: lower end ~ planet would graze/enter a small star; upper end =
  half the sector so ≥ 2 transits.
- Durations 0.02–0.15 d (~30 min to ~3.6 h), all shorter than the shortest period.
- Detection threshold for reference: TESS pipeline uses S/N 7.1.

### Alias checks
- BLS comb at P/2, 2P, 3P, 4P…, power falling ~1/n (partial stacking).
  - At nP: only 1/n of transits line up at full depth → power ∝ 1/n.
  - At P/2: all transits line up but half the slots are empty → half depth, power ~½.
- Folds at P/2 (single dip, ~0.2 % = half depth), P (one dip, full depth),
  2P (two equal dips) → P is the true period.
- 2P fold doubles as an **odd–even check**: an eclipsing binary at 2P would show
  unequal dips. Equal by eye (quantitative odd–even test skipped for now).

### Depth measurement
- Box (BLS) depth is a by-product of detection, not a measurement — "BLS is a
  detection tool, not a measuring tool."
- Data-based depth: mean of central in-transit points (|dt| < 0.4·D, skips
  ingress/egress) vs median baseline (1.5·D < |dt| < 0.1 d). Error = σ/√N.

### Transit timing + ephemeris
- Per sector: fold at the 11-sector P around a predicted mid-sector transit, slide a
  **trapezoid** (T14 = 31 min, ingress 3 min) over ±14 min, minimize χ².
  Error from Δχ² = 1. Trapezoid (not box) so χ² varies smoothly with the shift.
- Shape parameters barely affect timing (only the center matters).
- Weighted linear fit **T(n) = T0 + n·P** (slope = P), np.polyfit with w = 1/σ.
- **Reduced χ²** checks the error bars: ≈ 1 honest; ≫ 1 too small (or model missing
  something); ≪ 1 too big. With 9 dof, ~0.5–1.5 is normal.
  If > 1, inflate errors by √(reduced χ²) (conservative; never shrink).
- O−C ("observed minus calculated") plot = residuals vs epoch; flat = constant period.

## Results

### Sector 1 (blind)
- BLS: P = 0.462950 d, T0 = 1325.7251 BTJD, depth 0.396 %, duration 0.020 d (grid edge).
- Max power ~500 → **S/N ≈ 32** → independent detection of LHS 3844 b.
- Refined (masked, zoomed BLS): P = 0.462906 d, T0 = 1325.72664, box duration
  27.4 min, box depth 0.435 %.
- Depth from data: **0.440 ± 0.012 %** (561 in-transit points) → √depth = 0.0663.
- Week 1 (published P, masked): 0.414 % → Rp/R★ ≈ 0.064 (Kreidberg+2019: 0.0641 ± 0.0003).
- Per-point scatter ≈ 0.28 % (= 0.012 % × √561) — consistent with the light curve.

### All sectors
- Stitched BLS: P = 0.46292949 d (+0.031 s vs published; S1 was −2.01 s).
  Peak ~100× narrower than Sector 1 (baseline ratio ~107).
- Per-sector transit times: ±8–17 s each.
- Ephemeris fit, all 11 sectors: P = 0.462929650 ± 0.000000037 d (±0.0032 s),
  T0 = 1325.725570 BTJD ± 0.24 min, reduced χ² = 5.5 (errors ×2.36).
- O−C: Sector 67 at +0.86 min (~6σ); all others within ±0.45 min.
- **Final, without Sector 67: P = 0.462929647 ± 0.000000016 d (±0.0014 s),
  reduced χ² = 1.1.** P changed only 0.2σ → robust.
- vs published (Vanderspek+2019: 0.46292913 ± 0.0000019 d): agree at 0.3σ;
  ~115× more precise.
- Precision gain vs Sector 1 alone (est. σ_P ≈ 1.2 s): ×381 (11-sector fit)
  ≈ 107× from baseline × ~√11 from more transits.
- With honest errors, the S1 BLS error of −2 s is only ~1.6σ — consistent.

### Comparison with recent literature (checked 2026-12-07)
- **Zieba et al. 2026** (JWST MIRI/LRS, manuscript "initial submission";
  ephemeris from TESS S1, 27, 28, 67, 68 + 3 JWST eclipses):
  P = 0.462929654 (+0.00000030/−0.00000029) d, T0 = 2458325.72554 ± 0.00010 BJD_TDB
  (= 1325.72554 BTJD). Rp/R★ = 0.06322 (+0.00094/−0.00081).
  - My P (no S67) − Zieba = −0.0006 s → **0.02σ**, essentially identical.
  - My T0 (11-sector fit) − Zieba = +2.6 s → 0.15σ.
  - My σ_P (0.0014 s) is ~19× smaller than theirs (0.026 s): I have 6 more TESS
    sectors (94–104, 2025–26) → baseline 2879 d vs ~1843 d. Their MCMC transit fit
    may also capture systematics my simple timing fit doesn't.
- Nagel et al. 2026 (CRIRES+ RV mass; TESS S1–68): P = 0.462929709 ± ~0.000000043 d
  → mine differs by −0.005 s = ~1.3σ (consistent).
- Kokori et al. 2023 (ExoClock; adopted by Hacker et al. 2026):
  P = 0.46292964 ± 0.00000033 d → mine differs by 0.02σ.

### L 98-59 (Week 3, notebook 04) — Sector 2 only, blind iterative BLS
- 27 SPOC 2-min sectors available (2, 5, 8–12, 28, 29, 32, 35–39, 61–65, 69,
  87–90, 96, 98; 2018–2025), in runs → cycle-count aliases should be bridged.
- Sector 2: 17,578 cadences after cleaning. Same blind flatten (401) and BLS grid
  as LHS 3844 (20,000 log periods 0.2–13 d; durations 0.02–0.15 d).
- Search 1 → **c**: P = 3.69098 d, T0 = 1356.2024, D = 1.20 h, depth 0.145 %, S/N ≈ 27.4
- Mask c (3×D, 631 cadences, 3.6 %) → search 2 → **d**: P = 7.45039 d,
  T0 = 1355.2864, D = 0.72 h, depth 0.139 %, S/N ≈ 16.8
- Mask d → search 3 → **b**: P = 2.25343 d, T0 = 1354.9054, D = 0.96 h,
  depth 0.049 %, S/N ≈ 11.2
- Mask b → search 4 (stopping test): best peak P = 0.21301 d, S/N ≈ 7.5, at the
  short edge of the grid; fold shows no dip → **rejected as noise**. Search stops:
  three transiting planets in Sector 2. b's fold is only barely visible in 10-min
  bins (S/N 11) → stack more sectors.
- All three recovered blind from one sector (published 3.691, 7.451, 2.253 d).
- Detection order matched prediction: S/N ∝ (depth/σ)·√(N_transits × duration).
  c beats d (≈7 vs ≈3 transits/sector outweighs d's slightly larger depth);
  predicted b ≈ 12 from scaling c, measured 11.2.

## Discussion points / explanations worth including

- **Iterative BLS (multi-planet search):** BLS reports only the single strongest
  signal; the other planets' peaks (and alias combs) are still in the periodogram,
  just lower. Mask the found planet's transits (3×D) and search again; repeat until
  the best peak falls below the detection threshold (S/N 7.1).
- **Look-elsewhere effect / false alarms:** ~160,000 period × duration trials, so
  the largest pure-noise peak typically lands near S/N ~7. Short periods hold far
  more *independent* trials (a 0.2-d period completes ~135 orbits in a sector vs ~3
  at 10 d, so neighbouring trial periods stack differently), so noise peaks tend to
  win there. Crossing 7.1 makes a *candidate*, not a planet: vet with the fold and
  check that it repeats in other sectors.
- **Non-transiting planets:** L 98-59 e (~12.8 d, found by radial velocities) is in
  the search range but not detected — its orbit doesn't line up with us. Transit
  probability ≈ R★/a ≈ 2 % for e; a tilt of only ~1–2° from b/c/d's plane misses
  the star. Transit surveys see only the planets whose orbits happen to align.
- **d's transit is shorter than expected** (0.72 h vs ~1.5 h from P^⅓ scaling) —
  likely a higher impact parameter (shorter chord across the star). BLS duration
  grid is coarse, so check with a proper measurement.

- **Why transits aren't visible by eye:** per-point scatter ≈ transit depth; one
  transit has S/N of only a few; stacking ~50 per sector (×√50) makes it detectable.
  Binning only helps if bins are shorter than the transit (0.1-d bins diluted it ~5×).
- **Unmasked flatten makes transits shallower:** in-transit points pull the trend down
  at the transit; dividing by a too-low trend raises in-transit flux. (Predicted and
  seen: 0.396 % unmasked vs 0.435–0.440 % masked.)
- **Limb darkening:** the star's center is brighter than its edge, so a near-central
  transit blocks more than its area-share → transit bottom deeper than (Rp/R★)².
  √depth overestimates Rp/R★ (0.0663 vs 0.0641 Kreidberg+2019, 0.0632 Zieba+2026;
  0.0663 is ~5 % high in radius ≈ ~10 % deep in depth, as limb darkening predicts). Real radius ratio needs a
  limb-darkened transit fit (Week 4 note; batman optional).
- **Ephemeris drift:** S1 period error of 2 s/orbit × 6,220 orbits = **208 min**
  (~1/3 of an orbit) → can't mask or predict late transits with a 1-sector period.
  Why periods keep getting refined: e.g. JWST must schedule transits years later.
- **Longer baseline → better period:** σ_P ≈ σ_T / N_orbits.
- **Cycle-count aliases:** across a gap G, a period off by ΔP = P²/G adds exactly one
  orbit and still lines up. Seen at ±6.6/13.2 s and ±8.8/17.6 s. Intermediate
  sectors suppress them. **Key risk for LHS 1140 b** (3 sectors years apart).
- **Precision vs accuracy:** precision = error-bar size; accuracy = closeness to the
  (unknown) truth. Our value is more precise than the 2019 discovery value because of
  8 years of extra data, not a better method. Claim "consistent and more precise",
  not "more accurate".

## Caveats / limitations

- Timing error bars include random noise only; fixed trapezoid shape and per-sector
  flattening could add small systematics.
- Sector 67 excluded for a documented reason (28 % data loss) AND a 6σ O−C outlier;
  P is unchanged either way. Report both fits.
- Zieba+2026 is a manuscript (initial submission) — check for the published version
  and its final numbers before citing. Compared against Zieba, Nagel and Kokori
  ephemerides already (all consistent); full archive comparison in Week 6.
- Odd–even depth test done by eye only.
- Box/central-point depths are not radius-ratio measurements (limb darkening).

## Ready-to-use sentences

- "Using 10 TESS sectors spanning ~7.9 years, we measure P = 0.462929647 ±
  0.000000016 d, consistent with the discovery value (Vanderspek et al. 2019) at
  0.3σ and ~100× more precise, owing to the longer baseline."
- "Our period agrees with the recent TESS+JWST ephemeris of Zieba et al. (2026) to
  0.02σ; the six additional TESS sectors from 2025–26 extend the baseline from ~5 to
  ~8 years and reduce the formal period uncertainty."
- "We excluded Sector 67, which lost 28 % of its cadences in cleaning and lies 6σ
  from the linear ephemeris; including it changes P by only 0.2σ but raises the
  reduced χ² from 1.1 to 5.5."
- "We detected LHS 3844 b without prior knowledge of its period: a BLS search of
  Sector 1 alone recovers P = 0.46295 d with S/N ≈ 32."

## Figures (in figures/)

- lhs3844_s1_sap_vs_pdcsap.png — SAP vs PDCSAP (Week 1)
- lhs3844_s1_flatten_comparison.png — masked vs unmasked / window length (Week 1)
- lhs3844_s1_flattened_blind_window.png — blind-flattened Sector 1
- 03_bls_periodogram_S1.png — Sector 1 BLS periodogram with alias comb
- 03_alias_check_S1.png — folds at P/2, P, 2P
- 03_final_fold_S1.png — fold at own period with BLS box model
- 03_depth_measurement_S1.png — data-based depth, in/out-of-transit windows shaded
- 03_all_sectors_S.png — all 11 sectors stitched (2879-d baseline)
- 03_period_precision_compare.png — BLS peak: 1 sector vs 11 sectors (in seconds)
- 03_o_minus_c.png — O−C timing residuals per sector

## References to cite

- Vanderspek et al. 2019, ApJL — discovery; P = 0.46292913 ± 0.0000019 d
- Kreidberg et al. 2019, Nature — Spitzer; Rp/R★ = 0.0641 ± 0.0003; bare rock
- Kovács, Zucker & Mazeh 2002, A&A — BLS algorithm
- Zieba et al. 2026 — JWST MIRI/LRS, dark featureless surface; P, T0, Rp/R★ = 0.06322
- Nagel et al. 2026 (arXiv:2603.28238) — CRIRES+ RV mass; TESS ephemeris
- Kokori et al. 2023 (ExoClock) — refined ephemeris P = 0.46292964 ± 0.00000033 d
- TESS Sector 1 Data Release Notes — flagged stretch in Sector 1
- Lightkurve Collaboration 2018; Astropy Collaboration (software)

## Open checks / to-do

- [ ] Find out why Sector 67 lost 28 % of its cadences (NaNs? scattered light?)
- [ ] Optional: quantitative odd–even depth test
- [x] Compare with recent ephemerides (Zieba+2026, Nagel+2026, Kokori+2023) — all consistent
- [ ] Check Zieba+2026 published version; Week 6: full NASA Exoplanet Archive comparison
- [x] Move the `plain()` mask-stripping helper into src/ (src/utils.py, Dec 16)
- [ ] Optional: limb-darkened transit fit (batman + emcee) for Rp/R★
- [ ] L 98-59 d: check short duration (0.72 h) against published impact parameter
- [ ] L 98-59: stack more sectors; confirm the 0.213 d peak does not repeat
- [ ] Check L 98-59 e's RV period/reference before citing (~12.8 d)