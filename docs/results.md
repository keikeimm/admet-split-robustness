# Results

From the full grid: 9 models × 8 splits × 2 endpoints × 5 seeds (the 9th model,
TabPFN, was added via a separate ~3.7 h opt-in run — see below). Machine-generated
tables are in [`../results/analysis/`](../results/analysis/summary.md); figures in
[`../results/figures/`](../results/figures/). Numbers below are draft and should
be reconciled with the CSVs before write-up.

## Headline

**The leaderboard ranking is much less stable for the regression endpoint than
for the classification one. Whether the split's difficulty comes from
structural distance or from physicochemical extrapolation also matters — the
two axes are not interchangeable, and *how much* they differ depends on the
endpoint. Adding TabPFN, the modern tabular-foundation-model comparator that
the literature reports beating tree ensembles, does not change any of this: it
never tops a single split on either endpoint.**

## `BBB_Martins` — classification (ROC-AUC)

- **Random Forest is the best single model on 7 of 8 splits**; the four
  tree-ensemble models occupy ranks 1–4 on almost every split.
- Rank correlation of each split's full model order against the scaffold split
  stays high (ρ ≈ 0.78–0.98) across the structural axis and the milder property
  splits — **except the most extreme physicochemical-extrapolation split**,
  `property_0.25`, where **ρ drops to 0.43 [0.30, 0.58]** and ChemBERTa + MLP
  takes rank 1.
- Robustness (slope of AUROC vs difficulty, both axes pooled): Random Forest
  −0.29 (flattest), k-NN −0.59 (steepest), ChemBERTa + MLP −0.38; TabPFN −0.34,
  tied with the boosted trees.
- **Reading:** the tree-ensemble lead is stable along the structural axis, but a
  strong property-extrapolation split is enough to overturn it.

### Does the split axis itself change the outcome, for `BBB_Martins`? Yes.

- **Cross-axis agreement is low at matched extreme difficulty.** The two
  hardest splits of each axis, `cluster_0.4` and `property_0.25`, agree on model
  order with only **ρ = 0.47** — far from the 1.0 that "axis doesn't matter, only
  difficulty does" would predict.
- **Axis-specific slopes diverge sharply.** Isolating each axis's own sweep
  (`random` + its three thresholds), most models degrade far faster along the
  **structural** axis than the **property** axis: k-NN −0.71 (structural) vs
  −0.22 (property); ChemBERTa + MLP −0.48 vs −0.15; SVM −0.40 vs −0.17. Random
  Forest (−0.31 vs −0.34) and TabPFN (−0.38 vs −0.35) are the two near-symmetric
  models.
- **At matched difficulty, the structural split is harder for most models.** Of
  27 (model × rung) comparisons, 13 show a significant difference (95% CI
  excludes 0); at the hardest rung, k-NN, ChemBERTa + MLP, linear, SVM and
  XGBoost all score lower on `cluster_0.4` than on `property_0.25` (by
  0.04–0.13 AUROC).
- **Reading:** for this classification endpoint, structural (Butina-cluster)
  difficulty is a fundamentally harder challenge than physicochemical
  extrapolation at the same nearest-neighbour-Tanimoto difficulty level — the
  axis is not a free relabelling of the same difficulty.

## `Clearance_Hepatocyte_AZ` — regression (Spearman ρ)

- The best model **migrates with difficulty**: CatBoost on the easy / mid splits
  → Random Forest on `scaffold` and `cluster_0.6` → **ChemBERTa + MLP on the two
  hardest splits** (`cluster_0.4` and `property_0.25`), on both axes.
- Family means: tree ensembles fall from ρ ≈ 0.50 (`random`) to ρ ≈ 0.28
  (`cluster_0.4`); ChemBERTa + MLP falls only from 0.46 to 0.40. TabPFN falls
  from 0.41 to 0.29 — it tracks the tree ensembles, not ChemBERTa + MLP.
- Rank correlation vs scaffold drops to ρ ≈ 0.40–0.45 with 95% CIs reaching ~0 on
  the two hardest splits.
- Robustness (both axes pooled): ChemBERTa + MLP (−0.35 [−0.59, −0.10]) and the
  linear model (−0.33) are the flattest; the boosted trees are the steepest
  (CatBoost −0.94, LightGBM −0.98, XGBoost −1.17, the last falling to rank 8 on
  `cluster_0.4`); TabPFN sits mid-pack at −0.66.

### Does the split axis itself change the outcome, for `Clearance_Hepatocyte_AZ`? Much less.

- **Cross-axis agreement is high at matched extreme difficulty.** `cluster_0.4`
  and `property_0.25` agree on model order with **ρ = 0.77** — the "harder splits
  favour ChemBERTa + MLP" finding is largely robust to *which* axis produced the
  difficulty.
- **Axis-specific slopes still differ per model**, just less dramatically than
  for classification, and not always in the same direction: the linear model,
  ChemBERTa + MLP and TabPFN all degrade markedly *faster* on the property axis
  than the structural one (linear: −0.60 vs −0.30; ChemBERTa + MLP: −0.63 vs
  −0.23; TabPFN: −0.93 vs −0.41), while the boosted trees are closer to
  symmetric (e.g. XGBoost −1.11 vs −1.22). ChemBERTa + MLP's much-touted flatness
  is thus concentrated on the structural axis; it is comparatively more
  property-sensitive in isolation, and only ends up on top overall because the
  trees crash even harder on both axes.
- Only 6 of 27 matched-rung comparisons are significant, mostly at the mild
  rung, where the structural split is slightly harder than the property split
  for CatBoost, LightGBM, Random Forest, SVM and TabPFN (by 0.06–0.08 ρ);
  ChemBERTa + MLP is the one case where structural is *easier* than property
  (medium rung).
- **Reading:** for this regression endpoint, the headline ranking instability is
  robust to which axis produces the difficulty, but the per-model robustness
  numbers are not — reporting a single pooled slope per model (as the main
  robustness table does) hides an axis-dependent asymmetry that a reader
  comparing model "robustness" claims should know about.

## TabPFN — the modern comparator that does not win here

Refs [7]–[9] report TabPFN beating gradient-boosted trees on tabular / molecular
benchmarks. Across all 80 of its (split × endpoint × seed) cells here, **TabPFN
is never the best model on any single split** of either endpoint.

- On **`BBB_Martins`** it tracks the tree ensembles closely (family-mean AUROC
  within ~0.01 of them on most splits; pooled robustness slope −0.34, tied with
  the boosted trees) and is one of the two most axis-symmetric models. At the
  extreme `property_0.25` split it drops below even SVM (P(SVM > TabPFN) = 1.0)
  and well below ChemBERTa + MLP.
- On **`Clearance_Hepatocyte_AZ`** it sits below the tree ensembles on the easy
  splits, is mid-pack on robustness (slope −0.66, between Random Forest and the
  boosted trees), and **collapses on the hard splits just like the trees do**
  (family-mean ρ 0.29 at `cluster_0.4`); ChemBERTa + MLP beats it decisively on
  the two hardest splits of each axis (P = 1.0).

So the "TabPFN > trees" result from the tabular-ML literature does not translate
to a clear win on these two ADMET endpoints under this untuned CPU evaluation,
and — the point that matters for this paper — **including TabPFN changes none of
the conclusions about ranking instability or axis dependence.**

## Cross-cutting

- **The instability is not solely a Tanimoto-metric artefact.** The
  fingerprint-free property axis reproduces the qualitative ranking shifts seen
  on the structural axis (both endpoints), but the two axes are also
  *quantitatively distinguishable* — see above — so "harder" is not a single
  scalar that fully determines outcome; the *kind* of hardness matters, more so
  for classification than regression here.
- **Metric-choice caveat.** Spearman ρ (the primary regression metric) is
  rank-based and therefore blind to a failure mode that raw-scale metrics catch:
  the plain linear model, on `Clearance_Hepatocyte_AZ` / `property_0.25` / seed 4,
  produces an RMSE of 2.3×10⁷ (vs a median of ~47 elsewhere) — a catastrophic
  extrapolation blow-up that its Spearman score does not flag. This is itself
  mild evidence that linear models are uniquely fragile under extreme
  physicochemical extrapolation, and a reminder to report both rank- and
  scale-based metrics.
- **Metric-choice sanity check (positive).** For `BBB_Martins`, ranking models by
  ROC-AUC vs by accuracy agrees with mean Spearman ρ = 0.90 — the classification
  headline is not an artefact of the specific metric chosen.

## Implication

Which model tops the TDC ADMET leaderboard for `Clearance_Hepatocyte_AZ` is
contingent on where and how the single scaffold split draws the train/test
boundary, and that conclusion is fairly robust to which of the two difficulty
axes studied here is used. For `BBB_Martins`, the ranking is more robust overall,
but the specific *axis* used to create a hard split matters a great deal — a
structural (scaffold/cluster) split and a physicochemical-extrapolation split of
matched nominal difficulty are not equivalent tests, and a benchmark that only
sweeps one axis could over- or under-state a model's real-world robustness.

## Limitations

- Two endpoints, one classification and one regression — the strength and even
  the direction of the axis effect differ between them, so more endpoints are
  needed before generalising either the "axis matters" or "axis doesn't matter"
  claim.
- Light, untuned hyperparameters. A per-task-tuned tree baseline (as in the
  ADMETboost line of work) might be more robust — though that tuning is itself
  split-specific. TabPFN is used untuned and in a CPU-trimmed configuration
  (PCA to 100 features, training context capped at 1000 rows, a single
  estimator); a GPU / full-context TabPFN might do better.
- No graph neural network (CPU-cost limited — see
  [`related-work.md`](related-work.md)).
- k-NN and the linear model are included mainly as range anchors.
- The difficulty axis is a nearest-neighbour Tanimoto statistic even for the
  property-extrapolation splits; a fully axis-independent difficulty metric
  (e.g. a train-vs-test domain-classifier AUC) is future work, and would let the
  "matched rung" comparison be matched more precisely than by construction.
- The three "matched" rungs are matched by construction (the property `tail`
  values were chosen to land close to each cluster threshold's measured
  difficulty), not by an exact difficulty-equalisation procedure; the residual
  mismatch is a few hundredths of the difficulty scale (see
  `axis_matched_comparison.csv`) and is unlikely to explain effects of the size
  reported above, but is not zero.
