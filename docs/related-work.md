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

## What this study includes, and why

### Gradient-boosted trees (CatBoost, XGBoost, LightGBM)

The repeatedly validated front-runners on the TDC ADMET benchmark:

- **Tian, Ketkar & Tao (2022), ADMETboost** [5] — an XGBoost pipeline that placed
  first on 18 of 22 TDC ADMET tasks and in the top three on 21 of 22.
- **Notwell & Wood (2023)** [6] — random forest / SVM on ECFP consistently beat
  the deep-learning methods of the time; a CatBoost + multi-fingerprint
  combination reached the top three on 19 of 22 tasks.

Random Forest is grouped with these as a fourth tree-ensemble model.

### Classic QSAR baselines (SVM (RBF), k-NN, linear)

The recurring classical comparators from MoleculeNet, Jiang et al. 2021 and
van Tilborg et al. 2022 (table above); all CPU-cheap.

### TabPFN — tabular foundation model (included; run as a separate step)

A repeatedly benchmarked comparator against boosted trees in recent TDC ADMET
work:

- **Hollmann et al. (2025), *Nature*** [7] — TabPFN outperforms tuned
  gradient-boosted trees on tabular data with up to ~10k rows and ~500 features,
  with no tuning.
- **Pinto (2025)** [8] — on 16 of 22 TDC ADMET tasks, TabPFN was on par with
  CatBoost and ahead on 5.
- **Ben Hicham et al. (2026)** [9] — on Polaris and MoleculeACE (which include
  some TDC tasks), TabPFN with a good molecular representation beat
  CatBoost / XGBoost / RF with an 86.2% vs 19.0% win rate.

TabPFN **is in the results**, but as a **separate opt-in run**: even trimmed to
its cheapest sensible configuration (PCA to 100 features, training context
capped at 1000 rows, `n_estimators=1`), one fold measured at **≈ 136 s** on the
target 4-core CPU (`BBB_Martins` / scaffold / seed 0), and its 80-cell sub-grid
(8 splits × 2 endpoints × 5 seeds) took **≈ 3.7 h**.
`uv sync --extra tabpfn && make tabpfn` runs it (a background job) and
`src/analysis.py` then merges the cells (they have a reserved family and
colour); `make reproduce` on its own regenerates the 8-model grid.

**What TabPFN did:** it never tops a single split on either endpoint. On
`BBB_Martins` it tracks the tree ensembles (robustness slope −0.34, tied). On
`Clearance_Hepatocyte_AZ` it is mid-pack and collapses on the hard splits like
the trees. The "TabPFN > trees" result from the tabular-ML literature does not
reproduce under this untuned CPU-trimmed evaluation on these two ADMET
endpoints — and, importantly, adding it changes none of the paper's
conclusions.

### Chemical language model (frozen ChemBERTa embeddings + MLP)

The learned-representation entry, kept CPU-feasible by freezing the encoder.

## What this study omits, and why

- **A graph neural network** (D-MPNN / AttentiveFP). Every ADMET benchmark
  includes one; here it is left for a follow-up because CPU training is 1–5 min
  per fold, which is prohibitive across the full grid of splits × seeds ×
  endpoints on the target hardware.
- **Per-split hyperparameter tuning.** Deliberate: the study measures how
  rankings move with split difficulty, and tuning each split separately would
  confound that. All models use light fixed defaults.
