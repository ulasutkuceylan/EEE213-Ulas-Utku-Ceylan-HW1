"""EEE213 Week 10: reproducible RBF-SVR method study and comparisons.

Usage from repository root:
    python lab/svr_week10.py

Uses the course fixed original-order 7654 / 1914 split. Training-only five-fold
cross-validation selects SVR hyperparameters. No test predictions are used to
select a model. HistGradientBoosting comparison is an additional comparator.
"""
import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import scipy
import sklearn
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import loguniform
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.model_selection import KFold, GridSearchCV, RandomizedSearchCV
from sklearn.neighbors import KNeighborsRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVR

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / 'data' / 'ccpp.csv'
FIGURES = ROOT / 'figures'
FIGURES.mkdir(exist_ok=True, parents=True)
FEATURES = ['AT', 'V', 'AP', 'RH']
SEED = 0

def main():
    df = pd.read_csv(DATA_PATH)
    if list(df.columns) != FEATURES + ['PE'] or len(df) != 9568:
        raise ValueError('Unexpected dataset. Expected original CCPP CSV, 9568 rows and AT,V,AP,RH,PE columns.')
    split = int(0.8 * len(df))
    train = df.iloc[:split]
    test = df.iloc[split:]
    Xtr, ytr = train[FEATURES], train['PE']
    Xte, yte = test[FEATURES], test['PE']
    cv = KFold(n_splits=5, shuffle=True, random_state=SEED)

    pipeline = make_pipeline(StandardScaler(), SVR(kernel='rbf', cache_size=500))
    distributions = {
        'svr__C': loguniform(1, 300),
        'svr__gamma': loguniform(0.003, 2.0),
        'svr__epsilon': loguniform(0.1, 5.0),
    }
    search = RandomizedSearchCV(
        pipeline, distributions, n_iter=15, cv=cv,
        scoring='neg_mean_absolute_error', random_state=SEED,
        refit=True, n_jobs=1, return_train_score=True,
    )
    print('Starting SVR RandomizedSearchCV: 15 candidates x 5 folds = 75 CV fits', flush=True)
    search.fit(Xtr, ytr)
    best = search.best_estimator_
    train_pred = best.predict(Xtr)
    test_pred = best.predict(Xte)
    train_mae = float(mean_absolute_error(ytr, train_pred))
    test_mae = float(mean_absolute_error(yte, test_pred))
    test_rmse = float(np.sqrt(mean_squared_error(yte, test_pred)))
    idx = int(search.best_index_)
    cv_mae = float(-search.cv_results_['mean_test_score'][idx])
    cv_std = float(search.cv_results_['std_test_score'][idx]) # population std (Grid/RandomizedSearch convention)
    chosen = {k: float(v) for k, v in search.best_params_.items()}
    support = len(best.named_steps['svr'].support_)

    models = {}
    for name, estimator in [('Mean baseline', DummyRegressor(strategy='mean')),
                             ('Four-feature linear', LinearRegression())]:
        estimator.fit(Xtr, ytr)
        models[name] = float(mean_absolute_error(yte, estimator.predict(Xte)))
    knn = GridSearchCV(
        make_pipeline(StandardScaler(), KNeighborsRegressor()),
        {'kneighborsregressor__n_neighbors': [1,3,5,10,20]},
        cv=cv, scoring='neg_mean_absolute_error', refit=True, n_jobs=1,
    )
    knn.fit(Xtr, ytr)
    models['k-NN (tuned)'] = float(mean_absolute_error(yte, knn.predict(Xte)))
    models['RBF-SVR (tuned)'] = test_mae
    boosted = GridSearchCV(
        HistGradientBoostingRegressor(random_state=0, early_stopping=False,
                                      max_iter=150, loss='absolute_error'),
        {'learning_rate': [0.05, 0.1], 'max_leaf_nodes': [15,31]},
        cv=cv, scoring='neg_mean_absolute_error', refit=True, n_jobs=1,
    )
    boosted.fit(Xtr, ytr)
    models['HistGradientBoosting (tuned)'] = float(mean_absolute_error(yte, boosted.predict(Xte)))

    overlap = pd.merge(test.drop_duplicates(), train.drop_duplicates(), how='inner', on=list(df.columns))
    candidates=[]
    for i,p in enumerate(search.cv_results_['params']):
        candidates.append({
            'candidate':i+1, 'C':float(p['svr__C']),
            'gamma':float(p['svr__gamma']), 'epsilon':float(p['svr__epsilon']),
            'cv_mean_mae_mw':float(-search.cv_results_['mean_test_score'][i]),
            'cv_std_mae_mw':float(search.cv_results_['std_test_score'][i]),
            'cv_mean_training_mae_mw':float(-search.cv_results_['mean_train_score'][i]),
        })
    pd.DataFrame(candidates).to_csv(ROOT / 'svr_search_candidates.csv', index=False)
    result={
        'method':'RBF Support Vector Regression (SVR)',
        'dataset_rows':int(len(df)), 'columns': FEATURES+['PE'],
        'train_rows':int(len(train)), 'test_rows':int(len(test)),
        'missing_cells':int(df.isna().sum().sum()),
        'exact_duplicates':int(df.duplicated().sum()),
        'distinct_test_rows_matching_training':int(len(overlap)),
        'preprocessing':'StandardScaler inside cross-validation pipeline',
        'search':'RandomizedSearchCV; 15 samples; loguniform C 1..300, gamma .003..2, epsilon .1..5',
        'cv': 'KFold(n_splits=5, shuffle=True, random_state=0)',
        'scoring':'neg_mean_absolute_error (minimize positive MAE)',
        'random_seed':SEED, 'cv_fits':75, 'best_params':chosen,
        'train_mae_mw':train_mae, 'cv_mean_mae_mw':cv_mae,
        'cv_sd_population_mw':cv_std, 'test_mae_mw':test_mae,
        'test_rmse_mw':test_rmse,
        'support_vectors':int(support),
        'comparison_test_mae_mw':models,
        'knn_best_k':int(knn.best_params_['kneighborsregressor__n_neighbors']),
        'knn_cv_mean_mae_mw':float(-knn.best_score_),
        'boosting_best_params':{k: (float(v) if isinstance(v,float) else int(v)) for k,v in boosted.best_params_.items()},
        'boosting_cv_mean_mae_mw':float(-boosted.best_score_),
        'software':{'python':sys.version.split()[0],'numpy':np.__version__,
                    'pandas':pd.__version__,'scipy':scipy.__version__,'sklearn':sklearn.__version__},
        'data_licence':'UCI CCPP CC BY 4.0; converted XLSX to CSV; credit Tüfekci and Kaya'
    }
    (ROOT / 'svr_results.json').write_text(json.dumps(result, indent=2), encoding='utf-8')

    plt.rcParams.update({'font.size':10, 'axes.spines.top':False,'axes.spines.right':False})
    # All candidate CV errors (not the test set)
    s=sorted(candidates,key=lambda d:d['cv_mean_mae_mw'])
    fig, ax=plt.subplots(figsize=(9,4.6))
    ax.bar(range(1,len(s)+1),[x['cv_mean_mae_mw'] for x in s],color=['#d99e34']+['#5076a5']*14)
    ax.set(xticks=range(1,16),xlabel='Candidate rank (lowest CV MAE first)',ylabel='Five-fold CV MAE (MW)',
           title='15 RBF-SVR hyperparameter candidates | training-only CV')
    ax.axhline(cv_mae,ls='--',c='#d99e34',lw=1.2)
    ax.text(1.0,cv_mae+0.03,f'best = {cv_mae:.4f} MW', fontsize=9)
    ax.grid(axis='y',alpha=.15)
    fig.tight_layout();fig.savefig(FIGURES/'svr_cv_search.png',dpi=170);plt.close(fig)
    # Comparative held-out test errors
    names=list(models);vals=list(models.values())
    fig,ax=plt.subplots(figsize=(9.2,4.4))
    colors=['#aeb7c7','#8ba5c1','#799ab3','#d99e34','#527eb5']
    bars=ax.barh(names,vals,color=colors)
    ax.invert_yaxis();ax.set_xlabel('Held-out test MAE (MW)')
    ax.set_xlim(0,max(vals)*1.18)
    for bar,v in zip(bars,vals):ax.text(v+.13,bar.get_y()+bar.get_height()/2,f'{v:.3f}',va='center',fontweight='bold',fontsize=10)
    ax.grid(axis='x',alpha=.16);fig.tight_layout();fig.savefig(FIGURES/'svr_model_comparison.png',dpi=170);plt.close(fig)
    # Diagnostics on test, after model selection (do not tune with this)
    fig,ax=plt.subplots(figsize=(8,4.2));ax.scatter(Xte['AT'],yte.to_numpy()-test_pred,s=10,alpha=.26,c='#5772aa')
    ax.axhline(0,color='#bd5d57',ls='--');ax.set(xlabel='Ambient temperature AT (°C)',ylabel='Residual (true − predicted) PE (MW)',
               title='RBF-SVR held-out residuals (post-selection diagnostic)');ax.grid(alpha=.15)
    fig.tight_layout();fig.savefig(FIGURES/'svr_residuals.png',dpi=170);plt.close(fig)
    print('\nVERIFIED RESULTS - SETS LABELLED', flush=True)
    for k in ['dataset_rows','train_rows','test_rows','missing_cells','exact_duplicates','distinct_test_rows_matching_training','best_params','train_mae_mw','cv_mean_mae_mw','cv_sd_population_mw','test_mae_mw','test_rmse_mw','support_vectors','knn_best_k']:
        print(f'{k}: {result[k]}',flush=True)
    for n,v in models.items(): print(f'test MAE - {n}: {v:.6f} MW',flush=True)
    print(f'Wrote {ROOT / "svr_results.json"}, search CSV, and figures.',flush=True)
    return result

if __name__=='__main__': main()
