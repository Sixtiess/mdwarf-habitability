# Research log

## 2026-11-19: Milestone 1.1
- Set up conda env `mdwarfs`, VS Code, git + GitHub.
- check_targets.py: 2-min SPOC data confirmed for LHS 3844 (11 sectors),
  L 98-59 (27), LHS 1140 (3: S3, S30, S107), TOI-700 (37).

## 2026-12-01: Milestone 1.1, Milestone 1.2
- Fixed Jupyter kernel crash by launching VS Code from an activated
  Miniforge Prompt (`code .`).
- lightkurve download needs download_dir as str, not Path.
- Milestone 1.1 done: SAP vs PDCSAP (SAP drifts, PDCSAP flat), fold at
  published P shows ~0.4% dip.
- Cleaning: clipped only upward outliers (sigma_upper=4) to protect transits.
- Excluded BTJD 1347.25–1349.5 in Sector 1: 714 of 1440 cadences flagged,
  gaps broke the flattening. Momentum dumps every ~2.5 days are fine.
- Flatten: window 401 cadences (~13 h), transits masked.