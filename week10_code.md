---
layout: default
title: EEE213 Week 10 — Reproducibility and Code
---

# Week 10 — Code and reproducibility

[Week 10 Presentation](week10.html) · [Data and model](week10_model.html) · [Original Week 9 Code](code.html)

## Files

- [Python script: RBF-SVR hyperparameterization and comparison](week10/lab/svr_week10.py)
- [Dataset: CCPP CSV](week10/data/ccpp.csv)
- [Pinned package requirements](week10/requirements_week10_svr.txt)
- [Results: JSON](week10/svr_results.json)
- [All 15 candidates: CSV](week10/svr_search_candidates.csv)
- [Console output](week10/svr_console_output.txt)

## Reproduce the computation

The following commands run **from the repository root**, after cloning your own repository. Use a Python 3.13 environment:

```powershell
py -3.13 -m venv .venv
& ".\.venv\Scripts\python.exe" -m pip install -r week10/requirements_week10_svr.txt
& ".\.venv\Scripts\python.exe" week10/lab/svr_week10.py
```

The script derives its own data and output paths from its file location. It reads `week10/data/ccpp.csv`; writes `week10/svr_results.json` and `week10/svr_search_candidates.csv`; regenerates SVR charts in `week10/figures/`; and **does not change the original k-NN `lab/` code or figures**.

## Experimental protocol

1. Keep the original 9,568-row dataset ordering; first 7,654 train/validation, final 1,914 test.
2. Create a training-only five-fold `KFold(shuffle=True, random_state=0)` split.
3. Fit `StandardScaler` *within* the SVR Pipeline in each fold.
4. Use `RandomizedSearchCV` for 15 log-uniform parameter combinations on C, gamma and epsilon.
5. Minimize the mean five-fold validation MAE; refit best candidate on all training rows.
6. Measure training MAE and final held-out test MAE; train comparator models with their specified CV choices.

**Observed values:** RBF-SVR train MAE **2.437218 MW**, CV mean MAE **2.743459 MW**, test MAE **2.744537 MW**. k-NN test MAE **2.743109 MW**, linear regression **3.659393 MW**, mean baseline **14.723152 MW**, tuned histogram gradient boosting **2.367075 MW**.

## AI use and verification

AI assistance was used to draft and revise code, methods documentation, presentation text and visualizations. Computations were executed and numerical outputs were verified in a reference environment. The student must run and inspect the experiment personally, understand the hyperparameters and cross-validation protocol, and verify that this alternate method has the lecturer's permission before submitting.

[Back to Week 10](week10.html)
