---
layout: default
title: EEE213 Week 10 — Data, SVR Model and Validation
---

# Week 10 — Data, SVR model and validation

[Week 10 Presentation](week10.html) · [Week 10 Code](week10_code.html) · [Week 9 Presentation](presentation.html)

## Data provenance and constraints

The [UCI Combined Cycle Power Plant](https://doi.org/10.24432/C5002N) dataset, attributed to P. Tüfekci and H. Kaya (CC BY 4.0), has 9,568 rows and five columns. Four measurements are inputs: AT (°C), V (cm Hg), AP (mbar), RH (%). The target is PE (MW). Source XLSX data were converted to `week10/data/ccpp.csv`, retaining the original column and row ordering. No missing cells; 41 exact duplicate rows; 16 distinct held-out test rows also appear in the training set.

The assignment's fixed original-order split uses the first 7,654 observations for fitting/validation and the last 1,914 for held-out testing. The domain is full-load operation of a single power plant, 2006–2011. Predictions for other plants or partial-load operation are not validated.

## How SVR learns

Support Vector Regression with the radial basis function kernel predicts a continuous target. The RBF kernel is **K(x, z) = exp(-gamma ||x-z||²)** after scaling the input features. The coefficients and intercept of the learned SVR model are fitted from training data. SVR controls deviations outside an epsilon-wide tolerance band while penalizing model complexity; its training objective is not the same as the external model-selection metric (CV MAE).

## Hyperparameterization and selection

A `StandardScaler` fitted inside each cross-validation training fold is placed before `SVR(kernel='rbf')` in a scikit-learn Pipeline. `RandomizedSearchCV` samples 15 candidate parameter triples, from independent log-uniform ranges `C ∈ [1,300]`, `gamma ∈ [0.003,2]`, and `epsilon ∈ [0.1,5]`. Five-fold `KFold(shuffle=True, random_state=0)` makes 75 candidate-fold fits. The selection score is `neg_mean_absolute_error`; therefore the best candidate maximizes the negative score or minimizes mean MAE. Random seed = 0.

The selected triple is **C = 32.827312; gamma = 1.387330; epsilon = 1.117255 MW**. The five-fold training-only CV mean MAE is **2.743459 MW** with population standard deviation **0.056507 MW**; these are the best *sampled* parameters, not a proof of a global optimum.

![All SVR candidates](week10/figures/svr_all_candidates_detailed.png)

![SVR search space](week10/figures/svr_search_space.png)

## Properly labelled performance

| Model | Data/evaluation | MAE (MW) |
|---|---|---:|
| SVR | All training rows, in-sample | 2.437218 |
| SVR | Five-fold cross-validation, on training part | 2.743459 ± 0.056507 |
| SVR | Held-out test only after tuning | 2.744537 |
| k-NN, selected k=3 | Held-out test | 2.743109 |
| Linear regression with four predictors | Held-out test | 3.659393 |
| Constant training-mean baseline | Held-out test | 14.723152 |
| Histogram gradient boosting, four-configuration CV | Held-out test | 2.367075 |

![SVR train-validation-test](week10/figures/svr_train_cv_test_detailed.png)

![Held-out comparison](week10/figures/svr_model_comparison.png)

## Study limitations and ethical model evaluation

The data contain overlapping duplicate rows across the fixed train/test split; thus nominally held-out results can be optimistic. Training and testing on one full-load plant cannot establish generalization to new plants or operating regimes. Although the RBF-SVR is more mathematically elaborate than k-NN, it does not perform better here on the reported held-out split. Accuracy comparisons do not establish causation. Since alternative methods' test scores are reported side-by-side, these comparisons must not be turned into post hoc test-set tuning.

[Back to Week 10](week10.html) · [Source code](week10/lab/svr_week10.py) · [Search results CSV](week10/svr_search_candidates.csv)
