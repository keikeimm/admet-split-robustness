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

## TabPFN — reconciling with the prior claims

Three recent papers report the tabular foundation model **TabPFN** beating
gradient-boosted trees, each under different conditions:

| claim | condition |
| --- | --- |
| **Hollmann et al. 2025, *Nature*** [7]: TabPFN outperforms tuned GBDTs | *general* tabular data, ≤ 10k rows / ≤ 500 features, no tuning |
| **Pinto 2025** [8]: TabPFN on par with CatBoost, ahead on 5 of 16 TDC ADMET tasks | the **standard TDC scaffold split** |
| **Ben Hicham et al. 2026** [9]: TabPFN beats CatBoost/XGBoost/RF, 86.2% vs 19.0% | Polaris / MoleculeACE, **TabPFN paired with a good molecular representation** |

Our TabPFN (`tabpfn`) runs untuned, CPU-trimmed (PCA to 100 features, 1000-row
training context, one estimator), on ECFP4 + descriptors.

**1. On the scaffold split, we reproduce Pinto's picture.** Mean primary score
on `scaffold`: `BBB_Martins` — TabPFN 0.913 vs CatBoost 0.921 (within one seed
SD); `Clearance_Hepatocyte_AZ` — TabPFN 0.433 vs CatBoost 0.460 (within one seed
SD). TabPFN is not the single best in our two-endpoint sample, but Pinto's own
result is "ahead on 5 of 16" — a minority — so "roughly on par with CatBoost" is
consistent.

**2. Extending past the scaffold split (this study's contribution), TabPFN's
robustness profile is tree-like, not language-model-like.** Its pooled
degradation slope sits with the boosted trees on both endpoints (`BBB_Martins`
−0.34, tied; `Clearance_Hepatocyte_AZ` −0.66, mid-pack), and on the regression
endpoint it **collapses on the two hardest splits of each axis just as the trees
do** (family-mean ρ 0.29 at `cluster_0.4`; ChemBERTa + MLP beats it P = 1). Its
axis-specific slopes mirror ChemBERTa + MLP's asymmetry (structural −0.41 vs
property −0.93 on `Clearance_Hepatocyte_AZ`). So the "drop-in upgrade over GBDTs"
reading of [7]–[8] does **not** carry over to robustness under train/test
distribution shift: TabPFN inherits the trees' fragility here.

**3. The Ben Hicham [9] condition — "a good molecular representation" — is not
what `tabpfn` tests.** `tabpfn` runs on fingerprints compressed by PCA, a plain
representation degraded further by the compression. To test [9] directly we add
`tabpfn_chemberta`: TabPFN on the same frozen ChemBERTa embeddings the CLM MLP
uses (384-dim, no PCA). *(Run in progress — see below once complete.)* If it also
fails to top a hard split, the "good representation rescues TabPFN" claim does
not extend to hard ADMET splits; if it does markedly better, the gap is in the
representation, not TabPFN.

**Bottom line.** We reproduce Pinto's "TabPFN ≈ CatBoost on the leaderboard
split"; we add that this parity is *tree-like* — TabPFN lacks the CLM MLP's
flatter degradation and does not rescue the ranking on hard splits. And, the
point that matters for this paper: **none of [7]–[9], whether or not they hold
here, changes the conclusions about ranking instability or axis dependence.**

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
