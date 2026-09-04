# Analysis summary


## BBB_Martins

Ranking by split (mean primary score, rank in brackets):

```
method         random  cluster_0.8  scaffold  cluster_0.6  cluster_0.4
model                                                                 
catboost        0.922        0.926     0.921        0.902        0.847
chemberta_mlp   0.913        0.916     0.891        0.900        0.810
xgboost         0.928        0.930     0.914        0.906        0.843
```


Rank correlation of each split's model order vs scaffold (seed-bootstrap 95% CI):

- random: rho = +0.50 [-0.50, +1.00]
- cluster_0.8: rho = +0.50 [+0.50, +1.00]
- cluster_0.6: rho = +0.50 [-0.87, +1.00]
- cluster_0.4: rho = +1.00 [+0.50, +1.00]

Model-pair orderings that flip vs scaffold:

- random: catboost vs xgboost (P(catboost>xgboost) = 0.20)
- cluster_0.8: catboost vs xgboost (P(catboost>xgboost) = 0.20)
- cluster_0.6: catboost vs xgboost (P(catboost>xgboost) = 0.40)

Robustness (slope of score vs difficulty, less negative = more robust):

- catboost: slope = -0.325 [-0.458, -0.187]  (r = -0.73)
- xgboost: slope = -0.372 [-0.489, -0.249]  (r = -0.78)
- chemberta_mlp: slope = -0.434 [-0.562, -0.340]  (r = -0.79)


## Clearance_Hepatocyte_AZ

Ranking by split (mean primary score, rank in brackets):

```
method         random  cluster_0.8  scaffold  cluster_0.6  cluster_0.4
model                                                                 
catboost        0.521        0.437     0.460        0.428        0.325
chemberta_mlp   0.455        0.420     0.421        0.436        0.401
xgboost         0.513        0.380     0.416        0.399        0.206
```


Rank correlation of each split's model order vs scaffold (seed-bootstrap 95% CI):

- random: rho = +0.50 [-1.00, +1.00]
- cluster_0.8: rho = +1.00 [-0.50, +1.00]
- cluster_0.6: rho = +0.50 [-0.50, +1.00]
- cluster_0.4: rho = +0.50 [-0.50, +1.00]

Model-pair orderings that flip vs scaffold:

- cluster_0.4: catboost vs chemberta_mlp (P(catboost>chemberta_mlp) = 0.20)
- cluster_0.8: chemberta_mlp vs xgboost (P(chemberta_mlp>xgboost) = 0.60)
- cluster_0.6: chemberta_mlp vs xgboost (P(chemberta_mlp>xgboost) = 0.80)
- cluster_0.4: chemberta_mlp vs xgboost (P(chemberta_mlp>xgboost) = 1.00)

Robustness (slope of score vs difficulty, less negative = more robust):

- chemberta_mlp: slope = -0.259 [-0.530, +0.051]  (r = -0.27)
- catboost: slope = -0.846 [-1.096, -0.606]  (r = -0.70)
- xgboost: slope = -1.239 [-1.530, -0.931]  (r = -0.81)
