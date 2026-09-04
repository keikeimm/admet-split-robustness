# Results

From the full grid: 8 models × 8 splits × 2 endpoints × 5 seeds. Machine-generated
tables are in [`../results/analysis/summary.md`](../results/analysis/summary.md)
(and the `*.csv` beside it); figures in
[`../results/figures/`](../results/figures/). Numbers below are draft and should
be reconciled with the CSVs before write-up.

## Headline

**The leaderboard ranking is much less stable for the regression endpoint than
for the classification one, and the instability shows up on a non-Tanimoto split
axis too — so it is not an artefact of the difficulty metric.**

## `BBB_Martins` — classification (ROC-AUC)

- **Random Forest is the best single model on 7 of 8 splits**; the four
  tree-ensemble models occupy ranks 1–4 on almost every split.
- Rank correlation of each split's full model order against the scaffold split
  stays high (ρ ≈ 0.83–0.98) across the structural axis and the milder property
  splits — **except the most extreme physicochemical-extrapolation split**,
  `property_0.25`, where **ρ drops to 0.38 [0.25, 0.62]** and ChemBERTa + MLP
  takes rank 1.
- Robustness (slope of AUROC vs difficulty): Random Forest −0.29 (flattest),
  k-NN −0.59 (steepest), ChemBERTa + MLP −0.38.
- **Reading:** the tree-ensemble lead is stable along the structural axis, but a
  strong property-extrapolation split is enough to overturn it.

## `Clearance_Hepatocyte_AZ` — regression (Spearman ρ)

- The best model **migrates with difficulty**: CatBoost on the easy / mid splits
  → Random Forest on `scaffold` and `cluster_0.6` → **ChemBERTa + MLP on the two
  hardest splits** (`cluster_0.4` and `property_0.25`), on both axes.
- Family means: tree ensembles fall from ρ ≈ 0.50 (`random`) to ρ ≈ 0.28
  (`cluster_0.4`); ChemBERTa + MLP falls only from 0.46 to 0.40.
- Rank correlation vs scaffold drops to ρ ≈ 0.48–0.50 with 95% CIs reaching ~0 on
  the two hardest splits.
- Robustness: ChemBERTa + MLP (−0.35 [−0.59, −0.10]) and the linear model (−0.33)
  are the flattest; the boosted trees are the steepest (CatBoost −0.94,
  LightGBM −0.98, XGBoost −1.17, the last falling to rank 7 on `cluster_0.4`).
- **Reading:** the tree-ensemble advantage does not survive harder splits on
  either axis; a frozen chemical-language-model MLP degrades roughly three times
  less steeply and ends up best.

## Implication

Which model tops the TDC ADMET leaderboard for `Clearance_Hepatocyte_AZ` is
contingent on where and how the single scaffold split draws the train/test
boundary. A stricter boundary — or one drawn along physicochemical property
extremes rather than structural similarity — puts a different model on top. For
`BBB_Martins` the ranking is more robust, but still not immune: the extreme
property-extrapolation split reshuffles it.

## Limitations

- Two endpoints, one classification and one regression. The strong
  endpoint-dependence of the result means more endpoints are needed before
  generalising.
- Light, untuned hyperparameters. A per-task-tuned tree baseline (as in the
  ADMETboost line of work) might be more robust — though that tuning is itself
  split-specific.
- No graph neural network; TabPFN is registered but not yet run (both CPU-cost
  limited — see [`related-work.md`](related-work.md)).
- k-NN and the linear model are included mainly as range anchors.
- The difficulty axis is a nearest-neighbour Tanimoto statistic. The property
  split partially decouples from it, but a fully independent difficulty metric
  (e.g. a train-vs-test domain-classifier AUC) is future work.
