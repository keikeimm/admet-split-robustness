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

- **Tian, Ketkar & Tao (2022), ADMETboost** [8] — an XGBoost pipeline that placed
  first on 18 of 22 TDC ADMET tasks and in the top three on 21 of 22.
- **Notwell & Wood (2023)** [9] — random forest / SVM on ECFP consistently beat
  the deep-learning methods of the time; a CatBoost + multi-fingerprint
  combination reached the top three on 19 of 22 tasks.

Random Forest is grouped with these as a fourth tree-ensemble model.

### Tuned CatBoost baseline (`catboost_tuned`)

The default trees run at fixed light hyperparameters, which invites the
objection that they degrade fastest on the hard splits only because they were
not tuned. `catboost_tuned` closes that: a 24-config random search over
CatBoost's depth / learning rate / L2 / bagging parameters, run **once per
endpoint on the scaffold split** (seed 0, train → valid) and then frozen for the
entire difficulty sweep — i.e. tuned exactly the way a leaderboard submission is,
with no access to the harder splits. If it still collapses on hard splits like
the untuned trees, the fragility is not a tuning artefact.

### Classic QSAR baselines (SVM (RBF), k-NN, linear)

The recurring classical comparators from MoleculeNet, Jiang et al. 2021 and
van Tilborg et al. 2022 (table above); all CPU-cheap.

### TabPFN — tabular foundation model (anchor endpoints only, separate step)

Three recent papers report TabPFN beating boosted trees, each under different
conditions:

- **Hollmann et al. (2025), *Nature*** [10] — TabPFN outperforms tuned
  gradient-boosted trees on *general* tabular data (≤ ~10k rows, ≤ ~500
  features), untuned.
- **Pinto (2025)** [11] — on 16 of 22 TDC ADMET tasks, TabPFN was on par with
  CatBoost and ahead on 5, **on the standard scaffold split**.
- **Ben Hicham et al. (2026)** [12] — on Polaris and MoleculeACE (some TDC tasks),
  TabPFN **paired with a good molecular representation** beat CatBoost / XGBoost /
  RF, 86.2% vs 19.0%.

Two registry entries test these: `tabpfn` (on the fingerprint + descriptor
matrix, PCA to 100 features) and `tabpfn_chemberta` (on the frozen ChemBERTa
embeddings, no PCA — the [12] "good representation" condition). Both run untuned,
CPU-trimmed (1000-row training context, `n_estimators=1`); one fold is
≈ 136–200 s on the 4-core CPU here, so they run on the **two anchor endpoints
only** (`BBB_Martins`, `Clearance_Hepatocyte_AZ`). `uv sync --extra tabpfn &&
make tabpfn` runs them; `make reproduce` on its own regenerates the 9-model
8-endpoint grid. `src/analysis.py` keeps the two variants out of the
cross-endpoint tables and reports them via `tabpfn_addendum`.

**What TabPFN did** (`tabpfn`, on fingerprints): on the scaffold split it lands
on CatBoost (`BBB_Martins` 0.913 vs 0.921; `Clearance_Hepatocyte_AZ` 0.433 vs
0.460 — both within one seed SD), reproducing [11]. Past the scaffold split its
robustness is *tree-like*: pooled slope with the boosted trees on both
endpoints, and on the regression endpoint it collapses on the hard splits like
the trees (ChemBERTa + MLP beats it P = 1 on the two hardest of each axis).

**What the representation swap did** (`tabpfn_chemberta`, the [12] condition):
sharply endpoint-dependent. On `Clearance_Hepatocyte_AZ` it turns the tree-like
collapse into the *flattest degradation slope of any model* (pooled slope −0.20
vs −0.66 for fingerprint-`tabpfn`), matching ChemBERTa + MLP on the hardest
splits — the direction [12] predicts. On `BBB_Martins` it does nothing (slightly
worse than fingerprint-`tabpfn` on almost every split). Neither variant tops a
single split on either anchor endpoint. See [`results.md`](results.md) for the
full reconciliation.

The point for this paper: none of [10]–[12], whether they hold here or not,
changes the conclusions about ranking instability or axis dependence.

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
