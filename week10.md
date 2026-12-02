---
layout: default
title: EEE213 Week 10 — RBF-SVR and Hyperparameterization
---

# Week 10 — RBF-SVR and Hyperparameterization

**Ulaş Utku Ceylan — Student No. 250403009**  
**EEE213 Scientific Programming | Week 10**  
**Presentation:** 13 slides, planned speaking time approximately 8 min 55 sec. Confirm the permitted talk duration with the lecturer.  
**Method approval:** RBF-SVR is an alternative to the earlier assigned k-NN method and needs lecturer approval.

## Week 10 presentation

- [**Download editable PowerPoint — 13 slides**](week10/slides/EEE213_Week10_RBF_SVR_13slides_Hyperparameterization_Ulas_Utku_Ceylan.pptx)
- [**View presentation PDF — 13 slides**](week10/slides/EEE213_Week10_RBF_SVR_13slides_Hyperparameterization_Ulas_Utku_Ceylan.pdf)
- [Slide-by-slide English speaking notes](week10/EEE213_Week10_RBF_SVR_13slides_Hyperparameterization_Notes_EN.md)

## Problem and method

Predict the full-load electrical output **PE (MW)** of a combined-cycle power plant using four measurements: **AT** (temperature), **V** (exhaust vacuum), **AP** (pressure), and **RH** (humidity). The UCI CCPP dataset has **9,568 observations**; the original-order split assigns **7,654 rows to training** and **1,914 to the final held-out test**.

**RBF Support Vector Regression (SVR)** is a supervised nonlinear regression model. It learns a function while balancing predictive tolerance and model complexity; the RBF kernel measures the similarity of scaled inputs. The model coefficients are fitted from training data, whereas **C**, **gamma**, and **epsilon** are selected by validation before evaluating the final test set.

## Hyperparameterization — what was optimized?

| Hyperparameter | Meaning | Log-uniform search interval | Best sampled value |
|---|---|---|---:|
| `C` | Penalty for errors outside the epsilon tolerance tube | 1 to 300 | 32.827312 |
| `gamma` | Locality of the RBF kernel; larger gamma means narrower influence | 0.003 to 2 | 1.387330 |
| `epsilon` (MW) | Error tolerance in the epsilon-insensitive loss | 0.1 to 5 | 1.117255 |

A **`StandardScaler → SVR` pipeline** was evaluated using **`RandomizedSearchCV`**, with **15 sampled triples × five CV folds = 75 CV fits**. Training-fold scaling is fitted separately inside each fold to avoid validation leakage. The selected candidate minimizes mean **cross-validation MAE**; these are the best values *sampled*, not a mathematically proven global optimum.

![Training-only CV hyperparameter search](week10/figures/svr_cv_search.png)

## Results and comparisons

| Model or measurement | Evaluation set | MAE (MW) |
|---|---|---:|
| RBF-SVR | Training | 2.437218 |
| RBF-SVR | Five-fold CV mean ± population SD | **2.743459 ± 0.056507** |
| RBF-SVR | Held-out test | **2.744537** |
| k-NN (`k=3`, tuned) | Held-out test | 2.743109 |
| Four-feature linear regression | Held-out test | 3.659393 |
| Mean baseline | Held-out test | 14.723152 |
| Histogram gradient boosting (tuned) | Held-out test | 2.367075 |

![Held-out test MAE comparisons](week10/figures/svr_model_comparison.png)

**Interpretation:** SVR substantially improves upon the mean baseline and linear regression, but **does not beat k-NN** on this fixed test set; boosting does better. The dataset includes 41 exact duplicates, with 16 distinct test rows matching training rows, which can make test performance optimistic. These data represent one plant at full load and do not establish performance for other sites or conditions.

## Reproducibility and detailed pages

- [**Detailed Week 10 methodology and model**](week10_model.html)
- [**Week 10 code, dependencies and reproducibility**](week10_code.html)
- [Full Python source](week10/lab/svr_week10.py)
- [Verified numerical results (JSON)](week10/svr_results.json)
- [All 15 sampled configurations (CSV)](week10/svr_search_candidates.csv)

**Week 9 / original work is retained, with its original links:** [Existing presentation](presentation.html) · [Original k-NN data/model](model.html) · [Original code](code.html) · [Project home](index.html).

## References

[1] P. Tüfekci and H. Kaya, “Combined Cycle Power Plant,” *UCI Machine Learning Repository*, 2014, doi: [10.24432/C5002N](https://doi.org/10.24432/C5002N), CC BY 4.0.  
[2] Scikit-learn developers, [“Support Vector Machines,”](https://scikit-learn.org/stable/modules/svm.html) *scikit-learn User Guide*.  
[3] Scikit-learn developers, [“Tuning the hyper-parameters of an estimator,”](https://scikit-learn.org/stable/modules/grid_search.html) *scikit-learn User Guide*.  
[4] T. Hastie, R. Tibshirani, and J. Friedman, *The Elements of Statistical Learning*, 2nd ed., Springer, 2009.
