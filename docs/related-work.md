# Related work — what earlier benchmarks compared

This project's model and split choices follow the comparators that recur in
molecular-property benchmarking.

## Comparator models

| study | classical ML | learned representation |
| --- | --- | --- |
| MoleculeNet (Wu et al. 2018) | logistic regression, **SVM (RBF)**, random forest, XGBoost, single/multitask DNN | GraphConv, Weave, MPNN, DAG |
| Jiang et al. 2021, *J. Cheminform.* — "Could GNNs learn better molecular representation…" | **SVM, RF, XGBoost, DNN** on descriptors / fingerprints | GCN, GAT, MPNN, AttentiveFP — descriptor + XGBoost/RF/SVM matched or beat the GNNs on most ADMET tasks |
| Yang et al. 2019 (Chemprop / D-MPNN) | RF, FFN on RDKit features | D-MPNN, prior GNNs |
| van Tilborg et al. 2022, *JCIM* (activity cliffs) | MLP, RF, **SVM**, GBM, **k-NN** on ECFP | GNNs, transformers |
| TDC ADMET leaderboard | RDKit-descriptor + boosted trees (XGBoost / CatBoost / **LightGBM**); MapLight (feature engineering + LightGBM); BaseBoosting | Chemprop-RDKit (D-MPNN), AttentiveFP, pretrained GNNs (GIN, GROVER) |
| ADMET-AI (Swanson et al. 2024) | — | Chemprop-RDKit (D-MPNN + descriptors) |

The **recurring classical set** is random forest + SVM + a boosted-tree method +
k-NN + a linear model. The **recurring learned-representation set** is a message-
passing GNN (D-MPNN / AttentiveFP) plus a pretrained GNN or chemical language
model.

## What this study includes

- **Boosted trees**: CatBoost, XGBoost, LightGBM — the leaderboard front-runners.
- **Classic QSAR baselines**: Random Forest, SVM (RBF), k-NN, linear
  (logistic / ridge) — the recurring classical set, all CPU-cheap.
- **Chemical language model**: frozen `ChemBERTa-77M-MLM` embeddings + a small
  MLP head — the learned-representation entry.

## What this study omits, and why

- **A graph neural network** (D-MPNN / AttentiveFP). Every ADMET benchmark
  includes one; here it is left for a follow-up because CPU training is 1–5 min
  per fold, which is prohibitive across the full grid of splits × seeds ×
  endpoints on the target hardware.
- **TabPFN** (tabular foundation model). Planned, but CPU inference is minutes
  per fold — the same constraint.
- **Per-split hyperparameter tuning.** Deliberate: the study measures how
  rankings move with split difficulty, and tuning each split separately would
  confound that. All models use light fixed defaults.
