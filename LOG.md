# Research log

## 2026-11-19 · Week 1 begins · Milestone 1.1
- Set up conda env `mdwarfs`, VS Code, git + GitHub.
- check_targets.py: 2-min SPOC data confirmed for LHS 3844 (11 sectors),
  L 98-59 (27), LHS 1140 (3: S3, S30, S107), TOI-700 (37).

## 2026-12-01 · Milestones 1.1 and 1.2

### Milestone 1.1 (continued)
- Fixed Jupyter kernel crash by launching VS Code from an activated
  Miniforge Prompt (`code .`).
- lightkurve download needs download_dir as str, not Path.
- Milestone 1.1 done: SAP vs PDCSAP (SAP drifts, PDCSAP flat), fold at
  published P shows ~0.4% dip.
  -
- **Milestone 1.1 complete.**

### Milestone 1.2
- Cleaning: clipped only upward outliers (sigma_upper=4) to protect transits.
- Excluded BTJD 1347.25–1349.5 in Sector 1: 714 of 1440 cadences flagged,
  gaps broke the flattening. Momentum dumps every ~2.5 days are fine.

- Flatten test (Cell F), Sector 1, folded at published P = 0.46292913 d:
  - Transits masked, 401-cadence window: depth 0.414 %
    → Rp/R* ≈ sqrt(0.00414) ≈ 0.064 (Kreidberg+2019 Spitzer: 0.0641 ± 0.0003).
      My calculated radius ratio is tight to published report, worth noting.
  - No mask, 31-cadence window: depth 0.080 %
    → filter erased ~80% of the transit; radius would come out ~44% of its true value (~56% too small)
  - Lesson: always mask transits and use a window much longer than the
    transit (~31 min ≈ 15 cadences). Check the trend by eye.
- T0 from binned fold: 1325.26519 BTJD
    → Note: T0 falls one period before the first observed transit, just before 
      the sector starts; that's fine for folding.
- Figure: figures/lhs3844_s1_flatten_comparison.png
- Moved cleaning steps out of notebook cells and into reusable functions
  in src/cleaning.py, so every notebook uses the same code:
  - clean_lightcurve: removes NaNs, clips upward outliers, drops excluded time ranges
  - flatten_masked: builds the transit mask and flattens with it
  - reproduces depth 0.414 %, same as the notebook.
- **Milestone 1.2 complete. Week 1 complete.**
## 2026-12-06 · Week 2 · Milestone 2.1 (BLS period search)

### Steps 1–2: blind flatten + BLS
- New notebook: notebooks/03_period_search.ipynb
- Sector 1 cleaned with clean_lightcurve: 18,275 → 17,391 cadences.
- Flattened with NO mask (window 401 cadences ≈ 13.4 h). Can't use
  flatten_masked for a blind search: we don't know where the transits are,
  and using the published P/T0 to find P would be circular.
  → Mask + re-flatten only after detection, for the precise depth.
- Transits not visible by eye: per-point scatter ≈ transit depth (~0.4 %).
  0.1 d bins (2.4 h) dilute the 31-min transit to ~1/5 depth.
  14-min bins: excess of downward spikes, plus two upward spikes
  (~BTJD 1337.8, 1343.5), possibly small flares.
- Figure: figures/lhs3844_s1_flattened_blind_window.png
- BLS grid: 20,000 log-spaced periods, 0.2–13 d (step set by ΔP/P ≲ D/T);
  durations 0.02–0.15 d.
- Result:
  - P = 0.462950 d (published 0.46292913, diff ~1.8 s)
    → smaller than the grid step (~1e-4 d), so precision is grid-limited for now
  - T0 = 1325.7251 BTJD = Week 1 T0 + 1 period
  - Duration 0.020 d, at the edge of the grid → measure from the fold instead
  - Depth 0.396 %, shallower than masked 0.414 %, as predicted
    (unmasked trend dips slightly at transit + box is a crude shape)
  - Max power ~500 → S/N ≈ sqrt(2 × 500) ≈ 32, well above the 7.1 threshold
- **Independently detected LHS 3844 b without using the published period.**
- Alias comb at P/2, 2P, 3P, 4P…, power falling ~1/n: partial stacking
  of transits at wrong periods. Consistent with one real periodic signal.
- Figure: figures/03_bls_periodogram_S1.png

### Step 3: alias check
- Folded at P/2, P, 2P (same 7-min bins, same y-axis):
  - P/2: one dip, ~0.2 % (half depth → half the slots empty, ruled out)
  - P: one sharp dip, ~0.4 %
  - 2P: two dips (center + split across edges), equal depth by eye
    → no odd/even difference, no sign of an eclipsing binary at 2P
- P = 0.46295 d is the true period.
- Figure: figures/03_alias_check_S1.png

### Step 4: re-flatten with my own P, measure
- Masked transits with MY P/T0 (mask 3× BLS duration ≈ 0.06 d), re-flattened.
- Bug: BLS T0 is an astropy masked value → create_transit_mask crashed
  ("cannot write to unmasked output"). Fix: float(getattr(v, "unmasked", v)).
- Zoomed BLS: periods P ± 0.0005 d (2001 steps), durations 0.010–0.040 d.
  - P = 0.462906 d (published 0.46292913, diff ~2 s)
  - T0 = 1325.72664 BTJD
  - Duration 0.0190 d = 27.4 min (off the grid edge now)
    → shorter than the real ~31 min: a box splits the sloped ingress/egress
  - Depth 0.435 % (masked; up from 0.396 % unmasked)
    → higher than Week 1 0.414 %, within ~1.5σ of noise (~0.014 %).
      Box depth ≠ (Rp/R*)²; real depth needs a limb-darkened transit model.
- Figure: figures/03_final_fold_S1.png
- Depth from the DATA (no model), on re-flattened lc_flat2, own P/T0/duration:
  - in-transit = central ±0.4×D (skips ingress/egress), baseline 1.5×D–0.1 d
  - depth = 0.440 ± 0.012 % (561 in-transit points) → Rp/R* ≈ sqrt(depth) = 0.0663
  - Predicted closer to 0.414 %; came out next to the box (0.435 %).
    → Only central points = deepest part of the transit. Limb darkening makes
      the center deeper than (Rp/R*)², so sqrt(depth) overestimates Rp/R*.
      Need a limb-darkened transit fit for the real radius ratio.
- Figure: figures/03_depth_measurement_S1.png
- **Milestone 2.1 complete.**

## 2026-12-06/07 · Week 2 · Milestone 2.2 (precision from baseline)

### Step 1: stitch all sectors
- Downloaded all 11 SPOC 2-min sectors: 1, 27, 28, 67, 68, 94, 95, 101–104.
- Cleaned + flattened each sector separately (no mask), then stitched.
  167,889 cadences over 2879 days (~7.9 yr, ~107× Sector 1).
- Scatter 0.30–0.35 % in every sector → similar quality across 8 years.
- Sector 67 lost 5,048 cadences in cleaning (28 %), others ~1–2.5k
  → probably a NaN stretch (scattered light?), not checked yet.
- Can't mask late sectors with my S1 period: 2 s/orbit error × 6,220 orbits
  = 208 min drift, way bigger than the 31-min transit → mask in the wrong place.
- Figure: figures/03_all_sectors_S.png

### Step 2: BLS on all sectors
- Grid step from ΔP/P ≲ D/T: ΔP ≲ 3e-6 d (0.26 s); used 1/10 of that,
  1310 periods within ±2e-4 d of the S1 period.
- P = 0.46292949 d → +0.031 s from published (S1 BLS: −2.01 s).
- Peak ~100× narrower than S1 (matches baseline ratio).
- Side spikes at ±6.6, ±13.2 s and ±8.8, ±17.6 s = cycle-count aliases
  (ΔP = P²/gap; one extra orbit across a gap still lines up).
  Intermediate sectors keep them low. Relevant for LHS 1140 b (only 3 sectors).
- Figure: figures/03_period_precision_compare.png

### Step 3: transit time per sector
- Folded each sector at the 11-sector P, slid a trapezoid (T14 31 min,
  ingress 3 min) ±14 min, min χ² = mid-transit time, Δχ² = 1 = error.
- Errors ±0.13–0.29 min (8–17 s) per sector.
- Shifts vs BLS prediction drift from −0.5 min (early) to +1 min (late)
  → BLS period slightly too short.

### Step 4: ephemeris fit (T = T0 + n·P)
- Weighted line fit of 11 transit times vs epoch:
  - P = 0.462929650 ± 0.000000037 d (± 0.0032 s)
  - T0 = 1325.725570 BTJD ± 0.24 min
  - Reduced χ² = 5.5 → error bars too small, scaled by 2.36
- O−C: Sector 67 at +0.86 min, way off everything else (the same sector
  that lost 28 % of its data). Others within ~±0.45 min.
- Precision:
  - Sector 1 alone (estimated): σ_P ≈ 1.2 s → my S1 error of −2 s is ~1.6σ, fine
  - All 11 sectors: σ_P = 0.0032 s → ×381 better than one sector
    (~107× from baseline, rest from 11× more transits)
  - Published (Vanderspek+2019): 0.46292913 ± 0.0000019 d (0.16 s)
  - My fit vs published: +0.045 s = 0.3σ → agrees; mine ~50× more precise
    (8 years of TESS data vs their discovery data)
- Figure: figures/03_o_minus_c.png
- Refit WITHOUT Sector 67 (reason: 28 % data loss, not just because it's off):
  - P = 0.462929647 ± 0.000000016 d (± 0.0014 s)
  - Reduced χ² = 1.1 (was 5.5) → S67 was the whole problem, error bars are honest
  - P moved −0.0003 s = 0.2σ → result doesn't depend on S67
  - vs published: +0.045 s = 0.3σ, ~115× more precise
  - Uncertainty halved even with one fewer point: error scale 2.36 → 1.03
  → Final period: 0.462929647 ± 0.000000016 d (report both fits).
- **Milestone 2.2 complete. Week 2 complete.**
