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
    → filter erased ~80% of the transit; radius would come out ~44% too small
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