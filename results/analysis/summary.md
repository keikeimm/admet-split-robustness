# Analysis summary


## Cross-endpoint pattern (8 endpoints, 9-model grid)

```
               endpoint           task  n_molecules  difficulty_span  rank_corr_vs_scaffold_hardest  cross_axis_rank_corr  n_distinct_rank1_models  worst_robustness_slope
            BBB_Martins classification         1965            0.172                          0.283                 0.367                        2                  -0.591
Clearance_Hepatocyte_AZ     regression         1020            0.192                          0.567                 0.883                        3                  -1.165
 Clearance_Microsome_AZ     regression         1102            0.237                          0.850                 0.917                        3                  -0.779
                HIA_Hou classification          578            0.088                          0.849                 0.748                        5                  -0.359
        Half_Life_Obach     regression          665            0.160                          0.483                 0.683                        2                  -1.120
        Pgp_Broccatelli classification         1212            0.301                          0.817                 0.850                        4                  -0.334
          VDss_Lombardo     regression         1111            0.135                          0.800                 0.800                        3                  -1.334
                   hERG classification          645            0.220                          0.833                 0.683                        3                  -0.150
```

- The hardest split reorders the ranking (rank-corr vs scaffold < 0.7) for 3/8 endpoints; the rank-1 model changes across the sweep for 8/8.
- Mean hardest-split rank-corr: classification +0.70 (n=4) vs regression +0.67 (n=4).
- instability vs n_molecules: Spearman rho = +0.43 (n=8, indicative).
- instability vs difficulty_span: Spearman rho = -0.24 (n=8, indicative).
- instability vs worst_robustness_slope: Spearman rho = -0.38 (n=8, indicative).


## BBB_Martins

Family-mean primary score by split (columns easy → hard):

```
method                      random  cluster_0.8  property_0.6  scaffold  cluster_0.6  property_0.4  cluster_0.4  property_0.25
family                                                                                                                        
ChemBERTa + MLP              0.913        0.916         0.903     0.891        0.900         0.903        0.810          0.890
kernel / instance / linear   0.887        0.869         0.875     0.858        0.853         0.874        0.764          0.849
tree ensembles               0.926        0.929         0.918     0.918        0.908         0.912        0.850          0.884
```


Best model per split — random: random_forest / cluster_0.8: random_forest / property_0.6: random_forest / scaffold: random_forest / cluster_0.6: random_forest / property_0.4: random_forest / cluster_0.4: random_forest / property_0.25: chemberta_mlp


Spearman rank correlation of each split's full model order vs scaffold (seed-bootstrap 95% CI):

- random: rho = +0.83 [+0.66, +0.92]
- cluster_0.8: rho = +0.83 [+0.80, +0.98]
- property_0.6: rho = +0.97 [+0.75, +0.96]
- cluster_0.6: rho = +0.87 [+0.53, +0.94]
- property_0.4: rho = +0.83 [+0.48, +0.95]
- cluster_0.4: rho = +0.95 [+0.81, +0.97]
- property_0.25: rho = +0.28 [+0.17, +0.60]

Decisive model-pair flips vs scaffold (22; showing 12):

- random: catboost vs catboost_tuned (P(catboost>catboost_tuned) = 0.00)
- cluster_0.6: catboost vs catboost_tuned (P(catboost>catboost_tuned) = 0.00)
- property_0.4: catboost vs catboost_tuned (P(catboost>catboost_tuned) = 0.20)
- property_0.25: catboost vs chemberta_mlp (P(catboost>chemberta_mlp) = 0.00)
- property_0.4: catboost vs lightgbm (P(catboost>lightgbm) = 0.20)
- cluster_0.4: catboost vs lightgbm (P(catboost>lightgbm) = 0.20)
- property_0.25: catboost vs lightgbm (P(catboost>lightgbm) = 0.00)
- random: catboost vs xgboost (P(catboost>xgboost) = 0.20)
- cluster_0.8: catboost vs xgboost (P(catboost>xgboost) = 0.20)
- property_0.25: catboost_tuned vs chemberta_mlp (P(catboost_tuned>chemberta_mlp) = 0.00)
- property_0.6: catboost_tuned vs lightgbm (P(catboost_tuned>lightgbm) = 1.00)
- cluster_0.6: catboost_tuned vs lightgbm (P(catboost_tuned>lightgbm) = 1.00)

Robustness (slope of score vs difficulty, less negative = more robust):

- random_forest  slope = -0.289 [-0.360, -0.231]  (r = -0.73)
- lightgbm       slope = -0.306 [-0.412, -0.216]  (r = -0.75)
- catboost       slope = -0.312 [-0.433, -0.195]  (r = -0.71)
- svm            slope = -0.335 [-0.436, -0.218]  (r = -0.71)
- xgboost        slope = -0.338 [-0.440, -0.230]  (r = -0.75)
- catboost_tuned slope = -0.347 [-0.469, -0.222]  (r = -0.75)
- chemberta_mlp  slope = -0.383 [-0.496, -0.306]  (r = -0.74)
- linear         slope = -0.514 [-0.613, -0.420]  (r = -0.78)
- knn            slope = -0.591 [-0.713, -0.462]  (r = -0.75)

Cross-axis check: the two hardest splits of each axis (`cluster_0.4` vs `property_0.25`) agree on model order with rho = +0.37 (1.0 would mean the axis identity does not matter once matched for difficulty).

Axis comparison at matched difficulty (structural cluster split minus property-extrapolation split, same rung): 12/27 (model, rung) cells differ significantly (95% CI excludes 0).
- knn @ hard: structural harder than property by 0.126 [-0.178, -0.079]
- chemberta_mlp @ hard: structural harder than property by 0.081 [-0.101, -0.055]
- linear @ hard: structural harder than property by 0.068 [-0.114, -0.022]
- svm @ hard: structural harder than property by 0.061 [-0.090, -0.030]
- xgboost @ hard: structural harder than property by 0.044 [-0.066, -0.017]
- catboost_tuned @ hard: structural harder than property by 0.039 [-0.066, -0.010]

Robustness slope by axis (structural vs property; large |diff| = a model is much more sensitive to one axis than the other):

```
axis            property  structural
model                               
catboost          -0.283      -0.367
catboost_tuned    -0.303      -0.391
chemberta_mlp     -0.149      -0.476
knn               -0.216      -0.711
lightgbm          -0.261      -0.366
linear            -0.371      -0.551
random_forest     -0.337      -0.305
svm               -0.169      -0.401
xgboost           -0.272      -0.412
```


## Clearance_Hepatocyte_AZ

Family-mean primary score by split (columns easy → hard):

```
method                      random  cluster_0.8  property_0.6  scaffold  cluster_0.6  property_0.4  cluster_0.4  property_0.25
family                                                                                                                        
ChemBERTa + MLP              0.455        0.420         0.441     0.421        0.436         0.359        0.401          0.356
kernel / instance / linear   0.363        0.336         0.356     0.348        0.294         0.271        0.242          0.231
tree ensembles               0.502        0.413         0.480     0.442        0.421         0.423        0.299          0.328
```


Best model per split — random: catboost / cluster_0.8: catboost_tuned / property_0.6: catboost_tuned / scaffold: catboost_tuned / cluster_0.6: catboost_tuned / property_0.4: catboost_tuned / cluster_0.4: chemberta_mlp / property_0.25: chemberta_mlp


Spearman rank correlation of each split's full model order vs scaffold (seed-bootstrap 95% CI):

- random: rho = +0.63 [+0.42, +0.90]
- cluster_0.8: rho = +0.82 [+0.42, +0.90]
- property_0.6: rho = +0.83 [+0.61, +0.90]
- cluster_0.6: rho = +0.87 [+0.51, +0.90]
- property_0.4: rho = +0.82 [+0.63, +0.89]
- cluster_0.4: rho = +0.58 [+0.07, +0.73]
- property_0.25: rho = +0.57 [+0.11, +0.83]

Decisive model-pair flips vs scaffold (33; showing 12):

- cluster_0.4: catboost vs chemberta_mlp (P(catboost>chemberta_mlp) = 0.20)
- random: catboost vs random_forest (P(catboost>random_forest) = 0.80)
- property_0.6: catboost vs random_forest (P(catboost>random_forest) = 0.80)
- cluster_0.4: catboost_tuned vs chemberta_mlp (P(catboost_tuned>chemberta_mlp) = 0.00)
- random: chemberta_mlp vs lightgbm (P(chemberta_mlp>lightgbm) = 0.20)
- property_0.6: chemberta_mlp vs lightgbm (P(chemberta_mlp>lightgbm) = 0.00)
- cluster_0.4: chemberta_mlp vs random_forest (P(chemberta_mlp>random_forest) = 0.80)
- random: chemberta_mlp vs svm (P(chemberta_mlp>svm) = 0.80)
- cluster_0.8: chemberta_mlp vs svm (P(chemberta_mlp>svm) = 0.80)
- cluster_0.6: chemberta_mlp vs svm (P(chemberta_mlp>svm) = 1.00)
- property_0.4: chemberta_mlp vs svm (P(chemberta_mlp>svm) = 0.80)
- cluster_0.4: chemberta_mlp vs svm (P(chemberta_mlp>svm) = 1.00)

Robustness (slope of score vs difficulty, less negative = more robust):

- linear         slope = -0.325 [-0.394, -0.277]  (r = -0.36)
- chemberta_mlp  slope = -0.349 [-0.592, -0.095]  (r = -0.34)
- random_forest  slope = -0.689 [-0.856, -0.483]  (r = -0.60)
- knn            slope = -0.772 [-1.001, -0.422]  (r = -0.60)
- catboost_tuned slope = -0.833 [-1.004, -0.608]  (r = -0.70)
- svm            slope = -0.930 [-1.013, -0.808]  (r = -0.65)
- catboost       slope = -0.941 [-1.109, -0.766]  (r = -0.73)
- lightgbm       slope = -0.984 [-1.293, -0.642]  (r = -0.66)
- xgboost        slope = -1.165 [-1.245, -1.034]  (r = -0.77)

Cross-axis check: the two hardest splits of each axis (`cluster_0.4` vs `property_0.25`) agree on model order with rho = +0.88 (1.0 would mean the axis identity does not matter once matched for difficulty).

Axis comparison at matched difficulty (structural cluster split minus property-extrapolation split, same rung): 6/27 (model, rung) cells differ significantly (95% CI excludes 0).
- lightgbm @ mild: structural harder than property by 0.081 [-0.144, -0.026]
- random_forest @ mild: structural harder than property by 0.076 [-0.154, -0.032]
- catboost_tuned @ mild: structural harder than property by 0.070 [-0.112, -0.026]
- svm @ mild: structural harder than property by 0.070 [-0.125, -0.000]
- catboost @ mild: structural harder than property by 0.062 [-0.126, -0.001]
- chemberta_mlp @ medium: structural easier than property by 0.077 [+0.030, +0.109]

Robustness slope by axis (structural vs property; large |diff| = a model is much more sensitive to one axis than the other):

```
axis            property  structural
model                               
catboost          -1.077      -0.800
catboost_tuned    -1.021      -0.647
chemberta_mlp     -0.625      -0.230
knn               -0.578      -0.736
lightgbm          -1.043      -0.895
linear            -0.603      -0.295
random_forest     -0.788      -0.569
svm               -1.265      -0.733
xgboost           -1.107      -1.215
```


## Clearance_Microsome_AZ

Family-mean primary score by split (columns easy → hard):

```
method                      random  cluster_0.8  property_0.6  scaffold  cluster_0.6  property_0.4  cluster_0.4  property_0.25
family                                                                                                                        
ChemBERTa + MLP              0.600        0.524         0.492     0.529        0.451         0.398        0.354          0.339
kernel / instance / linear   0.445        0.429         0.383     0.343        0.315         0.284        0.240          0.188
tree ensembles               0.608        0.602         0.559     0.541        0.488         0.470        0.432          0.360
```


Best model per split — random: random_forest / cluster_0.8: catboost_tuned / property_0.6: lightgbm / scaffold: catboost_tuned / cluster_0.6: random_forest / property_0.4: lightgbm / cluster_0.4: lightgbm / property_0.25: lightgbm


Spearman rank correlation of each split's full model order vs scaffold (seed-bootstrap 95% CI):

- random: rho = +0.70 [+0.52, +0.95]
- cluster_0.8: rho = +0.82 [+0.50, +0.88]
- property_0.6: rho = +0.87 [+0.45, +0.98]
- cluster_0.6: rho = +0.57 [+0.59, +0.92]
- property_0.4: rho = +0.93 [+0.66, +0.98]
- cluster_0.4: rho = +0.85 [+0.35, +0.95]
- property_0.25: rho = +0.97 [+0.61, +0.97]

Decisive model-pair flips vs scaffold (15; showing 12):

- cluster_0.6: catboost vs catboost_tuned (P(catboost>catboost_tuned) = 0.80)
- property_0.6: catboost vs lightgbm (P(catboost>lightgbm) = 0.20)
- random: catboost vs random_forest (P(catboost>random_forest) = 0.20)
- cluster_0.8: catboost vs random_forest (P(catboost>random_forest) = 0.00)
- cluster_0.4: catboost vs xgboost (P(catboost>xgboost) = 0.20)
- random: catboost_tuned vs lightgbm (P(catboost_tuned>lightgbm) = 0.80)
- cluster_0.8: catboost_tuned vs lightgbm (P(catboost_tuned>lightgbm) = 0.80)
- cluster_0.6: catboost_tuned vs xgboost (P(catboost_tuned>xgboost) = 0.20)
- cluster_0.8: chemberta_mlp vs xgboost (P(chemberta_mlp>xgboost) = 0.20)
- property_0.6: chemberta_mlp vs xgboost (P(chemberta_mlp>xgboost) = 0.20)
- cluster_0.6: chemberta_mlp vs xgboost (P(chemberta_mlp>xgboost) = 0.20)
- property_0.4: chemberta_mlp vs xgboost (P(chemberta_mlp>xgboost) = 0.20)

Robustness (slope of score vs difficulty, less negative = more robust):

- xgboost        slope = -0.429 [-0.651, -0.195]  (r = -0.45)
- linear         slope = -0.451 [-0.599, -0.259]  (r = -0.48)
- lightgbm       slope = -0.534 [-0.707, -0.371]  (r = -0.59)
- chemberta_mlp  slope = -0.559 [-0.637, -0.463]  (r = -0.59)
- catboost       slope = -0.573 [-0.679, -0.429]  (r = -0.62)
- catboost_tuned slope = -0.610 [-0.655, -0.552]  (r = -0.67)
- random_forest  slope = -0.628 [-0.750, -0.503]  (r = -0.57)
- svm            slope = -0.656 [-0.834, -0.510]  (r = -0.60)
- knn            slope = -0.779 [-0.960, -0.590]  (r = -0.63)

Cross-axis check: the two hardest splits of each axis (`cluster_0.4` vs `property_0.25`) agree on model order with rho = +0.92 (1.0 would mean the axis identity does not matter once matched for difficulty).

Axis comparison at matched difficulty (structural cluster split minus property-extrapolation split, same rung): 3/27 (model, rung) cells differ significantly (95% CI excludes 0).
- chemberta_mlp @ medium: structural easier than property by 0.053 [+0.010, +0.099]
- xgboost @ mild: structural easier than property by 0.059 [+0.031, +0.087]
- catboost_tuned @ hard: structural easier than property by 0.061 [+0.008, +0.139]

Robustness slope by axis (structural vs property; large |diff| = a model is much more sensitive to one axis than the other):

```
axis            property  structural
model                               
catboost          -1.202      -0.582
catboost_tuned    -1.323      -0.613
chemberta_mlp     -1.271      -0.641
knn               -1.610      -0.806
lightgbm          -1.095      -0.516
linear            -1.168      -0.460
random_forest     -1.577      -0.637
svm               -1.420      -0.635
xgboost           -1.105      -0.442
```


## HIA_Hou

Family-mean primary score by split (columns easy → hard):

```
method                      random  cluster_0.8  property_0.6  scaffold  cluster_0.6  property_0.4  cluster_0.4  property_0.25
family                                                                                                                        
ChemBERTa + MLP              0.954        0.858         0.931     0.934        0.941         0.922        0.897          0.901
kernel / instance / linear   0.927        0.885         0.904     0.880        0.904         0.900        0.895          0.876
tree ensembles               0.988        0.956         0.967     0.979        0.978         0.950        0.985          0.936
```


Best model per split — random: catboost / cluster_0.8: random_forest / property_0.6: xgboost / scaffold: catboost / cluster_0.6: xgboost / property_0.4: catboost / cluster_0.4: catboost / property_0.25: lightgbm


Spearman rank correlation of each split's full model order vs scaffold (seed-bootstrap 95% CI):

- random: rho = +1.00 [+0.62, +1.00]
- cluster_0.8: rho = +0.71 [+0.39, +0.92]
- property_0.6: rho = +0.88 [+0.41, +0.92]
- cluster_0.6: rho = +0.88 [+0.13, +0.98]
- property_0.4: rho = +0.78 [+0.39, +0.85]
- cluster_0.4: rho = +0.93 [+0.68, +0.98]
- property_0.25: rho = +0.85 [+0.41, +0.95]

Decisive model-pair flips vs scaffold (25; showing 12):

- cluster_0.8: catboost vs lightgbm (P(catboost>lightgbm) = 0.20)
- cluster_0.8: catboost vs random_forest (P(catboost>random_forest) = 0.20)
- cluster_0.8: catboost vs xgboost (P(catboost>xgboost) = 0.20)
- cluster_0.8: catboost_tuned vs lightgbm (P(catboost_tuned>lightgbm) = 0.20)
- cluster_0.8: catboost_tuned vs random_forest (P(catboost_tuned>random_forest) = 0.20)
- cluster_0.8: catboost_tuned vs xgboost (P(catboost_tuned>xgboost) = 0.20)
- random: chemberta_mlp vs linear (P(chemberta_mlp>linear) = 0.20)
- cluster_0.8: chemberta_mlp vs linear (P(chemberta_mlp>linear) = 0.00)
- property_0.6: chemberta_mlp vs linear (P(chemberta_mlp>linear) = 0.00)
- cluster_0.6: chemberta_mlp vs linear (P(chemberta_mlp>linear) = 0.20)
- property_0.4: chemberta_mlp vs linear (P(chemberta_mlp>linear) = 0.20)
- cluster_0.4: chemberta_mlp vs linear (P(chemberta_mlp>linear) = 0.00)

Robustness (slope of score vs difficulty, less negative = more robust):

- chemberta_mlp  slope = -0.060 [-0.278, +0.108]  (r = -0.04)
- linear         slope = -0.182 [-0.350, +0.017]  (r = -0.25)
- lightgbm       slope = -0.188 [-0.279, -0.096]  (r = -0.30)
- catboost       slope = -0.197 [-0.324, -0.081]  (r = -0.32)
- catboost_tuned slope = -0.197 [-0.324, -0.081]  (r = -0.32)
- svm            slope = -0.207 [-0.337, -0.087]  (r = -0.22)
- xgboost        slope = -0.319 [-0.423, -0.202]  (r = -0.46)
- random_forest  slope = -0.336 [-0.445, -0.209]  (r = -0.47)
- knn            slope = -0.359 [-0.763, +0.059]  (r = -0.23)

Cross-axis check: the two hardest splits of each axis (`cluster_0.4` vs `property_0.25`) agree on model order with rho = +0.75 (1.0 would mean the axis identity does not matter once matched for difficulty).

Axis comparison at matched difficulty (structural cluster split minus property-extrapolation split, same rung): 10/27 (model, rung) cells differ significantly (95% CI excludes 0).
- chemberta_mlp @ mild: structural harder than property by 0.073 [-0.146, -0.004]
- chemberta_mlp @ medium: structural easier than property by 0.019 [+0.000, +0.037]
- lightgbm @ medium: structural easier than property by 0.027 [+0.005, +0.043]
- linear @ hard: structural easier than property by 0.033 [+0.005, +0.061]
- xgboost @ medium: structural easier than property by 0.034 [+0.004, +0.055]
- lightgbm @ hard: structural easier than property by 0.036 [+0.016, +0.050]

Robustness slope by axis (structural vs property; large |diff| = a model is much more sensitive to one axis than the other):

```
axis            property  structural
model                               
catboost          -0.426       0.135
catboost_tuned    -0.426       0.135
chemberta_mlp     -0.412       0.029
knn               -0.516      -0.474
lightgbm          -0.391       0.088
linear            -0.299       0.017
random_forest     -0.522       0.085
svm               -0.407       0.104
xgboost           -0.498       0.053
```


## Half_Life_Obach

Family-mean primary score by split (columns easy → hard):

```
method                      random  cluster_0.8  property_0.6  scaffold  cluster_0.6  property_0.4  cluster_0.4  property_0.25
family                                                                                                                        
ChemBERTa + MLP              0.498        0.425         0.509     0.461        0.457         0.460        0.369          0.327
kernel / instance / linear   0.456        0.452         0.454     0.366        0.381         0.473        0.299          0.376
tree ensembles               0.505        0.509         0.592     0.483        0.499         0.578        0.392          0.439
```


Best model per split — random: random_forest / cluster_0.8: random_forest / property_0.6: random_forest / scaffold: random_forest / cluster_0.6: random_forest / property_0.4: random_forest / cluster_0.4: random_forest / property_0.25: svm


Spearman rank correlation of each split's full model order vs scaffold (seed-bootstrap 95% CI):

- random: rho = +0.60 [+0.22, +0.68]
- cluster_0.8: rho = +0.68 [+0.27, +0.92]
- property_0.6: rho = +0.73 [+0.31, +0.95]
- cluster_0.6: rho = +0.95 [+0.47, +0.95]
- property_0.4: rho = +0.83 [+0.24, +0.87]
- cluster_0.4: rho = +0.87 [-0.06, +0.90]
- property_0.25: rho = +0.48 [+0.04, +0.75]

Decisive model-pair flips vs scaffold (40; showing 12):

- property_0.6: catboost vs catboost_tuned (P(catboost>catboost_tuned) = 0.80)
- property_0.4: catboost vs catboost_tuned (P(catboost>catboost_tuned) = 0.80)
- cluster_0.8: catboost vs chemberta_mlp (P(catboost>chemberta_mlp) = 0.80)
- property_0.6: catboost vs chemberta_mlp (P(catboost>chemberta_mlp) = 0.80)
- cluster_0.6: catboost vs chemberta_mlp (P(catboost>chemberta_mlp) = 0.80)
- property_0.4: catboost vs chemberta_mlp (P(catboost>chemberta_mlp) = 1.00)
- cluster_0.4: catboost vs chemberta_mlp (P(catboost>chemberta_mlp) = 0.80)
- property_0.25: catboost vs chemberta_mlp (P(catboost>chemberta_mlp) = 1.00)
- cluster_0.8: catboost vs svm (P(catboost>svm) = 0.20)
- property_0.25: catboost vs svm (P(catboost>svm) = 0.20)
- random: catboost_tuned vs random_forest (P(catboost_tuned>random_forest) = 0.00)
- property_0.6: catboost_tuned vs random_forest (P(catboost_tuned>random_forest) = 0.00)

Robustness (slope of score vs difficulty, less negative = more robust):

- linear         slope = -0.396 [-0.636, -0.076]  (r = -0.25)
- svm            slope = -0.472 [-0.848, -0.114]  (r = -0.36)
- random_forest  slope = -0.513 [-0.886, -0.196]  (r = -0.39)
- catboost       slope = -0.524 [-0.830, -0.286]  (r = -0.39)
- catboost_tuned slope = -0.582 [-1.068, -0.261]  (r = -0.43)
- xgboost        slope = -0.646 [-1.088, -0.183]  (r = -0.42)
- chemberta_mlp  slope = -0.709 [-1.035, -0.394]  (r = -0.48)
- lightgbm       slope = -0.815 [-1.057, -0.545]  (r = -0.52)
- knn            slope = -1.120 [-1.332, -0.810]  (r = -0.66)

Cross-axis check: the two hardest splits of each axis (`cluster_0.4` vs `property_0.25`) agree on model order with rho = +0.68 (1.0 would mean the axis identity does not matter once matched for difficulty).

Axis comparison at matched difficulty (structural cluster split minus property-extrapolation split, same rung): 16/27 (model, rung) cells differ significantly (95% CI excludes 0).
- linear @ hard: structural harder than property by 0.155 [-0.273, -0.071]
- linear @ medium: structural harder than property by 0.143 [-0.189, -0.101]
- svm @ hard: structural harder than property by 0.132 [-0.202, -0.059]
- svm @ medium: structural harder than property by 0.105 [-0.168, -0.043]
- xgboost @ mild: structural harder than property by 0.103 [-0.157, -0.049]
- xgboost @ medium: structural harder than property by 0.096 [-0.161, -0.030]

Robustness slope by axis (structural vs property; large |diff| = a model is much more sensitive to one axis than the other):

```
axis            property  structural
model                               
catboost          -0.356      -0.656
catboost_tuned    -0.437      -0.720
chemberta_mlp     -0.923      -0.561
knn               -1.070      -1.054
lightgbm          -0.682      -0.955
linear             0.002      -0.975
random_forest     -0.439      -0.552
svm               -0.180      -0.978
xgboost           -0.611      -0.544
```


## Pgp_Broccatelli

Family-mean primary score by split (columns easy → hard):

```
method                      random  cluster_0.8  property_0.6  scaffold  cluster_0.6  property_0.4  cluster_0.4  property_0.25
family                                                                                                                        
ChemBERTa + MLP              0.928        0.931         0.936     0.904        0.904         0.919        0.870          0.924
kernel / instance / linear   0.934        0.926         0.919     0.898        0.889         0.916        0.853          0.897
tree ensembles               0.948        0.950         0.945     0.933        0.937         0.939        0.914          0.928
```


Best model per split — random: random_forest / cluster_0.8: xgboost / property_0.6: random_forest / scaffold: random_forest / cluster_0.6: random_forest / property_0.4: xgboost / cluster_0.4: catboost / property_0.25: lightgbm


Spearman rank correlation of each split's full model order vs scaffold (seed-bootstrap 95% CI):

- random: rho = +0.87 [+0.60, +0.93]
- cluster_0.8: rho = +0.70 [+0.54, +0.93]
- property_0.6: rho = +1.00 [+0.59, +0.98]
- cluster_0.6: rho = +0.95 [+0.53, +0.97]
- property_0.4: rho = +0.67 [+0.49, +0.90]
- cluster_0.4: rho = +0.92 [+0.84, +0.98]
- property_0.25: rho = +0.82 [+0.55, +0.92]

Decisive model-pair flips vs scaffold (14; showing 12):

- property_0.25: catboost vs lightgbm (P(catboost>lightgbm) = 0.20)
- cluster_0.4: catboost vs random_forest (P(catboost>random_forest) = 0.80)
- property_0.25: catboost vs random_forest (P(catboost>random_forest) = 1.00)
- cluster_0.8: catboost vs xgboost (P(catboost>xgboost) = 0.00)
- cluster_0.8: catboost_tuned vs random_forest (P(catboost_tuned>random_forest) = 0.80)
- cluster_0.4: catboost_tuned vs random_forest (P(catboost_tuned>random_forest) = 0.80)
- property_0.25: catboost_tuned vs random_forest (P(catboost_tuned>random_forest) = 0.80)
- property_0.4: catboost_tuned vs xgboost (P(catboost_tuned>xgboost) = 0.20)
- random: chemberta_mlp vs linear (P(chemberta_mlp>linear) = 0.20)
- cluster_0.8: chemberta_mlp vs linear (P(chemberta_mlp>linear) = 0.00)
- property_0.25: chemberta_mlp vs svm (P(chemberta_mlp>svm) = 1.00)
- property_0.25: lightgbm vs random_forest (P(lightgbm>random_forest) = 1.00)

Robustness (slope of score vs difficulty, less negative = more robust):

- catboost       slope = -0.071 [-0.096, -0.040]  (r = -0.43)
- catboost_tuned slope = -0.086 [-0.113, -0.050]  (r = -0.47)
- random_forest  slope = -0.101 [-0.137, -0.069]  (r = -0.51)
- lightgbm       slope = -0.110 [-0.155, -0.065]  (r = -0.49)
- xgboost        slope = -0.133 [-0.162, -0.101]  (r = -0.58)
- chemberta_mlp  slope = -0.150 [-0.204, -0.072]  (r = -0.54)
- svm            slope = -0.151 [-0.180, -0.108]  (r = -0.68)
- linear         slope = -0.176 [-0.202, -0.141]  (r = -0.67)
- knn            slope = -0.334 [-0.408, -0.248]  (r = -0.82)

Cross-axis check: the two hardest splits of each axis (`cluster_0.4` vs `property_0.25`) agree on model order with rho = +0.85 (1.0 would mean the axis identity does not matter once matched for difficulty).

Axis comparison at matched difficulty (structural cluster split minus property-extrapolation split, same rung): 6/27 (model, rung) cells differ significantly (95% CI excludes 0).
- knn @ hard: structural harder than property by 0.058 [-0.087, -0.028]
- chemberta_mlp @ hard: structural harder than property by 0.054 [-0.098, -0.003]
- linear @ hard: structural harder than property by 0.045 [-0.073, -0.013]
- knn @ medium: structural harder than property by 0.039 [-0.067, -0.007]
- linear @ medium: structural harder than property by 0.028 [-0.044, -0.013]
- chemberta_mlp @ medium: structural harder than property by 0.015 [-0.025, -0.005]

Robustness slope by axis (structural vs property; large |diff| = a model is much more sensitive to one axis than the other):

```
axis            property  structural
model                               
catboost          -0.053      -0.077
catboost_tuned    -0.066      -0.091
chemberta_mlp     -0.021      -0.197
knn               -0.222      -0.376
lightgbm          -0.049      -0.133
linear            -0.081      -0.221
random_forest     -0.085      -0.105
svm               -0.086      -0.175
xgboost           -0.079      -0.151
```


## VDss_Lombardo

Family-mean primary score by split (columns easy → hard):

```
method                      random  cluster_0.8  property_0.6  scaffold  cluster_0.6  property_0.4  cluster_0.4  property_0.25
family                                                                                                                        
ChemBERTa + MLP              0.673        0.676         0.694     0.636        0.609         0.582        0.527          0.500
kernel / instance / linear   0.621        0.583         0.583     0.566        0.517         0.537        0.468          0.375
tree ensembles               0.725        0.726         0.746     0.714        0.687         0.678        0.634          0.548
```


Best model per split — random: catboost / cluster_0.8: catboost / property_0.6: catboost / scaffold: random_forest / cluster_0.6: random_forest / property_0.4: random_forest / cluster_0.4: catboost_tuned / property_0.25: catboost


Spearman rank correlation of each split's full model order vs scaffold (seed-bootstrap 95% CI):

- random: rho = +0.77 [+0.49, +0.93]
- cluster_0.8: rho = +0.97 [+0.68, +0.98]
- property_0.6: rho = +0.95 [+0.53, +0.98]
- cluster_0.6: rho = +0.98 [+0.73, +1.00]
- property_0.4: rho = +0.98 [+0.63, +0.97]
- cluster_0.4: rho = +0.88 [+0.60, +0.92]
- property_0.25: rho = +0.80 [+0.42, +0.84]

Decisive model-pair flips vs scaffold (18; showing 12):

- cluster_0.4: catboost vs catboost_tuned (P(catboost>catboost_tuned) = 0.20)
- random: catboost vs random_forest (P(catboost>random_forest) = 1.00)
- property_0.6: catboost vs random_forest (P(catboost>random_forest) = 0.80)
- cluster_0.4: catboost vs random_forest (P(catboost>random_forest) = 0.80)
- property_0.25: catboost vs random_forest (P(catboost>random_forest) = 1.00)
- cluster_0.4: catboost_tuned vs lightgbm (P(catboost_tuned>lightgbm) = 1.00)
- cluster_0.4: catboost_tuned vs random_forest (P(catboost_tuned>random_forest) = 0.80)
- property_0.25: catboost_tuned vs random_forest (P(catboost_tuned>random_forest) = 0.80)
- random: catboost_tuned vs svm (P(catboost_tuned>svm) = 0.20)
- cluster_0.4: catboost_tuned vs xgboost (P(catboost_tuned>xgboost) = 1.00)
- property_0.25: catboost_tuned vs xgboost (P(catboost_tuned>xgboost) = 0.80)
- random: lightgbm vs random_forest (P(lightgbm>random_forest) = 0.80)

Robustness (slope of score vs difficulty, less negative = more robust):

- catboost_tuned slope = -0.886 [-1.033, -0.773]  (r = -0.68)
- lightgbm       slope = -0.923 [-1.104, -0.784]  (r = -0.70)
- random_forest  slope = -0.924 [-1.074, -0.755]  (r = -0.66)
- xgboost        slope = -0.931 [-1.062, -0.778]  (r = -0.70)
- catboost       slope = -0.932 [-1.064, -0.784]  (r = -0.71)
- svm            slope = -1.173 [-1.336, -1.006]  (r = -0.73)
- chemberta_mlp  slope = -1.229 [-1.612, -0.885]  (r = -0.77)
- linear         slope = -1.232 [-1.502, -0.882]  (r = -0.75)
- knn            slope = -1.334 [-1.637, -1.042]  (r = -0.73)

Cross-axis check: the two hardest splits of each axis (`cluster_0.4` vs `property_0.25`) agree on model order with rho = +0.80 (1.0 would mean the axis identity does not matter once matched for difficulty).

Axis comparison at matched difficulty (structural cluster split minus property-extrapolation split, same rung): 7/27 (model, rung) cells differ significantly (95% CI excludes 0).
- lightgbm @ hard: structural easier than property by 0.058 [+0.010, +0.125]
- xgboost @ hard: structural easier than property by 0.071 [+0.011, +0.145]
- catboost @ hard: structural easier than property by 0.078 [+0.011, +0.172]
- random_forest @ hard: structural easier than property by 0.107 [+0.049, +0.177]
- knn @ hard: structural easier than property by 0.109 [+0.029, +0.193]
- catboost_tuned @ hard: structural easier than property by 0.121 [+0.068, +0.185]

Robustness slope by axis (structural vs property; large |diff| = a model is much more sensitive to one axis than the other):

```
axis            property  structural
model                               
catboost          -1.247      -0.602
catboost_tuned    -1.292      -0.430
chemberta_mlp     -1.310      -1.026
knn               -1.737      -1.041
lightgbm          -1.151      -0.702
linear            -1.466      -1.041
random_forest     -1.267      -0.545
svm               -1.582      -0.788
xgboost           -1.204      -0.646
```


## hERG

Family-mean primary score by split (columns easy → hard):

```
method                      random  cluster_0.8  property_0.6  scaffold  cluster_0.6  property_0.4  cluster_0.4  property_0.25
family                                                                                                                        
ChemBERTa + MLP              0.791        0.764         0.834     0.772        0.785         0.814        0.790          0.776
kernel / instance / linear   0.804        0.794         0.856     0.816        0.798         0.847        0.736          0.846
tree ensembles               0.846        0.856         0.881     0.858        0.850         0.882        0.827          0.886
```


Best model per split — random: random_forest / cluster_0.8: random_forest / property_0.6: svm / scaffold: random_forest / cluster_0.6: random_forest / property_0.4: random_forest / cluster_0.4: random_forest / property_0.25: catboost


Spearman rank correlation of each split's full model order vs scaffold (seed-bootstrap 95% CI):

- random: rho = +0.88 [+0.37, +0.94]
- cluster_0.8: rho = +0.95 [+0.40, +0.98]
- property_0.6: rho = +0.70 [+0.40, +0.92]
- cluster_0.6: rho = +0.83 [+0.42, +0.93]
- property_0.4: rho = +0.87 [+0.49, +0.93]
- cluster_0.4: rho = +0.90 [+0.34, +0.89]
- property_0.25: rho = +0.83 [+0.43, +0.95]

Decisive model-pair flips vs scaffold (12):

- random: catboost vs catboost_tuned (P(catboost>catboost_tuned) = 0.80)
- cluster_0.6: catboost vs catboost_tuned (P(catboost>catboost_tuned) = 0.80)
- property_0.6: catboost vs svm (P(catboost>svm) = 0.20)
- property_0.4: catboost vs svm (P(catboost>svm) = 0.20)
- property_0.6: catboost_tuned vs svm (P(catboost_tuned>svm) = 0.00)
- random: chemberta_mlp vs knn (P(chemberta_mlp>knn) = 0.80)
- cluster_0.6: chemberta_mlp vs knn (P(chemberta_mlp>knn) = 0.80)
- cluster_0.4: chemberta_mlp vs knn (P(chemberta_mlp>knn) = 1.00)
- random: lightgbm vs svm (P(lightgbm>svm) = 0.80)
- cluster_0.4: lightgbm vs svm (P(lightgbm>svm) = 0.80)
- property_0.6: svm vs xgboost (P(svm>xgboost) = 1.00)
- property_0.25: svm vs xgboost (P(svm>xgboost) = 0.80)

Robustness (slope of score vs difficulty, less negative = more robust):

- catboost_tuned slope = +0.071 [-0.093, +0.220]  (r = +0.17)
- svm            slope = +0.020 [-0.110, +0.163]  (r = +0.04)
- lightgbm       slope = +0.005 [-0.104, +0.112]  (r = +0.01)
- catboost       slope = -0.009 [-0.094, +0.060]  (r = -0.02)
- xgboost        slope = -0.026 [-0.106, +0.031]  (r = -0.07)
- chemberta_mlp  slope = -0.041 [-0.258, +0.160]  (r = -0.07)
- random_forest  slope = -0.043 [-0.170, +0.060]  (r = -0.11)
- linear         slope = -0.102 [-0.221, -0.012]  (r = -0.17)
- knn            slope = -0.150 [-0.516, +0.058]  (r = -0.19)

Cross-axis check: the two hardest splits of each axis (`cluster_0.4` vs `property_0.25`) agree on model order with rho = +0.68 (1.0 would mean the axis identity does not matter once matched for difficulty).

Axis comparison at matched difficulty (structural cluster split minus property-extrapolation split, same rung): 19/27 (model, rung) cells differ significantly (95% CI excludes 0).
- knn @ hard: structural harder than property by 0.143 [-0.229, -0.078]
- linear @ hard: structural harder than property by 0.104 [-0.153, -0.062]
- svm @ hard: structural harder than property by 0.082 [-0.119, -0.053]
- catboost @ hard: structural harder than property by 0.081 [-0.113, -0.057]
- svm @ mild: structural harder than property by 0.072 [-0.098, -0.040]
- chemberta_mlp @ mild: structural harder than property by 0.071 [-0.118, -0.019]

Robustness slope by axis (structural vs property; large |diff| = a model is much more sensitive to one axis than the other):

```
axis            property  structural
model                               
catboost           0.190      -0.074
catboost_tuned     0.223       0.056
chemberta_mlp     -0.140       0.032
knn                0.172      -0.282
lightgbm           0.110      -0.030
linear             0.041      -0.221
random_forest      0.108      -0.087
svm                0.187      -0.035
xgboost            0.091      -0.029
```


## Does the split axis matter? (mixed-effects interaction test)

Model: `score ~ difficulty * axis` on the 6 parametrised splits (3 per axis), random per-model intercept + slope, per-seed variance component. The `difficulty:axis` coefficient is how much the score-vs-difficulty slope changes on the structural axis relative to the property axis: **negative = degradation steeper on the structural axis, positive = steeper on the property axis.**

- BBB_Martins: coef = -0.233 (SE 0.051, z = -4.59, p = 4.33e-06) — significant (harder axis: structural), FDR-adjusted p = 8.67e-06 (survives).
- Clearance_Hepatocyte_AZ: coef = +0.340 (SE 0.142, z = +2.39, p = 0.0168) — significant (harder axis: property), FDR-adjusted p = 0.0225 (survives).
- Clearance_Microsome_AZ: coef = +0.814 (SE 0.146, z = +5.57, p = 2.6e-08) — significant (harder axis: property), FDR-adjusted p = 1.04e-07 (survives).
- HIA_Hou: coef = +0.576 (SE 0.120, z = +4.81, p = 1.47e-06) — significant (harder axis: property), FDR-adjusted p = 3.93e-06 (survives).
- Half_Life_Obach: coef = +0.054 (SE 0.158, z = +0.34, p = 0.731) — not significant, FDR-adjusted p = 0.835 (does not survive).
- Pgp_Broccatelli: coef = -0.094 (SE 0.029, z = -3.23, p = 0.00125) — significant (harder axis: structural), FDR-adjusted p = 0.00201 (survives).
- VDss_Lombardo: coef = +0.831 (SE 0.124, z = +6.71, p = 1.91e-11) — significant (harder axis: property), FDR-adjusted p = 1.53e-10 (survives).
- hERG: coef = -0.010 (SE 0.064, z = -0.15, p = 0.881) — not significant, FDR-adjusted p = 0.881 (does not survive).
- pooled (z-scored): coef = +0.611 (SE 0.464, z = +1.32, p = 0.188) — not significant.

The axis significantly modifies the degradation slope for 6/8 endpoints (uncorrected p < 0.05); 6/8 survive a Benjamini-Hochberg FDR correction across the 8 tests. The sign flips between endpoints (structural harder for the classification endpoints where it is significant, property harder for the regression ones), so the pooled effect is null.


## TabPFN variants (opt-in add-on; anchor endpoints only)


**BBB_Martins** (metric roc_auc; CatBoost scaffold mean 0.921) — TabPFN tops: no split
- tabpfn: slope -0.339 [-0.423, -0.248]; scaffold 0.913; cluster_0.4 0.836; property_0.25 0.867
- tabpfn_chemberta: slope -0.389 [-0.497, -0.278]; scaffold 0.892; cluster_0.4 0.820; property_0.25 0.867

**Clearance_Hepatocyte_AZ** (metric spearman; CatBoost scaffold mean 0.460) — TabPFN tops: no split
- tabpfn: slope -0.656 [-0.750, -0.505]; scaffold 0.433; cluster_0.4 0.293; property_0.25 0.264
- tabpfn_chemberta: slope -0.202 [-0.311, -0.049]; scaffold 0.426; cluster_0.4 0.394; property_0.25 0.348

## Metric-choice robustness

- Caution: RMSE (unlike Spearman rho) is not scale-free. The `linear` model on `VDss_Lombardo` / `property_0.25` (seed 2) has RMSE = 5.13e+16 (vs a median of 34.3), i.e. a small number of (model, split, seed) cells extrapolate to extreme raw values even though their rank-based score looks unremarkable -- a caution for reading the raw-scale metrics in `results/raw_metrics/all_metrics.csv`.
- Classification ranking is consistent across metrics: mean-over-splits model order by ROC-AUC vs by accuracy has Spearman rho = 0.89 (averaged over endpoints).
