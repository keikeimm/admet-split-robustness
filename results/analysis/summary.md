# Analysis summary


## Cross-endpoint pattern (8 endpoints, 9-model grid)

```
               endpoint           task  n_molecules  difficulty_span  rank_corr_vs_scaffold_hardest  cross_axis_rank_corr  n_distinct_rank1_models  worst_robustness_slope
            BBB_Martins classification         1965            0.158                          0.283                 0.233                        2                  -0.570
Clearance_Hepatocyte_AZ     regression         1020            0.199                          0.567                 0.233                        4                  -1.183
 Clearance_Microsome_AZ     regression         1102            0.270                          0.817                 0.800                        3                  -0.773
                HIA_Hou classification          578            0.091                          0.849                 0.748                        5                  -0.367
        Half_Life_Obach     regression          665            0.161                          0.483                 0.517                        2                  -1.116
        Pgp_Broccatelli classification         1212            0.295                          0.817                 0.733                        5                  -0.408
          VDss_Lombardo     regression         1111            0.136                          0.800                 0.800                        3                  -1.358
                   hERG classification          645            0.221                          0.833                 0.683                        3                  -0.266
```

- The hardest split reorders the ranking (rank-corr vs scaffold < 0.7) for 3/8 endpoints; the rank-1 model changes across the sweep for 8/8.
- Mean hardest-split rank-corr: classification +0.70 (n=4) vs regression +0.67 (n=4).
- instability vs n_molecules: Spearman rho = +0.57 (n=8, indicative).
- instability vs difficulty_span: Spearman rho = -0.11 (n=8, indicative).
- instability vs worst_robustness_slope: Spearman rho = -0.62 (n=8, indicative).

## Is the ranking change bigger than seed noise?

Largest rank-1 lead change per endpoint (paired seed bootstrap; selected on the observed margin, so descriptive):

- BBB_Martins: chemberta_mlp over random_forest at property_0.25, +0.005 (95% CI [-0.002, +0.011]), lead change held in 94% of resamples (both orders together 94%)
- Clearance_Hepatocyte_AZ: random_forest over catboost_tuned at chemspace_0.25, +0.054 (95% CI [+0.023, +0.090]), lead change held in 100% of resamples (both orders together 64%)
- Clearance_Microsome_AZ: random_forest over catboost_tuned at chemspace_0.6, +0.031 (95% CI [-0.001, +0.063]), lead change held in 97% of resamples (both orders together 91%)
- HIA_Hou: random_forest over catboost at cluster_0.8, +0.010 (95% CI [-0.005, +0.025]), lead change held in 88% of resamples (both orders together 88%)
- Half_Life_Obach: svm over random_forest at property_0.25, +0.029 (95% CI [-0.002, +0.064]), lead change held in 96% of resamples (both orders together 96%)
- Pgp_Broccatelli: catboost over random_forest at cluster_0.4, +0.008 (95% CI [-0.000, +0.016]), lead change held in 97% of resamples (both orders together 66%)
- VDss_Lombardo: catboost over random_forest at chemspace_0.25, +0.035 (95% CI [+0.013, +0.056]), lead change held in 100% of resamples (both orders together 86%)
- hERG: svm over random_forest at property_0.6, +0.005 (95% CI [-0.003, +0.013]), lead change held in 87% of resamples (both orders together 87%)

Split-to-split vs seed-to-seed rank correlation at the three hardest rungs (permutation p, floor 1/32 = 0.031):

- BBB_Martins / cluster_0.4: rho_within = 0.908, rho_cross = 0.890, delta = +0.018, p = 0.344
- BBB_Martins / property_0.25: rho_within = 0.908, rho_cross = 0.353, delta = +0.556, p = 0.031
- BBB_Martins / chemspace_0.25: rho_within = 0.908, rho_cross = 0.882, delta = +0.027, p = 0.312
- Clearance_Hepatocyte_AZ / cluster_0.4: rho_within = 0.767, rho_cross = 0.429, delta = +0.338, p = 0.062
- Clearance_Hepatocyte_AZ / property_0.25: rho_within = 0.767, rho_cross = 0.591, delta = +0.176, p = 0.094
- Clearance_Hepatocyte_AZ / chemspace_0.25: rho_within = 0.767, rho_cross = 0.719, delta = +0.047, p = 0.375
- Clearance_Microsome_AZ / cluster_0.4: rho_within = 0.720, rho_cross = 0.713, delta = +0.007, p = 0.531
- Clearance_Microsome_AZ / property_0.25: rho_within = 0.720, rho_cross = 0.842, delta = -0.122, p = 0.969
- Clearance_Microsome_AZ / chemspace_0.25: rho_within = 0.720, rho_cross = 0.785, delta = -0.065, p = 0.781
- HIA_Hou / cluster_0.4: rho_within = 0.807, rho_cross = 0.848, delta = -0.042, p = 0.656
- HIA_Hou / property_0.25: rho_within = 0.807, rho_cross = 0.728, delta = +0.078, p = 0.219
- HIA_Hou / chemspace_0.25: rho_within = 0.807, rho_cross = 0.832, delta = -0.025, p = 0.531
- Half_Life_Obach / cluster_0.4: rho_within = 0.617, rho_cross = 0.597, delta = +0.020, p = 0.500
- Half_Life_Obach / property_0.25: rho_within = 0.617, rho_cross = 0.528, delta = +0.089, p = 0.281
- Half_Life_Obach / chemspace_0.25: rho_within = 0.617, rho_cross = 0.812, delta = -0.196, p = 1.000
- Pgp_Broccatelli / cluster_0.4: rho_within = 0.793, rho_cross = 0.844, delta = -0.051, p = 0.688
- Pgp_Broccatelli / property_0.25: rho_within = 0.793, rho_cross = 0.690, delta = +0.103, p = 0.062
- Pgp_Broccatelli / chemspace_0.25: rho_within = 0.793, rho_cross = 0.811, delta = -0.017, p = 0.594
- VDss_Lombardo / cluster_0.4: rho_within = 0.873, rho_cross = 0.842, delta = +0.032, p = 0.281
- VDss_Lombardo / property_0.25: rho_within = 0.873, rho_cross = 0.759, delta = +0.114, p = 0.031
- VDss_Lombardo / chemspace_0.25: rho_within = 0.873, rho_cross = 0.855, delta = +0.018, p = 0.344
- hERG / cluster_0.4: rho_within = 0.703, rho_cross = 0.690, delta = +0.013, p = 0.500
- hERG / property_0.25: rho_within = 0.703, rho_cross = 0.826, delta = -0.122, p = 0.875
- hERG / chemspace_0.25: rho_within = 0.703, rho_cross = 0.758, delta = -0.054, p = 0.625
- mean delta at cluster_0.4: +0.042 (6/8 endpoints reshuffle more than seed noise)
- mean delta at property_0.25: +0.109 (6/8 endpoints reshuffle more than seed noise)
- mean delta at chemspace_0.25: -0.033 (3/8 endpoints reshuffle more than seed noise)


## BBB_Martins

Family-mean primary score by split (columns easy → hard):

```
method                      random  cluster_0.8  property_0.6  chemspace_0.6  scaffold  cluster_0.6  property_0.4  chemspace_0.4  cluster_0.4  property_0.25  chemspace_0.25
family                                                                                                                                                                      
ChemBERTa + MLP              0.913        0.916         0.903          0.900     0.891        0.900         0.903          0.884        0.810          0.890           0.881
kernel / instance / linear   0.887        0.869         0.875          0.889     0.858        0.853         0.874          0.874        0.764          0.849           0.846
tree ensembles               0.926        0.929         0.918          0.926     0.918        0.908         0.912          0.916        0.850          0.884           0.900
```


Best model per split — random: random_forest / cluster_0.8: random_forest / property_0.6: random_forest / chemspace_0.6: random_forest / scaffold: random_forest / cluster_0.6: random_forest / property_0.4: random_forest / chemspace_0.4: random_forest / cluster_0.4: random_forest / property_0.25: chemberta_mlp / chemspace_0.25: random_forest


Spearman rank correlation of each split's full model order vs scaffold (seed-bootstrap 95% CI):

- random: rho = +0.83 [+0.66, +0.92]
- cluster_0.8: rho = +0.83 [+0.80, +0.98]
- property_0.6: rho = +0.97 [+0.75, +0.96]
- chemspace_0.6: rho = +0.92 [+0.77, +0.97]
- cluster_0.6: rho = +0.87 [+0.53, +0.94]
- property_0.4: rho = +0.83 [+0.49, +0.95]
- chemspace_0.4: rho = +0.97 [+0.87, +1.00]
- cluster_0.4: rho = +0.95 [+0.80, +0.97]
- property_0.25: rho = +0.28 [+0.17, +0.60]
- chemspace_0.25: rho = +0.93 [+0.67, +0.92]

Decisive model-pair flips vs scaffold (27; showing 12):

- random: catboost vs catboost_tuned (P(catboost>catboost_tuned) = 0.00)
- chemspace_0.6: catboost vs catboost_tuned (P(catboost>catboost_tuned) = 0.20)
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

Robustness (slope of score vs difficulty, less negative = more robust):

- random_forest  slope = -0.266 [-0.329, -0.207]  (r = -0.72)
- lightgbm       slope = -0.278 [-0.359, -0.200]  (r = -0.73)
- catboost       slope = -0.288 [-0.377, -0.193]  (r = -0.71)
- xgboost        slope = -0.310 [-0.383, -0.220]  (r = -0.74)
- svm            slope = -0.315 [-0.399, -0.219]  (r = -0.70)
- catboost_tuned slope = -0.316 [-0.422, -0.210]  (r = -0.74)
- chemberta_mlp  slope = -0.317 [-0.391, -0.265]  (r = -0.68)
- linear         slope = -0.458 [-0.542, -0.379]  (r = -0.73)
- knn            slope = -0.570 [-0.673, -0.466]  (r = -0.76)

Cross-axis check: pairwise agreement on model order between the hardest split of each axis (1.0 would mean axis identity does not matter once matched for difficulty): cluster_0.4 vs property_0.25: rho = +0.37; cluster_0.4 vs chemspace_0.25: rho = +0.85; property_0.25 vs chemspace_0.25: rho = +0.23.

Axis comparison at matched difficulty (structural minus property, same rung): 12/27 (model, rung) cells differ significantly (95% CI excludes 0).
- knn @ hard: structural harder by 0.126 [-0.174, -0.079]
- chemberta_mlp @ hard: structural harder by 0.081 [-0.101, -0.056]
- linear @ hard: structural harder by 0.068 [-0.114, -0.022]
- svm @ hard: structural harder by 0.061 [-0.090, -0.033]
- xgboost @ hard: structural harder by 0.044 [-0.066, -0.018]
- catboost_tuned @ hard: structural harder by 0.039 [-0.066, -0.013]

Axis comparison at matched difficulty (structural minus chemspace, same rung): 16/27 (model, rung) cells differ significantly (95% CI excludes 0).
- knn @ hard: structural harder by 0.100 [-0.152, -0.052]
- svm @ hard: structural harder by 0.073 [-0.104, -0.037]
- linear @ hard: structural harder by 0.073 [-0.102, -0.047]
- chemberta_mlp @ hard: structural harder by 0.071 [-0.091, -0.041]
- catboost_tuned @ hard: structural harder by 0.056 [-0.087, -0.030]
- catboost @ hard: structural harder by 0.053 [-0.082, -0.020]

Axis comparison at matched difficulty (property minus chemspace, same rung): 8/27 (model, rung) cells differ significantly (95% CI excludes 0).
- random_forest @ hard: property harder by 0.025 [-0.033, -0.019]
- catboost @ hard: property harder by 0.020 [-0.028, -0.011]
- catboost_tuned @ hard: property harder by 0.017 [-0.022, -0.012]
- svm @ mild: property harder by 0.016 [-0.033, -0.000]
- svm @ hard: property harder by 0.012 [-0.016, -0.006]
- lightgbm @ hard: property harder by 0.010 [-0.016, -0.006]

Robustness slope by axis (structural / property / chemspace; large spread across columns = a model is much more sensitive to one axis than the others):

```
axis            chemspace  property  structural
model                                          
catboost           -0.164    -0.283      -0.367
catboost_tuned     -0.197    -0.303      -0.391
chemberta_mlp      -0.190    -0.149      -0.476
knn                -0.432    -0.216      -0.711
lightgbm           -0.192    -0.261      -0.366
linear             -0.331    -0.371      -0.551
random_forest      -0.164    -0.337      -0.305
svm                -0.143    -0.169      -0.401
xgboost            -0.240    -0.272      -0.412
```


## Clearance_Hepatocyte_AZ

Family-mean primary score by split (columns easy → hard):

```
method                      random  cluster_0.8  property_0.6  chemspace_0.6  scaffold  cluster_0.6  property_0.4  chemspace_0.4  cluster_0.4  property_0.25  chemspace_0.25
family                                                                                                                                                                      
ChemBERTa + MLP              0.455        0.420         0.441          0.428     0.421        0.436         0.359          0.357        0.401          0.356           0.239
kernel / instance / linear   0.363        0.336         0.356          0.343     0.348        0.294         0.271          0.242        0.242          0.231           0.195
tree ensembles               0.502        0.413         0.480          0.490     0.442        0.421         0.423          0.355        0.299          0.328           0.267
```


Best model per split — random: catboost / cluster_0.8: catboost_tuned / property_0.6: catboost_tuned / chemspace_0.6: catboost / scaffold: catboost_tuned / cluster_0.6: catboost_tuned / property_0.4: catboost_tuned / chemspace_0.4: catboost_tuned / cluster_0.4: chemberta_mlp / property_0.25: chemberta_mlp / chemspace_0.25: random_forest


Spearman rank correlation of each split's full model order vs scaffold (seed-bootstrap 95% CI):

- random: rho = +0.63 [+0.42, +0.90]
- cluster_0.8: rho = +0.82 [+0.42, +0.90]
- property_0.6: rho = +0.83 [+0.61, +0.90]
- chemspace_0.6: rho = +0.78 [+0.65, +0.90]
- cluster_0.6: rho = +0.87 [+0.51, +0.90]
- property_0.4: rho = +0.82 [+0.63, +0.89]
- chemspace_0.4: rho = +0.97 [+0.68, +0.98]
- cluster_0.4: rho = +0.58 [+0.06, +0.73]
- property_0.25: rho = +0.57 [+0.08, +0.83]
- chemspace_0.25: rho = +0.87 [+0.38, +0.94]

Decisive model-pair flips vs scaffold (38; showing 12):

- chemspace_0.6: catboost vs catboost_tuned (P(catboost>catboost_tuned) = 1.00)
- cluster_0.4: catboost vs chemberta_mlp (P(catboost>chemberta_mlp) = 0.20)
- random: catboost vs random_forest (P(catboost>random_forest) = 0.80)
- property_0.6: catboost vs random_forest (P(catboost>random_forest) = 0.80)
- cluster_0.4: catboost_tuned vs chemberta_mlp (P(catboost_tuned>chemberta_mlp) = 0.00)
- chemspace_0.6: catboost_tuned vs random_forest (P(catboost_tuned>random_forest) = 0.20)
- chemspace_0.25: catboost_tuned vs random_forest (P(catboost_tuned>random_forest) = 0.00)
- chemspace_0.25: catboost_tuned vs svm (P(catboost_tuned>svm) = 0.20)
- random: chemberta_mlp vs lightgbm (P(chemberta_mlp>lightgbm) = 0.20)
- property_0.6: chemberta_mlp vs lightgbm (P(chemberta_mlp>lightgbm) = 0.00)
- cluster_0.4: chemberta_mlp vs random_forest (P(chemberta_mlp>random_forest) = 0.80)
- random: chemberta_mlp vs svm (P(chemberta_mlp>svm) = 0.80)

Robustness (slope of score vs difficulty, less negative = more robust):

- linear         slope = -0.616 [-0.684, -0.544]  (r = -0.53)
- chemberta_mlp  slope = -0.630 [-0.787, -0.458]  (r = -0.54)
- random_forest  slope = -0.784 [-0.944, -0.571]  (r = -0.65)
- svm            slope = -0.809 [-0.893, -0.720]  (r = -0.60)
- knn            slope = -0.875 [-1.047, -0.624]  (r = -0.67)
- catboost_tuned slope = -1.000 [-1.125, -0.846]  (r = -0.75)
- catboost       slope = -1.050 [-1.180, -0.886]  (r = -0.76)
- lightgbm       slope = -1.126 [-1.346, -0.864]  (r = -0.73)
- xgboost        slope = -1.183 [-1.264, -1.068]  (r = -0.79)

Cross-axis check: pairwise agreement on model order between the hardest split of each axis (1.0 would mean axis identity does not matter once matched for difficulty): cluster_0.4 vs property_0.25: rho = +0.88; cluster_0.4 vs chemspace_0.25: rho = +0.28; property_0.25 vs chemspace_0.25: rho = +0.23.

Axis comparison at matched difficulty (structural minus property, same rung): 7/27 (model, rung) cells differ significantly (95% CI excludes 0).
- lightgbm @ mild: structural harder by 0.081 [-0.144, -0.026]
- random_forest @ mild: structural harder by 0.076 [-0.154, -0.032]
- catboost_tuned @ mild: structural harder by 0.070 [-0.112, -0.027]
- svm @ mild: structural harder by 0.070 [-0.125, -0.008]
- catboost @ mild: structural harder by 0.062 [-0.126, -0.001]
- knn @ medium: property harder by 0.067 [+0.002, +0.138]

Axis comparison at matched difficulty (structural minus chemspace, same rung): 12/27 (model, rung) cells differ significantly (95% CI excludes 0).
- random_forest @ mild: structural harder by 0.105 [-0.180, -0.040]
- svm @ mild: structural harder by 0.089 [-0.158, -0.020]
- xgboost @ mild: structural harder by 0.079 [-0.143, -0.011]
- catboost @ mild: structural harder by 0.078 [-0.134, -0.016]
- lightgbm @ mild: structural harder by 0.076 [-0.122, -0.015]
- svm @ hard: structural harder by 0.056 [-0.113, -0.017]

Axis comparison at matched difficulty (property minus chemspace, same rung): 11/27 (model, rung) cells differ significantly (95% CI excludes 0).
- svm @ hard: property harder by 0.106 [-0.127, -0.080]
- random_forest @ mild: property harder by 0.028 [-0.065, -0.001]
- catboost @ medium: chemspace harder by 0.057 [+0.019, +0.103]
- linear @ mild: chemspace harder by 0.058 [+0.024, +0.095]
- catboost_tuned @ hard: chemspace harder by 0.091 [+0.069, +0.112]
- knn @ hard: chemspace harder by 0.092 [+0.053, +0.126]

Robustness slope by axis (structural / property / chemspace; large spread across columns = a model is much more sensitive to one axis than the others):

```
axis            chemspace  property  structural
model                                          
catboost           -1.138    -1.077      -0.800
catboost_tuned     -1.132    -1.021      -0.647
chemberta_mlp      -0.975    -0.625      -0.230
knn                -0.819    -0.578      -0.736
lightgbm           -1.242    -1.043      -0.895
linear             -1.037    -0.603      -0.295
random_forest      -0.827    -0.788      -0.569
svm                -0.622    -1.265      -0.733
xgboost            -1.261    -1.107      -1.215
```


## Clearance_Microsome_AZ

Family-mean primary score by split (columns easy → hard):

```
method                      random  cluster_0.8  property_0.6  chemspace_0.6  scaffold  cluster_0.6  property_0.4  chemspace_0.4  cluster_0.4  property_0.25  chemspace_0.25
family                                                                                                                                                                      
ChemBERTa + MLP              0.600        0.524         0.492          0.437     0.529        0.451         0.398          0.382        0.354          0.339           0.301
kernel / instance / linear   0.445        0.429         0.383          0.321     0.343        0.315         0.284          0.263        0.240          0.188           0.191
tree ensembles               0.608        0.602         0.559          0.513     0.541        0.488         0.470          0.465        0.432          0.360           0.379
```


Best model per split — random: random_forest / cluster_0.8: catboost_tuned / property_0.6: lightgbm / chemspace_0.6: random_forest / scaffold: catboost_tuned / cluster_0.6: random_forest / property_0.4: lightgbm / chemspace_0.4: lightgbm / cluster_0.4: lightgbm / property_0.25: lightgbm / chemspace_0.25: catboost_tuned


Spearman rank correlation of each split's full model order vs scaffold (seed-bootstrap 95% CI):

- random: rho = +0.70 [+0.52, +0.95]
- cluster_0.8: rho = +0.82 [+0.50, +0.88]
- property_0.6: rho = +0.87 [+0.45, +0.98]
- chemspace_0.6: rho = +0.68 [+0.53, +0.95]
- cluster_0.6: rho = +0.57 [+0.59, +0.90]
- property_0.4: rho = +0.93 [+0.66, +0.98]
- chemspace_0.4: rho = +0.77 [+0.40, +0.98]
- cluster_0.4: rho = +0.85 [+0.35, +0.95]
- property_0.25: rho = +0.97 [+0.60, +0.97]
- chemspace_0.25: rho = +0.82 [+0.52, +0.90]

Decisive model-pair flips vs scaffold (19; showing 12):

- chemspace_0.6: catboost vs catboost_tuned (P(catboost>catboost_tuned) = 1.00)
- cluster_0.6: catboost vs catboost_tuned (P(catboost>catboost_tuned) = 0.80)
- property_0.6: catboost vs lightgbm (P(catboost>lightgbm) = 0.20)
- chemspace_0.25: catboost vs lightgbm (P(catboost>lightgbm) = 0.20)
- random: catboost vs random_forest (P(catboost>random_forest) = 0.20)
- cluster_0.8: catboost vs random_forest (P(catboost>random_forest) = 0.00)
- cluster_0.4: catboost vs xgboost (P(catboost>xgboost) = 0.20)
- random: catboost_tuned vs lightgbm (P(catboost_tuned>lightgbm) = 0.80)
- cluster_0.8: catboost_tuned vs lightgbm (P(catboost_tuned>lightgbm) = 0.80)
- cluster_0.6: catboost_tuned vs xgboost (P(catboost_tuned>xgboost) = 0.20)
- cluster_0.8: chemberta_mlp vs xgboost (P(chemberta_mlp>xgboost) = 0.20)
- property_0.6: chemberta_mlp vs xgboost (P(chemberta_mlp>xgboost) = 0.20)

Robustness (slope of score vs difficulty, less negative = more robust):

- linear         slope = -0.486 [-0.561, -0.406]  (r = -0.57)
- xgboost        slope = -0.493 [-0.671, -0.335]  (r = -0.56)
- lightgbm       slope = -0.538 [-0.638, -0.395]  (r = -0.65)
- random_forest  slope = -0.568 [-0.687, -0.457]  (r = -0.59)
- catboost       slope = -0.573 [-0.668, -0.447]  (r = -0.67)
- catboost_tuned slope = -0.580 [-0.636, -0.503]  (r = -0.71)
- svm            slope = -0.623 [-0.718, -0.529]  (r = -0.64)
- chemberta_mlp  slope = -0.626 [-0.701, -0.573]  (r = -0.68)
- knn            slope = -0.773 [-0.871, -0.694]  (r = -0.69)

Cross-axis check: pairwise agreement on model order between the hardest split of each axis (1.0 would mean axis identity does not matter once matched for difficulty): cluster_0.4 vs property_0.25: rho = +0.92; cluster_0.4 vs chemspace_0.25: rho = +0.88; property_0.25 vs chemspace_0.25: rho = +0.80.

Axis comparison at matched difficulty (structural minus property, same rung): 3/27 (model, rung) cells differ significantly (95% CI excludes 0).
- chemberta_mlp @ medium: property harder by 0.053 [+0.010, +0.102]
- xgboost @ mild: property harder by 0.059 [+0.031, +0.087]
- catboost_tuned @ hard: property harder by 0.061 [+0.008, +0.134]

Axis comparison at matched difficulty (structural minus chemspace, same rung): 12/27 (model, rung) cells differ significantly (95% CI excludes 0).
- chemberta_mlp @ hard: chemspace harder by 0.054 [+0.008, +0.101]
- random_forest @ mild: chemspace harder by 0.062 [+0.032, +0.101]
- catboost @ mild: chemspace harder by 0.063 [+0.013, +0.127]
- chemberta_mlp @ medium: chemspace harder by 0.069 [+0.016, +0.121]
- linear @ medium: chemspace harder by 0.083 [+0.029, +0.136]
- chemberta_mlp @ mild: chemspace harder by 0.087 [+0.021, +0.156]

Axis comparison at matched difficulty (property minus chemspace, same rung): 8/27 (model, rung) cells differ significantly (95% CI excludes 0).
- random_forest @ hard: property harder by 0.066 [-0.147, -0.006]
- chemberta_mlp @ hard: chemspace harder by 0.038 [+0.004, +0.079]
- knn @ medium: chemspace harder by 0.054 [+0.007, +0.102]
- catboost_tuned @ mild: chemspace harder by 0.054 [+0.027, +0.079]
- chemberta_mlp @ mild: chemspace harder by 0.055 [+0.017, +0.092]
- lightgbm @ mild: chemspace harder by 0.078 [+0.025, +0.129]

Robustness slope by axis (structural / property / chemspace; large spread across columns = a model is much more sensitive to one axis than the others):

```
axis            chemspace  property  structural
model                                          
catboost           -0.647    -1.202      -0.582
catboost_tuned     -0.644    -1.323      -0.613
chemberta_mlp      -0.852    -1.271      -0.641
knn                -0.812    -1.610      -0.806
lightgbm           -0.556    -1.095      -0.516
linear             -0.655    -1.168      -0.460
random_forest      -0.687    -1.577      -0.637
svm                -0.711    -1.420      -0.635
xgboost            -0.591    -1.105      -0.442
```


## HIA_Hou

Family-mean primary score by split (columns easy → hard):

```
method                      random  cluster_0.8  property_0.6  chemspace_0.6  scaffold  cluster_0.6  property_0.4  chemspace_0.4  cluster_0.4  property_0.25  chemspace_0.25
family                                                                                                                                                                      
ChemBERTa + MLP              0.954        0.858         0.931          0.940     0.934        0.941         0.922          0.912        0.897          0.901           0.903
kernel / instance / linear   0.927        0.885         0.904          0.923     0.880        0.904         0.900          0.889        0.895          0.876           0.882
tree ensembles               0.988        0.956         0.967          0.984     0.979        0.978         0.950          0.968        0.985          0.936           0.967
```


Best model per split — random: catboost / cluster_0.8: random_forest / property_0.6: xgboost / chemspace_0.6: lightgbm / scaffold: catboost / cluster_0.6: xgboost / property_0.4: catboost / chemspace_0.4: catboost / cluster_0.4: catboost / property_0.25: lightgbm / chemspace_0.25: catboost


Spearman rank correlation of each split's full model order vs scaffold (seed-bootstrap 95% CI):

- random: rho = +1.00 [+0.62, +1.00]
- cluster_0.8: rho = +0.71 [+0.39, +0.92]
- property_0.6: rho = +0.88 [+0.41, +0.92]
- chemspace_0.6: rho = +0.95 [+0.66, +0.95]
- cluster_0.6: rho = +0.88 [+0.12, +0.98]
- property_0.4: rho = +0.78 [+0.39, +0.85]
- chemspace_0.4: rho = +1.00 [+0.79, +1.00]
- cluster_0.4: rho = +0.93 [+0.68, +0.98]
- property_0.25: rho = +0.85 [+0.34, +0.95]
- chemspace_0.25: rho = +0.98 [+0.66, +0.99]

Decisive model-pair flips vs scaffold (27; showing 12):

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

- chemberta_mlp  slope = -0.164 [-0.290, -0.051]  (r = -0.12)
- lightgbm       slope = -0.182 [-0.263, -0.102]  (r = -0.32)
- catboost       slope = -0.192 [-0.293, -0.089]  (r = -0.33)
- catboost_tuned slope = -0.192 [-0.293, -0.089]  (r = -0.33)
- svm            slope = -0.233 [-0.366, -0.049]  (r = -0.25)
- linear         slope = -0.240 [-0.398, -0.096]  (r = -0.31)
- xgboost        slope = -0.283 [-0.354, -0.221]  (r = -0.44)
- random_forest  slope = -0.299 [-0.391, -0.176]  (r = -0.45)
- knn            slope = -0.367 [-0.657, -0.023]  (r = -0.26)

Cross-axis check: pairwise agreement on model order between the hardest split of each axis (1.0 would mean axis identity does not matter once matched for difficulty): cluster_0.4 vs property_0.25: rho = +0.75; cluster_0.4 vs chemspace_0.25: rho = +0.92; property_0.25 vs chemspace_0.25: rho = +0.83.

Axis comparison at matched difficulty (structural minus property, same rung): 10/27 (model, rung) cells differ significantly (95% CI excludes 0).
- chemberta_mlp @ mild: structural harder by 0.073 [-0.148, -0.004]
- chemberta_mlp @ medium: property harder by 0.019 [+0.000, +0.037]
- lightgbm @ medium: property harder by 0.027 [+0.006, +0.043]
- linear @ hard: property harder by 0.033 [+0.004, +0.061]
- xgboost @ medium: property harder by 0.034 [+0.003, +0.055]
- lightgbm @ hard: property harder by 0.036 [+0.017, +0.050]

Axis comparison at matched difficulty (structural minus chemspace, same rung): 15/27 (model, rung) cells differ significantly (95% CI excludes 0).
- chemberta_mlp @ mild: structural harder by 0.082 [-0.168, -0.013]
- knn @ mild: structural harder by 0.056 [-0.095, -0.003]
- svm @ mild: structural harder by 0.050 [-0.067, -0.036]
- lightgbm @ mild: structural harder by 0.036 [-0.063, -0.019]
- catboost @ mild: structural harder by 0.032 [-0.046, -0.014]
- catboost_tuned @ mild: structural harder by 0.032 [-0.046, -0.014]

Axis comparison at matched difficulty (property minus chemspace, same rung): 13/27 (model, rung) cells differ significantly (95% CI excludes 0).
- random_forest @ hard: property harder by 0.044 [-0.061, -0.027]
- xgboost @ hard: property harder by 0.036 [-0.062, -0.016]
- catboost @ hard: property harder by 0.027 [-0.055, -0.002]
- catboost_tuned @ hard: property harder by 0.027 [-0.055, -0.002]
- lightgbm @ hard: property harder by 0.024 [-0.035, -0.012]
- catboost @ medium: property harder by 0.023 [-0.035, -0.011]

Robustness slope by axis (structural / property / chemspace; large spread across columns = a model is much more sensitive to one axis than the others):

```
axis            chemspace  property  structural
model                                          
catboost           -0.260    -0.426       0.135
catboost_tuned     -0.260    -0.426       0.135
chemberta_mlp      -0.529    -0.412       0.029
knn                -0.578    -0.516      -0.474
lightgbm           -0.233    -0.391       0.088
linear             -0.393    -0.299       0.017
random_forest      -0.226    -0.522       0.085
svm                -0.376    -0.407       0.104
xgboost            -0.241    -0.498       0.053
```


## Half_Life_Obach

Family-mean primary score by split (columns easy → hard):

```
method                      random  cluster_0.8  property_0.6  chemspace_0.6  scaffold  cluster_0.6  property_0.4  chemspace_0.4  cluster_0.4  property_0.25  chemspace_0.25
family                                                                                                                                                                      
ChemBERTa + MLP              0.498        0.425         0.509          0.451     0.461        0.457         0.460          0.389        0.369          0.327           0.307
kernel / instance / linear   0.456        0.452         0.454          0.372     0.366        0.381         0.473          0.285        0.299          0.376           0.186
tree ensembles               0.505        0.509         0.592          0.512     0.483        0.499         0.578          0.481        0.392          0.439           0.396
```


Best model per split — random: random_forest / cluster_0.8: random_forest / property_0.6: random_forest / chemspace_0.6: random_forest / scaffold: random_forest / cluster_0.6: random_forest / property_0.4: random_forest / chemspace_0.4: random_forest / cluster_0.4: random_forest / property_0.25: svm / chemspace_0.25: random_forest


Spearman rank correlation of each split's full model order vs scaffold (seed-bootstrap 95% CI):

- random: rho = +0.60 [+0.22, +0.68]
- cluster_0.8: rho = +0.68 [+0.27, +0.92]
- property_0.6: rho = +0.73 [+0.31, +0.95]
- chemspace_0.6: rho = +0.88 [+0.43, +0.90]
- cluster_0.6: rho = +0.95 [+0.47, +0.95]
- property_0.4: rho = +0.83 [+0.24, +0.87]
- chemspace_0.4: rho = +0.72 [+0.39, +0.92]
- cluster_0.4: rho = +0.87 [-0.09, +0.90]
- property_0.25: rho = +0.48 [+0.04, +0.75]
- chemspace_0.25: rho = +0.87 [+0.47, +0.98]

Decisive model-pair flips vs scaffold (52; showing 12):

- property_0.6: catboost vs catboost_tuned (P(catboost>catboost_tuned) = 0.80)
- property_0.4: catboost vs catboost_tuned (P(catboost>catboost_tuned) = 0.80)
- chemspace_0.4: catboost vs catboost_tuned (P(catboost>catboost_tuned) = 0.80)
- cluster_0.8: catboost vs chemberta_mlp (P(catboost>chemberta_mlp) = 0.80)
- property_0.6: catboost vs chemberta_mlp (P(catboost>chemberta_mlp) = 0.80)
- chemspace_0.6: catboost vs chemberta_mlp (P(catboost>chemberta_mlp) = 0.80)
- cluster_0.6: catboost vs chemberta_mlp (P(catboost>chemberta_mlp) = 0.80)
- property_0.4: catboost vs chemberta_mlp (P(catboost>chemberta_mlp) = 1.00)
- chemspace_0.4: catboost vs chemberta_mlp (P(catboost>chemberta_mlp) = 1.00)
- cluster_0.4: catboost vs chemberta_mlp (P(catboost>chemberta_mlp) = 0.80)
- property_0.25: catboost vs chemberta_mlp (P(catboost>chemberta_mlp) = 1.00)
- chemspace_0.25: catboost vs chemberta_mlp (P(catboost>chemberta_mlp) = 0.80)

Robustness (slope of score vs difficulty, less negative = more robust):

- random_forest  slope = -0.514 [-0.742, -0.302]  (r = -0.44)
- catboost_tuned slope = -0.617 [-0.865, -0.366]  (r = -0.49)
- linear         slope = -0.619 [-0.756, -0.462]  (r = -0.35)
- catboost       slope = -0.636 [-0.844, -0.455]  (r = -0.50)
- xgboost        slope = -0.666 [-0.970, -0.354]  (r = -0.47)
- svm            slope = -0.688 [-0.918, -0.473]  (r = -0.48)
- lightgbm       slope = -0.726 [-0.918, -0.510]  (r = -0.53)
- chemberta_mlp  slope = -0.773 [-0.965, -0.583]  (r = -0.54)
- knn            slope = -1.116 [-1.192, -0.989]  (r = -0.61)

Cross-axis check: pairwise agreement on model order between the hardest split of each axis (1.0 would mean axis identity does not matter once matched for difficulty): cluster_0.4 vs property_0.25: rho = +0.68; cluster_0.4 vs chemspace_0.25: rho = +0.73; property_0.25 vs chemspace_0.25: rho = +0.52.

Axis comparison at matched difficulty (structural minus property, same rung): 16/27 (model, rung) cells differ significantly (95% CI excludes 0).
- linear @ hard: structural harder by 0.155 [-0.273, -0.045]
- linear @ medium: structural harder by 0.143 [-0.187, -0.101]
- svm @ hard: structural harder by 0.132 [-0.210, -0.059]
- svm @ medium: structural harder by 0.105 [-0.167, -0.047]
- xgboost @ mild: structural harder by 0.103 [-0.157, -0.046]
- xgboost @ medium: structural harder by 0.096 [-0.161, -0.030]

Axis comparison at matched difficulty (structural minus chemspace, same rung): 8/27 (model, rung) cells differ significantly (95% CI excludes 0).
- chemberta_mlp @ mild: structural harder by 0.026 [-0.038, -0.012]
- catboost @ mild: structural harder by 0.024 [-0.041, -0.006]
- random_forest @ medium: chemspace harder by 0.057 [+0.008, +0.106]
- svm @ hard: chemspace harder by 0.085 [+0.002, +0.155]
- linear @ mild: chemspace harder by 0.091 [+0.010, +0.177]
- knn @ mild: chemspace harder by 0.107 [+0.036, +0.169]

Axis comparison at matched difficulty (property minus chemspace, same rung): 23/27 (model, rung) cells differ significantly (95% CI excludes 0).
- random_forest @ hard: chemspace harder by 0.031 [+0.024, +0.039]
- xgboost @ hard: chemspace harder by 0.042 [+0.002, +0.085]
- catboost_tuned @ hard: chemspace harder by 0.047 [+0.033, +0.057]
- chemberta_mlp @ mild: chemspace harder by 0.057 [+0.001, +0.116]
- lightgbm @ medium: chemspace harder by 0.065 [+0.019, +0.111]
- catboost @ mild: chemspace harder by 0.065 [+0.016, +0.119]

Robustness slope by axis (structural / property / chemspace; large spread across columns = a model is much more sensitive to one axis than the others):

```
axis            chemspace  property  structural
model                                          
catboost           -0.739    -0.356      -0.656
catboost_tuned     -0.643    -0.437      -0.720
chemberta_mlp      -1.007    -0.923      -0.561
knn                -1.390    -1.070      -1.054
lightgbm           -0.573    -0.682      -0.955
linear             -1.223     0.002      -0.975
random_forest      -0.495    -0.439      -0.552
svm                -1.210    -0.180      -0.978
xgboost            -0.649    -0.611      -0.544
```


## Pgp_Broccatelli

Family-mean primary score by split (columns easy → hard):

```
method                      random  cluster_0.8  property_0.6  chemspace_0.6  scaffold  cluster_0.6  property_0.4  chemspace_0.4  cluster_0.4  property_0.25  chemspace_0.25
family                                                                                                                                                                      
ChemBERTa + MLP              0.928        0.931         0.936          0.890     0.904        0.904         0.919          0.849        0.870          0.924           0.845
kernel / instance / linear   0.934        0.926         0.919          0.886     0.898        0.889         0.916          0.830        0.853          0.897           0.776
tree ensembles               0.948        0.950         0.945          0.927     0.933        0.937         0.939          0.895        0.914          0.928           0.870
```


Best model per split — random: random_forest / cluster_0.8: xgboost / property_0.6: random_forest / chemspace_0.6: catboost / scaffold: random_forest / cluster_0.6: random_forest / property_0.4: xgboost / chemspace_0.4: catboost / cluster_0.4: catboost / property_0.25: lightgbm / chemspace_0.25: catboost_tuned


Spearman rank correlation of each split's full model order vs scaffold (seed-bootstrap 95% CI):

- random: rho = +0.87 [+0.60, +0.93]
- cluster_0.8: rho = +0.70 [+0.54, +0.93]
- property_0.6: rho = +1.00 [+0.59, +0.98]
- chemspace_0.6: rho = +0.82 [+0.62, +0.97]
- cluster_0.6: rho = +0.95 [+0.53, +0.97]
- property_0.4: rho = +0.67 [+0.50, +0.90]
- chemspace_0.4: rho = +0.95 [+0.68, +0.97]
- cluster_0.4: rho = +0.92 [+0.83, +0.98]
- property_0.25: rho = +0.82 [+0.55, +0.95]
- chemspace_0.25: rho = +0.92 [+0.67, +0.97]

Decisive model-pair flips vs scaffold (18; showing 12):

- chemspace_0.6: catboost vs catboost_tuned (P(catboost>catboost_tuned) = 0.80)
- chemspace_0.4: catboost vs catboost_tuned (P(catboost>catboost_tuned) = 0.80)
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

Robustness (slope of score vs difficulty, less negative = more robust):

- catboost       slope = -0.131 [-0.153, -0.102]  (r = -0.48)
- catboost_tuned slope = -0.134 [-0.166, -0.093]  (r = -0.48)
- random_forest  slope = -0.149 [-0.178, -0.119]  (r = -0.52)
- lightgbm       slope = -0.173 [-0.206, -0.142]  (r = -0.53)
- xgboost        slope = -0.179 [-0.204, -0.151]  (r = -0.58)
- chemberta_mlp  slope = -0.190 [-0.249, -0.108]  (r = -0.50)
- svm            slope = -0.260 [-0.278, -0.237]  (r = -0.56)
- linear         slope = -0.282 [-0.305, -0.259]  (r = -0.57)
- knn            slope = -0.408 [-0.468, -0.343]  (r = -0.74)

Cross-axis check: pairwise agreement on model order between the hardest split of each axis (1.0 would mean axis identity does not matter once matched for difficulty): cluster_0.4 vs property_0.25: rho = +0.85; cluster_0.4 vs chemspace_0.25: rho = +0.82; property_0.25 vs chemspace_0.25: rho = +0.73.

Axis comparison at matched difficulty (structural minus property, same rung): 6/27 (model, rung) cells differ significantly (95% CI excludes 0).
- knn @ hard: structural harder by 0.058 [-0.087, -0.028]
- chemberta_mlp @ hard: structural harder by 0.054 [-0.099, -0.005]
- linear @ hard: structural harder by 0.045 [-0.071, -0.012]
- knn @ medium: structural harder by 0.039 [-0.066, -0.007]
- linear @ medium: structural harder by 0.028 [-0.044, -0.012]
- chemberta_mlp @ medium: structural harder by 0.015 [-0.025, -0.005]

Axis comparison at matched difficulty (structural minus chemspace, same rung): 24/27 (model, rung) cells differ significantly (95% CI excludes 0).
- random_forest @ mild: chemspace harder by 0.022 [+0.002, +0.051]
- lightgbm @ mild: chemspace harder by 0.023 [+0.006, +0.051]
- xgboost @ mild: chemspace harder by 0.026 [+0.012, +0.049]
- catboost_tuned @ mild: chemspace harder by 0.027 [+0.010, +0.055]
- xgboost @ hard: chemspace harder by 0.029 [+0.003, +0.059]
- svm @ mild: chemspace harder by 0.029 [+0.009, +0.059]

Axis comparison at matched difficulty (property minus chemspace, same rung): 26/27 (model, rung) cells differ significantly (95% CI excludes 0).
- lightgbm @ mild: chemspace harder by 0.016 [+0.003, +0.029]
- xgboost @ mild: chemspace harder by 0.016 [+0.002, +0.031]
- random_forest @ mild: chemspace harder by 0.018 [+0.003, +0.038]
- catboost_tuned @ mild: chemspace harder by 0.022 [+0.006, +0.040]
- svm @ mild: chemspace harder by 0.022 [+0.003, +0.047]
- knn @ mild: chemspace harder by 0.035 [+0.008, +0.061]

Robustness slope by axis (structural / property / chemspace; large spread across columns = a model is much more sensitive to one axis than the others):

```
axis            chemspace  property  structural
model                                          
catboost           -0.272    -0.053      -0.077
catboost_tuned     -0.253    -0.066      -0.091
chemberta_mlp      -0.296    -0.021      -0.197
knn                -0.601    -0.222      -0.376
lightgbm           -0.312    -0.049      -0.133
linear             -0.553    -0.081      -0.221
random_forest      -0.263    -0.085      -0.105
svm                -0.507    -0.086      -0.175
xgboost            -0.280    -0.079      -0.151
```


## VDss_Lombardo

Family-mean primary score by split (columns easy → hard):

```
method                      random  cluster_0.8  property_0.6  chemspace_0.6  scaffold  cluster_0.6  property_0.4  chemspace_0.4  cluster_0.4  property_0.25  chemspace_0.25
family                                                                                                                                                                      
ChemBERTa + MLP              0.673        0.676         0.694          0.613     0.636        0.609         0.582          0.549        0.527          0.500           0.479
kernel / instance / linear   0.621        0.583         0.583          0.547     0.566        0.517         0.537          0.462        0.468          0.375           0.378
tree ensembles               0.725        0.726         0.746          0.690     0.714        0.687         0.678          0.630        0.634          0.548           0.538
```


Best model per split — random: catboost / cluster_0.8: catboost / property_0.6: catboost / chemspace_0.6: catboost / scaffold: random_forest / cluster_0.6: random_forest / property_0.4: random_forest / chemspace_0.4: catboost / cluster_0.4: catboost_tuned / property_0.25: catboost / chemspace_0.25: catboost


Spearman rank correlation of each split's full model order vs scaffold (seed-bootstrap 95% CI):

- random: rho = +0.77 [+0.49, +0.93]
- cluster_0.8: rho = +0.97 [+0.68, +0.98]
- property_0.6: rho = +0.95 [+0.53, +0.98]
- chemspace_0.6: rho = +0.92 [+0.52, +0.97]
- cluster_0.6: rho = +0.98 [+0.73, +1.00]
- property_0.4: rho = +0.98 [+0.64, +0.97]
- chemspace_0.4: rho = +0.92 [+0.59, +0.95]
- cluster_0.4: rho = +0.88 [+0.61, +0.92]
- property_0.25: rho = +0.80 [+0.42, +0.84]
- chemspace_0.25: rho = +0.88 [+0.62, +0.95]

Decisive model-pair flips vs scaffold (25; showing 12):

- cluster_0.4: catboost vs catboost_tuned (P(catboost>catboost_tuned) = 0.20)
- random: catboost vs random_forest (P(catboost>random_forest) = 1.00)
- property_0.6: catboost vs random_forest (P(catboost>random_forest) = 0.80)
- chemspace_0.6: catboost vs random_forest (P(catboost>random_forest) = 0.80)
- chemspace_0.4: catboost vs random_forest (P(catboost>random_forest) = 0.80)
- cluster_0.4: catboost vs random_forest (P(catboost>random_forest) = 0.80)
- property_0.25: catboost vs random_forest (P(catboost>random_forest) = 1.00)
- chemspace_0.25: catboost vs random_forest (P(catboost>random_forest) = 1.00)
- cluster_0.4: catboost_tuned vs lightgbm (P(catboost_tuned>lightgbm) = 1.00)
- cluster_0.4: catboost_tuned vs random_forest (P(catboost_tuned>random_forest) = 0.80)
- property_0.25: catboost_tuned vs random_forest (P(catboost_tuned>random_forest) = 0.80)
- random: catboost_tuned vs svm (P(catboost_tuned>svm) = 0.20)

Robustness (slope of score vs difficulty, less negative = more robust):

- catboost       slope = -0.991 [-1.162, -0.823]  (r = -0.74)
- lightgbm       slope = -1.001 [-1.184, -0.843]  (r = -0.73)
- catboost_tuned slope = -1.002 [-1.167, -0.871]  (r = -0.72)
- random_forest  slope = -1.041 [-1.209, -0.845]  (r = -0.70)
- xgboost        slope = -1.075 [-1.233, -0.909]  (r = -0.74)
- chemberta_mlp  slope = -1.208 [-1.474, -0.923]  (r = -0.76)
- svm            slope = -1.220 [-1.391, -1.024]  (r = -0.77)
- knn            slope = -1.325 [-1.616, -1.103]  (r = -0.74)
- linear         slope = -1.358 [-1.592, -1.075]  (r = -0.77)

Cross-axis check: pairwise agreement on model order between the hardest split of each axis (1.0 would mean axis identity does not matter once matched for difficulty): cluster_0.4 vs property_0.25: rho = +0.80; cluster_0.4 vs chemspace_0.25: rho = +0.90; property_0.25 vs chemspace_0.25: rho = +0.87.

Axis comparison at matched difficulty (structural minus property, same rung): 7/27 (model, rung) cells differ significantly (95% CI excludes 0).
- lightgbm @ hard: property harder by 0.058 [+0.010, +0.125]
- xgboost @ hard: property harder by 0.071 [+0.011, +0.145]
- catboost @ hard: property harder by 0.078 [+0.011, +0.172]
- random_forest @ hard: property harder by 0.107 [+0.050, +0.182]
- knn @ hard: property harder by 0.109 [+0.030, +0.190]
- catboost_tuned @ hard: property harder by 0.121 [+0.068, +0.181]

Axis comparison at matched difficulty (structural minus chemspace, same rung): 24/27 (model, rung) cells differ significantly (95% CI excludes 0).
- catboost_tuned @ mild: chemspace harder by 0.030 [+0.006, +0.055]
- svm @ mild: chemspace harder by 0.033 [+0.014, +0.053]
- catboost @ mild: chemspace harder by 0.033 [+0.006, +0.051]
- xgboost @ mild: chemspace harder by 0.035 [+0.007, +0.062]
- random_forest @ mild: chemspace harder by 0.041 [+0.022, +0.060]
- lightgbm @ mild: chemspace harder by 0.041 [+0.016, +0.067]

Axis comparison at matched difficulty (property minus chemspace, same rung): 15/27 (model, rung) cells differ significantly (95% CI excludes 0).
- knn @ hard: property harder by 0.044 [-0.066, -0.020]
- chemberta_mlp @ medium: chemspace harder by 0.032 [+0.001, +0.055]
- xgboost @ medium: chemspace harder by 0.043 [+0.004, +0.082]
- svm @ mild: chemspace harder by 0.045 [+0.013, +0.077]
- catboost_tuned @ mild: chemspace harder by 0.047 [+0.013, +0.081]
- random_forest @ mild: chemspace harder by 0.054 [+0.023, +0.086]

Robustness slope by axis (structural / property / chemspace; large spread across columns = a model is much more sensitive to one axis than the others):

```
axis            chemspace  property  structural
model                                          
catboost           -1.065    -1.247      -0.602
catboost_tuned     -1.152    -1.292      -0.430
chemberta_mlp      -1.156    -1.310      -1.026
knn                -1.421    -1.737      -1.041
lightgbm           -1.124    -1.151      -0.702
linear             -1.724    -1.466      -1.041
random_forest      -1.173    -1.267      -0.545
svm                -1.331    -1.582      -0.788
xgboost            -1.254    -1.204      -0.646
```


## hERG

Family-mean primary score by split (columns easy → hard):

```
method                      random  cluster_0.8  property_0.6  chemspace_0.6  scaffold  cluster_0.6  property_0.4  chemspace_0.4  cluster_0.4  property_0.25  chemspace_0.25
family                                                                                                                                                                      
ChemBERTa + MLP              0.791        0.764         0.834          0.747     0.772        0.785         0.814          0.769        0.790          0.776           0.733
kernel / instance / linear   0.804        0.794         0.856          0.718     0.816        0.798         0.847          0.730        0.736          0.846           0.693
tree ensembles               0.846        0.856         0.881          0.800     0.858        0.850         0.882          0.808        0.827          0.886           0.776
```


Best model per split — random: random_forest / cluster_0.8: random_forest / property_0.6: svm / chemspace_0.6: random_forest / scaffold: random_forest / cluster_0.6: random_forest / property_0.4: random_forest / chemspace_0.4: random_forest / cluster_0.4: random_forest / property_0.25: catboost / chemspace_0.25: random_forest


Spearman rank correlation of each split's full model order vs scaffold (seed-bootstrap 95% CI):

- random: rho = +0.88 [+0.37, +0.94]
- cluster_0.8: rho = +0.95 [+0.40, +0.98]
- property_0.6: rho = +0.70 [+0.40, +0.92]
- chemspace_0.6: rho = +0.97 [+0.20, +0.95]
- cluster_0.6: rho = +0.83 [+0.43, +0.93]
- property_0.4: rho = +0.87 [+0.49, +0.93]
- chemspace_0.4: rho = +0.83 [+0.44, +0.88]
- cluster_0.4: rho = +0.90 [+0.31, +0.89]
- property_0.25: rho = +0.83 [+0.43, +0.95]
- chemspace_0.25: rho = +0.87 [+0.48, +0.94]

Decisive model-pair flips vs scaffold (20; showing 12):

- random: catboost vs catboost_tuned (P(catboost>catboost_tuned) = 0.80)
- chemspace_0.6: catboost vs catboost_tuned (P(catboost>catboost_tuned) = 0.80)
- cluster_0.6: catboost vs catboost_tuned (P(catboost>catboost_tuned) = 0.80)
- property_0.6: catboost vs svm (P(catboost>svm) = 0.20)
- property_0.4: catboost vs svm (P(catboost>svm) = 0.20)
- property_0.6: catboost_tuned vs svm (P(catboost_tuned>svm) = 0.00)
- random: chemberta_mlp vs knn (P(chemberta_mlp>knn) = 0.80)
- chemspace_0.6: chemberta_mlp vs knn (P(chemberta_mlp>knn) = 1.00)
- cluster_0.6: chemberta_mlp vs knn (P(chemberta_mlp>knn) = 0.80)
- chemspace_0.4: chemberta_mlp vs knn (P(chemberta_mlp>knn) = 1.00)
- cluster_0.4: chemberta_mlp vs knn (P(chemberta_mlp>knn) = 1.00)
- chemspace_0.25: chemberta_mlp vs knn (P(chemberta_mlp>knn) = 1.00)

Robustness (slope of score vs difficulty, less negative = more robust):

- catboost_tuned slope = -0.026 [-0.176, +0.084]  (r = -0.05)
- svm            slope = -0.077 [-0.194, +0.024]  (r = -0.11)
- chemberta_mlp  slope = -0.086 [-0.250, +0.073]  (r = -0.15)
- catboost       slope = -0.092 [-0.183, -0.014]  (r = -0.17)
- random_forest  slope = -0.105 [-0.238, -0.014]  (r = -0.20)
- lightgbm       slope = -0.127 [-0.279, -0.020]  (r = -0.21)
- xgboost        slope = -0.137 [-0.254, -0.059]  (r = -0.23)
- linear         slope = -0.219 [-0.309, -0.160]  (r = -0.30)
- knn            slope = -0.266 [-0.583, -0.038]  (r = -0.24)

Cross-axis check: pairwise agreement on model order between the hardest split of each axis (1.0 would mean axis identity does not matter once matched for difficulty): cluster_0.4 vs property_0.25: rho = +0.68; cluster_0.4 vs chemspace_0.25: rho = +0.88; property_0.25 vs chemspace_0.25: rho = +0.90.

Axis comparison at matched difficulty (structural minus property, same rung): 19/27 (model, rung) cells differ significantly (95% CI excludes 0).
- knn @ hard: structural harder by 0.143 [-0.227, -0.078]
- linear @ hard: structural harder by 0.104 [-0.151, -0.062]
- svm @ hard: structural harder by 0.082 [-0.119, -0.052]
- catboost @ hard: structural harder by 0.081 [-0.113, -0.056]
- svm @ mild: structural harder by 0.072 [-0.098, -0.040]
- chemberta_mlp @ mild: structural harder by 0.071 [-0.118, -0.023]

Axis comparison at matched difficulty (structural minus chemspace, same rung): 16/27 (model, rung) cells differ significantly (95% CI excludes 0).
- chemberta_mlp @ medium: chemspace harder by 0.016 [+0.000, +0.038]
- random_forest @ medium: chemspace harder by 0.035 [+0.010, +0.060]
- catboost @ medium: chemspace harder by 0.048 [+0.019, +0.078]
- catboost_tuned @ hard: chemspace harder by 0.051 [+0.003, +0.102]
- linear @ medium: chemspace harder by 0.053 [+0.023, +0.080]
- catboost @ mild: chemspace harder by 0.055 [+0.012, +0.081]

Axis comparison at matched difficulty (property minus chemspace, same rung): 27/27 (model, rung) cells differ significantly (95% CI excludes 0).
- chemberta_mlp @ hard: chemspace harder by 0.043 [+0.004, +0.078]
- chemberta_mlp @ medium: chemspace harder by 0.045 [+0.003, +0.086]
- random_forest @ medium: chemspace harder by 0.059 [+0.045, +0.077]
- lightgbm @ medium: chemspace harder by 0.064 [+0.046, +0.085]
- catboost @ medium: chemspace harder by 0.073 [+0.054, +0.094]
- svm @ medium: chemspace harder by 0.075 [+0.071, +0.078]

Robustness slope by axis (structural / property / chemspace; large spread across columns = a model is much more sensitive to one axis than the others):

```
axis            chemspace  property  structural
model                                          
catboost           -0.214     0.190      -0.074
catboost_tuned     -0.151     0.223       0.056
chemberta_mlp      -0.190    -0.140       0.032
knn                -0.496     0.172      -0.282
lightgbm           -0.354     0.110      -0.030
linear             -0.424     0.041      -0.221
random_forest      -0.202     0.108      -0.087
svm                -0.222     0.187      -0.035
xgboost            -0.314     0.091      -0.029
```


## Does the split axis matter? (mixed-effects interaction test)

Model: `score ~ difficulty * axis` (axis: structural / property / chemspace) on the 9 parametrised splits (3 per axis), random per-model intercept + slope, per-seed variance component. The primary test is a joint likelihood-ratio test (ML fit, df = 2) of whether the score-vs-difficulty slope depends on axis identity at all; the individual `difficulty:axis[T.*]` coefficients (REML fit, relative to the `property` reference) are reported alongside as descriptive detail on which axis differs and in which direction.

- BBB_Martins: LRT chi2(2) = 51.93, p = 5.28e-12 — significant, FDR-adjusted p = 1.41e-11 (survives).
    - vs property, structural: coef = -0.233 (SE 0.045, p = 2.46e-07)
    - vs property, chemspace: coef = +0.040 (SE 0.050, p = 0.425)
- Clearance_Hepatocyte_AZ: LRT chi2(2) = 33.56, p = 5.16e-08 — significant [did not fully converge], FDR-adjusted p = 6.88e-08 (survives).
    - vs property, structural: coef = +0.340 (SE 0.134, p = 0.0109)
    - vs property, chemspace: coef = -0.463 (SE 0.148, p = 0.00177)
- Clearance_Microsome_AZ: LRT chi2(2) = 40.74, p = 1.43e-09 — significant, FDR-adjusted p = 2.85e-09 (survives).
    - vs property, structural: coef = +0.797 (SE 0.128, p = 5.03e-10)
    - vs property, chemspace: coef = +0.636 (SE 0.143, p = 8.98e-06)
- HIA_Hou: LRT chi2(2) = 34.00, p = 4.14e-08 — significant, FDR-adjusted p = 6.63e-08 (survives).
    - vs property, structural: coef = +0.576 (SE 0.110, p = 1.8e-07)
    - vs property, chemspace: coef = +0.013 (SE 0.109, p = 0.902)
- Half_Life_Obach: LRT chi2(2) = 0.29, p = 0.864 — not significant, FDR-adjusted p = 0.864 (does not survive).
    - vs property, structural: coef = +0.054 (SE 0.146, p = 0.711)
    - vs property, chemspace: coef = +0.070 (SE 0.134, p = 0.602)
- Pgp_Broccatelli: LRT chi2(2) = 63.85, p = 1.37e-14 — significant [did not fully converge], FDR-adjusted p = 1.09e-13 (survives).
    - vs property, structural: coef = -0.096 (SE 0.032, p = 0.00303)
    - vs property, chemspace: coef = -0.279 (SE 0.038, p = 2.6e-13)
- VDss_Lombardo: LRT chi2(2) = 52.38, p = 4.23e-12 — significant, FDR-adjusted p = 1.41e-11 (survives).
    - vs property, structural: coef = +0.831 (SE 0.112, p = 1.29e-13)
    - vs property, chemspace: coef = +0.439 (SE 0.111, p = 7.65e-05)
- hERG: LRT chi2(2) = 1.60, p = 0.45 — not significant, FDR-adjusted p = 0.515 (does not survive).
    - vs property, structural: coef = -0.010 (SE 0.065, p = 0.883)
    - vs property, chemspace: coef = -0.078 (SE 0.070, p = 0.264)

The axis significantly modifies the degradation slope for 6/8 endpoints (uncorrected p < 0.05); 6/8 survive a Benjamini-Hochberg FDR correction across the 8 tests.


## TabPFN variants (opt-in add-on; anchor endpoints only)


**BBB_Martins** (metric roc_auc; CatBoost scaffold mean 0.921) — TabPFN tops: no split
- tabpfn: slope -0.339 [-0.423, -0.248]; scaffold 0.913; cluster_0.4 0.836; property_0.25 0.867
- tabpfn_chemberta: slope -0.389 [-0.497, -0.278]; scaffold 0.892; cluster_0.4 0.820; property_0.25 0.867

**Clearance_Hepatocyte_AZ** (metric spearman; CatBoost scaffold mean 0.460) — TabPFN tops: no split
- tabpfn: slope -0.656 [-0.750, -0.505]; scaffold 0.433; cluster_0.4 0.293; property_0.25 0.264
- tabpfn_chemberta: slope -0.202 [-0.311, -0.049]; scaffold 0.426; cluster_0.4 0.394; property_0.25 0.348

## Metric-choice robustness

- Caution: RMSE (unlike Spearman rho) is not scale-free. The `linear` model on `VDss_Lombardo` / `property_0.25` (seed 2) has RMSE = 5.13e+16 (vs a median of 34.9), i.e. a small number of (model, split, seed) cells extrapolate to extreme raw values even though their rank-based score looks unremarkable -- a caution for reading the raw-scale metrics in `results/raw_metrics/all_metrics.csv`.
- Classification ranking is consistent across metrics: mean-over-splits model order by ROC-AUC vs by accuracy has Spearman rho = 0.92 (averaged over endpoints).
