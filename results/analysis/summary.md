# Analysis summary


## BBB_Martins

Family-mean primary score by split (columns easy → hard):

```
method                      random  cluster_0.8  property_0.6  scaffold  cluster_0.6  property_0.4  cluster_0.4  property_0.25
family                                                                                                                        
ChemBERTa + MLP              0.913        0.916         0.903     0.891        0.900         0.903        0.810          0.890
kernel / instance / linear   0.887        0.869         0.875     0.858        0.853         0.874        0.764          0.849
tabular foundation model     0.911        0.912         0.908     0.902        0.903         0.898        0.828          0.867
tree ensembles               0.926        0.929         0.917     0.919        0.907         0.912        0.851          0.884
```


Best model per split — random: random_forest / cluster_0.8: random_forest / property_0.6: random_forest / scaffold: random_forest / cluster_0.6: random_forest / property_0.4: random_forest / cluster_0.4: random_forest / property_0.25: chemberta_mlp


Spearman rank correlation of each split's full model order vs scaffold (seed-bootstrap 95% CI):

- random: rho = +0.92 [+0.73, +0.95]
- cluster_0.8: rho = +0.87 [+0.72, +0.95]
- property_0.6: rho = +0.95 [+0.71, +0.97]
- cluster_0.6: rho = +0.83 [+0.43, +0.94]
- property_0.4: rho = +0.82 [+0.57, +0.94]
- cluster_0.4: rho = +0.99 [+0.84, +0.99]
- property_0.25: rho = +0.48 [+0.38, +0.64]

Decisive model-pair flips vs scaffold (26):

- property_0.25: catboost vs chemberta_mlp (P(catboost>chemberta_mlp) = 0.00)
- property_0.4: catboost vs lightgbm (P(catboost>lightgbm) = 0.20)
- cluster_0.4: catboost vs lightgbm (P(catboost>lightgbm) = 0.20)
- property_0.25: catboost vs lightgbm (P(catboost>lightgbm) = 0.00)
- cluster_0.6: catboost vs tabpfn (P(catboost>tabpfn) = 0.20)
- random: catboost vs xgboost (P(catboost>xgboost) = 0.20)
- cluster_0.8: catboost vs xgboost (P(catboost>xgboost) = 0.20)
- property_0.25: chemberta_mlp vs lightgbm (P(chemberta_mlp>lightgbm) = 1.00)
- cluster_0.8: chemberta_mlp vs svm (P(chemberta_mlp>svm) = 0.80)
- property_0.25: chemberta_mlp vs svm (P(chemberta_mlp>svm) = 1.00)
- property_0.25: chemberta_mlp vs tabpfn (P(chemberta_mlp>tabpfn) = 1.00)
- property_0.6: chemberta_mlp vs tabpfn_chemberta (P(chemberta_mlp>tabpfn_chemberta) = 0.00)
- property_0.25: chemberta_mlp vs xgboost (P(chemberta_mlp>xgboost) = 0.80)
- random: knn vs linear (P(knn>linear) = 0.20)
- cluster_0.8: knn vs linear (P(knn>linear) = 0.20)
- cluster_0.6: knn vs linear (P(knn>linear) = 0.20)
- property_0.4: knn vs linear (P(knn>linear) = 0.20)
- cluster_0.4: knn vs linear (P(knn>linear) = 0.00)
- cluster_0.6: lightgbm vs tabpfn (P(lightgbm>tabpfn) = 0.20)
- property_0.4: svm vs tabpfn (P(svm>tabpfn) = 0.80)
- property_0.25: svm vs tabpfn (P(svm>tabpfn) = 1.00)
- property_0.6: svm vs tabpfn_chemberta (P(svm>tabpfn_chemberta) = 0.20)
- random: tabpfn vs xgboost (P(tabpfn>xgboost) = 0.00)
- property_0.6: tabpfn vs xgboost (P(tabpfn>xgboost) = 0.20)
- cluster_0.4: tabpfn vs xgboost (P(tabpfn>xgboost) = 0.20)
- property_0.25: tabpfn vs xgboost (P(tabpfn>xgboost) = 0.00)

Robustness (slope of score vs difficulty, less negative = more robust):

- random_forest  slope = -0.289 [-0.360, -0.231]  (r = -0.73)
- lightgbm       slope = -0.306 [-0.412, -0.216]  (r = -0.75)
- catboost       slope = -0.312 [-0.433, -0.195]  (r = -0.71)
- svm            slope = -0.335 [-0.436, -0.248]  (r = -0.71)
- xgboost        slope = -0.338 [-0.440, -0.230]  (r = -0.75)
- tabpfn         slope = -0.339 [-0.423, -0.248]  (r = -0.72)
- chemberta_mlp  slope = -0.383 [-0.496, -0.306]  (r = -0.74)
- tabpfn_chemberta slope = -0.389 [-0.497, -0.278]  (r = -0.77)
- linear         slope = -0.514 [-0.613, -0.420]  (r = -0.78)
- knn            slope = -0.591 [-0.713, -0.462]  (r = -0.75)

Cross-axis check: the two hardest splits of each axis (`cluster_0.4` vs `property_0.25`) agree on model order with rho = +0.50 (1.0 would mean the axis identity does not matter once matched for difficulty).

Axis comparison at matched difficulty (structural cluster split minus property-extrapolation split, same rung): 14/30 (model, rung) cells differ significantly (95% CI excludes 0).
- knn @ hard: structural harder than property by 0.126 [-0.178, -0.079]
- chemberta_mlp @ hard: structural harder than property by 0.081 [-0.101, -0.055]
- linear @ hard: structural harder than property by 0.068 [-0.114, -0.022]
- svm @ hard: structural harder than property by 0.061 [-0.090, -0.031]
- tabpfn_chemberta @ hard: structural harder than property by 0.047 [-0.070, -0.024]
- xgboost @ hard: structural harder than property by 0.044 [-0.066, -0.018]

Robustness slope by axis (structural vs property; large |diff| = a model is much more sensitive to one axis than the other):

```
axis              property  structural
model                                 
catboost            -0.283      -0.367
chemberta_mlp       -0.149      -0.476
knn                 -0.216      -0.711
lightgbm            -0.261      -0.366
linear              -0.371      -0.551
random_forest       -0.337      -0.305
svm                 -0.169      -0.401
tabpfn              -0.351      -0.378
tabpfn_chemberta    -0.296      -0.409
xgboost             -0.272      -0.412
```


## Clearance_Hepatocyte_AZ

Family-mean primary score by split (columns easy → hard):

```
method                      random  cluster_0.8  property_0.6  scaffold  cluster_0.6  property_0.4  cluster_0.4  property_0.25
family                                                                                                                        
ChemBERTa + MLP              0.455        0.420         0.441     0.421        0.436         0.359        0.401          0.356
kernel / instance / linear   0.363        0.336         0.356     0.348        0.294         0.271        0.242          0.231
tabular foundation model     0.413        0.384         0.424     0.430        0.418         0.336        0.344          0.306
tree ensembles               0.498        0.404         0.470     0.435        0.415         0.417        0.284          0.322
```


Best model per split — random: catboost / cluster_0.8: catboost / property_0.6: catboost / scaffold: random_forest / cluster_0.6: random_forest / property_0.4: catboost / cluster_0.4: chemberta_mlp / property_0.25: chemberta_mlp


Spearman rank correlation of each split's full model order vs scaffold (seed-bootstrap 95% CI):

- random: rho = +0.44 [+0.27, +0.78]
- cluster_0.8: rho = +0.56 [+0.26, +0.78]
- property_0.6: rho = +0.65 [+0.44, +0.81]
- cluster_0.6: rho = +0.73 [+0.38, +0.84]
- property_0.4: rho = +0.58 [+0.38, +0.77]
- cluster_0.4: rho = +0.38 [-0.06, +0.78]
- property_0.25: rho = +0.36 [+0.03, +0.85]

Decisive model-pair flips vs scaffold (56):

- cluster_0.4: catboost vs chemberta_mlp (P(catboost>chemberta_mlp) = 0.20)
- random: catboost vs random_forest (P(catboost>random_forest) = 0.80)
- property_0.6: catboost vs random_forest (P(catboost>random_forest) = 0.80)
- random: chemberta_mlp vs lightgbm (P(chemberta_mlp>lightgbm) = 0.20)
- property_0.6: chemberta_mlp vs lightgbm (P(chemberta_mlp>lightgbm) = 0.00)
- cluster_0.4: chemberta_mlp vs random_forest (P(chemberta_mlp>random_forest) = 0.80)
- random: chemberta_mlp vs svm (P(chemberta_mlp>svm) = 0.80)
- cluster_0.8: chemberta_mlp vs svm (P(chemberta_mlp>svm) = 0.80)
- cluster_0.6: chemberta_mlp vs svm (P(chemberta_mlp>svm) = 1.00)
- property_0.4: chemberta_mlp vs svm (P(chemberta_mlp>svm) = 0.80)
- cluster_0.4: chemberta_mlp vs svm (P(chemberta_mlp>svm) = 1.00)
- property_0.25: chemberta_mlp vs svm (P(chemberta_mlp>svm) = 1.00)
- random: chemberta_mlp vs tabpfn (P(chemberta_mlp>tabpfn) = 0.80)
- cluster_0.8: chemberta_mlp vs tabpfn (P(chemberta_mlp>tabpfn) = 0.80)
- property_0.4: chemberta_mlp vs tabpfn (P(chemberta_mlp>tabpfn) = 0.80)
- cluster_0.4: chemberta_mlp vs tabpfn (P(chemberta_mlp>tabpfn) = 1.00)
- property_0.25: chemberta_mlp vs tabpfn (P(chemberta_mlp>tabpfn) = 1.00)
- property_0.6: chemberta_mlp vs xgboost (P(chemberta_mlp>xgboost) = 0.80)
- cluster_0.6: chemberta_mlp vs xgboost (P(chemberta_mlp>xgboost) = 0.80)
- cluster_0.4: chemberta_mlp vs xgboost (P(chemberta_mlp>xgboost) = 1.00)
- property_0.25: chemberta_mlp vs xgboost (P(chemberta_mlp>xgboost) = 0.80)
- property_0.4: knn vs linear (P(knn>linear) = 0.00)
- cluster_0.4: knn vs linear (P(knn>linear) = 0.00)
- property_0.25: knn vs svm (P(knn>svm) = 0.80)
- random: lightgbm vs svm (P(lightgbm>svm) = 0.80)
- cluster_0.8: lightgbm vs svm (P(lightgbm>svm) = 1.00)
- cluster_0.6: lightgbm vs svm (P(lightgbm>svm) = 0.80)
- property_0.4: lightgbm vs svm (P(lightgbm>svm) = 0.80)
- property_0.25: lightgbm vs svm (P(lightgbm>svm) = 1.00)
- random: lightgbm vs tabpfn (P(lightgbm>tabpfn) = 0.80)
- property_0.6: lightgbm vs tabpfn (P(lightgbm>tabpfn) = 1.00)
- property_0.4: lightgbm vs tabpfn (P(lightgbm>tabpfn) = 0.80)
- random: lightgbm vs tabpfn_chemberta (P(lightgbm>tabpfn_chemberta) = 0.80)
- property_0.6: lightgbm vs tabpfn_chemberta (P(lightgbm>tabpfn_chemberta) = 1.00)
- property_0.4: lightgbm vs tabpfn_chemberta (P(lightgbm>tabpfn_chemberta) = 1.00)
- property_0.6: lightgbm vs xgboost (P(lightgbm>xgboost) = 0.80)
- cluster_0.4: linear vs svm (P(linear>svm) = 0.80)
- cluster_0.4: linear vs tabpfn (P(linear>tabpfn) = 0.80)
- cluster_0.4: linear vs xgboost (P(linear>xgboost) = 1.00)
- random: random_forest vs xgboost (P(random_forest>xgboost) = 0.20)
- random: svm vs tabpfn (P(svm>tabpfn) = 0.80)
- cluster_0.8: svm vs tabpfn_chemberta (P(svm>tabpfn_chemberta) = 0.20)
- cluster_0.6: svm vs tabpfn_chemberta (P(svm>tabpfn_chemberta) = 0.20)
- cluster_0.4: svm vs tabpfn_chemberta (P(svm>tabpfn_chemberta) = 0.00)
- property_0.25: svm vs tabpfn_chemberta (P(svm>tabpfn_chemberta) = 0.00)
- random: svm vs xgboost (P(svm>xgboost) = 0.00)
- cluster_0.8: svm vs xgboost (P(svm>xgboost) = 0.20)
- property_0.4: svm vs xgboost (P(svm>xgboost) = 0.20)
- property_0.25: svm vs xgboost (P(svm>xgboost) = 0.00)
- random: tabpfn vs tabpfn_chemberta (P(tabpfn>tabpfn_chemberta) = 0.20)
- cluster_0.4: tabpfn vs tabpfn_chemberta (P(tabpfn>tabpfn_chemberta) = 0.20)
- property_0.25: tabpfn vs tabpfn_chemberta (P(tabpfn>tabpfn_chemberta) = 0.00)
- random: tabpfn vs xgboost (P(tabpfn>xgboost) = 0.00)
- property_0.4: tabpfn vs xgboost (P(tabpfn>xgboost) = 0.00)
- random: tabpfn_chemberta vs xgboost (P(tabpfn_chemberta>xgboost) = 0.00)
- property_0.4: tabpfn_chemberta vs xgboost (P(tabpfn_chemberta>xgboost) = 0.00)

Robustness (slope of score vs difficulty, less negative = more robust):

- tabpfn_chemberta slope = -0.202 [-0.311, -0.049]  (r = -0.23)
- linear         slope = -0.325 [-0.394, -0.277]  (r = -0.36)
- chemberta_mlp  slope = -0.349 [-0.592, -0.095]  (r = -0.34)
- tabpfn         slope = -0.656 [-0.750, -0.505]  (r = -0.57)
- random_forest  slope = -0.689 [-0.856, -0.483]  (r = -0.60)
- knn            slope = -0.772 [-1.001, -0.422]  (r = -0.60)
- svm            slope = -0.930 [-1.013, -0.808]  (r = -0.65)
- catboost       slope = -0.941 [-1.109, -0.766]  (r = -0.73)
- lightgbm       slope = -0.984 [-1.293, -0.642]  (r = -0.66)
- xgboost        slope = -1.165 [-1.245, -1.034]  (r = -0.77)

Cross-axis check: the two hardest splits of each axis (`cluster_0.4` vs `property_0.25`) agree on model order with rho = +0.82 (1.0 would mean the axis identity does not matter once matched for difficulty).

Axis comparison at matched difficulty (structural cluster split minus property-extrapolation split, same rung): 7/30 (model, rung) cells differ significantly (95% CI excludes 0).
- lightgbm @ mild: structural harder than property by 0.081 [-0.144, -0.026]
- random_forest @ mild: structural harder than property by 0.076 [-0.154, -0.032]
- svm @ mild: structural harder than property by 0.070 [-0.125, -0.000]
- catboost @ mild: structural harder than property by 0.062 [-0.123, -0.001]
- tabpfn @ mild: structural harder than property by 0.056 [-0.113, -0.007]
- chemberta_mlp @ medium: structural easier than property by 0.077 [+0.030, +0.109]

Robustness slope by axis (structural vs property; large |diff| = a model is much more sensitive to one axis than the other):

```
axis              property  structural
model                                 
catboost            -1.077      -0.800
chemberta_mlp       -0.625      -0.230
knn                 -0.578      -0.736
lightgbm            -1.043      -0.895
linear              -0.603      -0.295
random_forest       -0.788      -0.569
svm                 -1.265      -0.733
tabpfn              -0.926      -0.406
tabpfn_chemberta    -0.490      -0.087
xgboost             -1.107      -1.215
```

## Metric-choice robustness

- Caution: RMSE (unlike Spearman rho) is not scale-free. The `linear` model on `Clearance_Hepatocyte_AZ` / `property_0.25` (seed 4) has RMSE = 2.33e+07 (vs a median of 47.0), i.e. a small number of (model, split, seed) cells extrapolate to extreme raw values even though their rank-based score looks unremarkable -- a caution for reading the raw-scale metrics in `results/raw_metrics/all_metrics.csv`.
- Classification ranking is consistent across metrics: mean-over-splits model order by ROC-AUC vs by accuracy has Spearman rho = 0.85 (averaged over endpoints).
