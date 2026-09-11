# Results

From the full grid: **9 models × 11 splits × 8 endpoints × 5 seeds = 3960 cells**,
plus 160 cells for the two TabPFN variants on the two anchor endpoints (opt-in,
scoped to the original structural and property axes only — see Limitations).
Machine-generated tables are in
[`../results/analysis/`](../results/analysis/summary.md); figures in
[`../results/figures/`](../results/figures/). Numbers below should be reconciled
with the CSVs before write-up.

The nine models are the four tree ensembles (CatBoost, XGBoost, LightGBM, Random
Forest), the `catboost_tuned` baseline (CatBoost tuned once per endpoint on the
scaffold split, then frozen), the three classical baselines (SVM, k-NN, linear),
and ChemBERTa + MLP. Two endpoints — `BBB_Martins` (classification) and
`Clearance_Hepatocyte_AZ` (regression) — are the **anchors** used as worked
examples; the other six are the **panel** that tests whether the anchor findings
generalise.

## Headline

**Across all eight endpoints, the model that tops the standard scaffold split is
never the top model across the whole difficulty sweep — some harder split unseats
it every time, on at least one of the three axes.** For five of the eight the
churn stays *inside* the tree-ensemble family (a different boosted tree or
Random Forest wins the hard split, so the family lead survives). For three —
`BBB_Martins`, `Clearance_Hepatocyte_AZ`, `Half_Life_Obach` — the tree lead
itself is overturned (by ChemBERTa + MLP or SVM), and the full-ranking Spearman
correlation with the scaffold order drops to **0.28–0.57**. Task type
(classification vs regression) does **not** predict which happens.

**In every one of these three overturn cases, the overturn happens on the
physicochemical-extrapolation axis specifically (`property_0.25`).** Across all
eight endpoints, `chemspace_0.25` (the chemical-space-extrapolation axis's
hardest rung) never displaces the tree/ensemble lead — on
`Clearance_Hepatocyte_AZ` it even reverts to a tree (Random Forest) after
ChemBERTa + MLP had briefly led at the less extreme `cluster_0.4` /
`property_0.25`. Extrapolating in fingerprint-PCA space appears to be roughly as
hard for every model family, rather than differentially punishing trees the way
physicochemical extrapolation does.

A mixed-effects test (a joint likelihood-ratio test across all three axes,
df = 2) confirms that the split **axis** significantly changes the
score-vs-difficulty slope for **six of the eight** endpoints. With only two
axes, an earlier pass at this analysis found a clean split by task type
(structural harder for classification, property harder for regression) — **that
pattern does not survive adding the third axis**: among the three
classification endpoints with a significant effect, the hardest axis is
different in every case (structural / property / chemical-space, one each), and
among the three regression endpoints it is chemical-space once and property
twice. There is no axis that is consistently hardest, even within one task type.

A CatBoost **tuned** once on the scaffold split — which becomes the single best
model on that split for two endpoints — degrades just as steeply as the untuned
trees on every endpoint: the "trees crash on hard splits" finding is not a tuning
artefact.

Adding TabPFN (the modern tabular-foundation-model comparator) on the two anchor
endpoints, on its original two axes, changes none of this: neither the
fingerprint variant nor the ChemBERTa-embedding variant tops a single split,
though `tabpfn_chemberta` does have the flattest regression degradation slope of
any model.

## The pattern across eight endpoints

`endpoint_pattern.csv`, one row per endpoint. "Instability" below = Spearman
rank-correlation of the model order against the scaffold order, at whichever of
the three axes' hardest splits (`cluster_0.4`, `property_0.25`,
`chemspace_0.25`) reshuffles the ranking most.

| endpoint | task | n | rank-corr vs scaffold, hardest split | distinct rank-1 models over the sweep | scaffold #1 → hardest-split #1 |
| --- | --- | --- | --- | --- | --- |
| `BBB_Martins` | clf | 1965 | **0.28** | 2 | Random Forest → ChemBERTa + MLP |
| `Clearance_Hepatocyte_AZ` | reg | 1020 | **0.57** | 4 | `catboost_tuned` → ChemBERTa + MLP → Random Forest |
| `Half_Life_Obach` | reg | 665 | **0.48** | 2 | Random Forest → SVM |
| `hERG` | clf | 645 | 0.83 | 3 | Random Forest → CatBoost |
| `Pgp_Broccatelli` | clf | 1212 | 0.82 | 5 | Random Forest → several trees |
| `VDss_Lombardo` | reg | 1111 | 0.80 | 3 | Random Forest → CatBoost |
| `Clearance_Microsome_AZ` | reg | 1102 | 0.82 | 3 | `catboost_tuned` → LightGBM |
| `HIA_Hou` | clf | 578 | 0.85 | 5 | `catboost_tuned` → several trees |

- **Rank-1 changes across the sweep for 8/8 endpoints.** The number of distinct
  models that hold rank 1 on at least one split ranges from 2 to 5.
- **The full ranking reshuffles substantially (rank-corr < 0.7) for 3/8**:
  `BBB_Martins`, `Clearance_Hepatocyte_AZ`, `Half_Life_Obach`. For the other
  five, the trees stay in the top ranks and only the order *within* the tree
  block changes.
- **Task type does not predict instability.** Mean hardest-split rank-corr:
  classification +0.70 (n = 4) vs regression +0.67 (n = 4) — indistinguishable.
  The most unstable endpoint (`BBB_Martins`, 0.28) and two of the three most
  stable (`HIA_Hou`, `hERG`) are *all* classification tasks — task type spans
  both extremes, so it separates neither direction.
- Indicative (n = 8) correlations of instability with endpoint descriptors:
  vs dataset size ρ = +0.57, vs the steepest per-model slope ρ = −0.62 (both
  moderate), vs difficulty span ρ = −0.11 (weak). Suggestive, not conclusive
  at n = 8.

**Reading.** The universal finding is the weaker but cleaner one: *the scaffold
split's winner is not a safe bet once the train/test boundary moves, on any of
the three axes tested*. The stronger claim from the two-endpoint pilot — that
regression rankings are categorically less stable — does not survive the wider
panel.

## `BBB_Martins` — classification (ROC-AUC), anchor

- **Random Forest is the best single model on 10 of 11 splits.** ChemBERTa + MLP
  takes rank 1 only on `property_0.25`.
- Rank correlation of the full model order vs scaffold stays high
  (ρ ≈ 0.83–0.97) across the structural axis, the chemical-space axis, and the
  milder property splits, then **drops to ρ = 0.28 [0.17, 0.60] on
  `property_0.25`** — the single biggest reshuffle of any endpoint × split in
  the study. `chemspace_0.25` does **not** reproduce this (ρ = 0.93): the
  reshuffle is specific to the physicochemical-extrapolation axis, not a
  generic property of "the hardest split of any kind."
- Robustness (slope of AUROC vs difficulty, all three axes pooled): Random
  Forest −0.27 (flattest), k-NN −0.57 (steepest), ChemBERTa + MLP −0.32.
  `catboost_tuned` −0.32 is essentially the same as untuned CatBoost (−0.29).
- **Reading:** the tree lead is stable along the structural axis, the
  chemical-space axis, and the mild property splits, but a strong
  property-extrapolation split overturns it.

### Does the axis matter for `BBB_Martins`? Yes — structural is hardest.

- Cross-axis agreement at matched extreme difficulty: structural and
  chemical-space agree closely (`cluster_0.4` vs `chemspace_0.25`
  ρ = 0.85), but each disagrees sharply with property (`cluster_0.4` vs
  `property_0.25` ρ = 0.37; `property_0.25` vs `chemspace_0.25` ρ = 0.23) —
  property is the odd one out here.
- Axis-specific slopes diverge sharply: most models degrade far faster along
  the **structural** axis than property (k-NN −0.71 vs −0.22; ChemBERTa + MLP
  −0.48 vs −0.15); chemical-space sits in between (−0.43 / −0.19
  respectively).
- Matched-difficulty comparison (structural vs property): 12 of 27
  (model × rung) cells differ significantly; at the hardest rung, several
  models score lower on `cluster_0.4` than on `property_0.25`.
- **Mixed-effects interaction test:** joint LRT χ²(2) = 51.9, p = 5×10⁻¹²
  (significant); relative to the `property` reference, structural coef = −0.23
  (p = 2×10⁻⁷, significant — steeper), chemspace coef = +0.04 (n.s.).

## `Clearance_Hepatocyte_AZ` — regression (Spearman ρ), anchor

- The best model **migrates with difficulty, differently on each axis**:
  CatBoost (`random`) → **`catboost_tuned`** (most of the structural and
  property sweep) → **ChemBERTa + MLP** (`cluster_0.4`, `property_0.25`) — but
  at `chemspace_0.25`, the single hardest split in the study, ChemBERTa + MLP
  itself collapses (family mean 0.356 → 0.239) and **Random Forest** takes
  over.
- Family means: the tree ensembles fall from ρ ≈ 0.50 (`random`) to ρ ≈ 0.27
  (`chemspace_0.25`); ChemBERTa + MLP falls from 0.46 to **0.24** — more
  steeply than the trees over the full sweep, reversing the impression from
  the structural/property axes alone that it is the most robust model here.
- Rank correlation vs scaffold: drops to **ρ = 0.58** (`cluster_0.4`) and
  **0.57** (`property_0.25`, CI lower bound near 0), but stays comparatively
  high at **ρ = 0.87** on `chemspace_0.25` — the identity of the best model
  changes there, but the rest of the ranking does not reshuffle as much.
- Robustness (all three axes pooled): the linear model (−0.62) and
  ChemBERTa + MLP (−0.63) are the flattest; the boosted trees are the
  steepest (`catboost_tuned` −1.00, CatBoost −1.05, LightGBM −1.13, XGBoost
  −1.18); Random Forest sits in between (−0.78).

### Does the axis matter for `Clearance_Hepatocyte_AZ`? Yes — chemical-space is hardest.

- Cross-axis agreement: structural and property agree closely
  (`cluster_0.4` vs `property_0.25` ρ = 0.88), but chemical-space is the odd
  one out (`cluster_0.4` vs `chemspace_0.25` ρ = 0.28; `property_0.25` vs
  `chemspace_0.25` ρ = 0.23) — consistent with Random Forest, not
  ChemBERTa + MLP, ending up on top at `chemspace_0.25`.
- ChemBERTa + MLP degrades faster on chemical-space (−0.98) than on either
  property (−0.63) or structural (−0.23): its much-touted flatness on this
  endpoint does not extend to the chemical-space axis.
- **Mixed-effects interaction test:** joint LRT χ²(2) = 33.6, p = 5×10⁻⁸
  (significant); relative to `property`, structural coef = +0.34 (p = 0.011,
  significant — easier), chemspace coef = −0.46 (p = 0.0018, significant —
  steeper). Chemical-space is hardest, property intermediate, structural
  easiest.

## The tuned CatBoost baseline (`catboost_tuned`)

`catboost_tuned` answers the reviewer objection that trees only degrade fastest
because they were left untuned. It is a 24-config random search over CatBoost's
depth / learning rate / L2 / bagging parameters, run **once per endpoint on the
scaffold split** (seed 0, train → valid) and then frozen for the whole sweep —
tuned exactly as a leaderboard submission is, with no access to the harder
splits.

- **Tuning raises the level, not the robustness.** Where the search found a
  better configuration it improved absolute scores substantially — on
  `Clearance_Hepatocyte_AZ` `catboost_tuned` becomes the **single best model on
  six of the eleven splits** including scaffold, and on `HIA_Hou` it is (tied
  for) best on scaffold. On the other endpoints the search barely beat the
  defaults.
- **But its degradation slope tracks untuned CatBoost on every endpoint**
  (all three axes pooled): `BBB_Martins` −0.32 vs −0.29;
  `Clearance_Hepatocyte_AZ` −1.00 vs −1.05; `Clearance_Microsome_AZ` −0.58 vs
  −0.57; `VDss_Lombardo` −1.00 vs −0.99; `HIA_Hou` / `Half_Life_Obach` / `hERG`
  essentially identical (the search returned near-default parameters).
- **It still loses its lead on the hardest splits.** On
  `Clearance_Hepatocyte_AZ`, `catboost_tuned` tops six splits and is then
  beaten by ChemBERTa + MLP at `cluster_0.4` (P = 1.00) and Random Forest at
  `chemspace_0.25`.

So the fragility of tree ensembles under train/test shift is a property of the
model class here, not of the (light, fixed) hyperparameters.

## Does the split axis matter? (mixed-effects interaction test)

`score ~ difficulty × axis` (axis: structural / property / chemspace) on the
nine parametrised splits (three per axis), random per-model intercept + slope,
per-seed variance component. The **primary test is a joint likelihood-ratio
test** (maximum-likelihood fit, full model vs a model without the interaction
term, df = 2 for 3 axes): does the score-vs-difficulty slope depend on axis
identity *at all*? This generalises to any number of axes, unlike a single
hard-coded pairwise contrast. The individual `difficulty:axis[T.*]`
coefficients (restricted-maximum-likelihood fit, relative to the `property`
reference) are reported alongside as descriptive detail on which axis differs
and in which direction.

| endpoint | LRT χ²(2) | p | hardest axis |
| --- | --- | --- | --- |
| `Pgp_Broccatelli` | 63.9 | 1×10⁻¹⁴ | chemical-space |
| `VDss_Lombardo` | 52.4 | 4×10⁻¹² | property |
| `BBB_Martins` | 51.9 | 5×10⁻¹² | structural |
| `Clearance_Microsome_AZ` | 40.7 | 1×10⁻⁹ | property |
| `HIA_Hou` | 34.0 | 4×10⁻⁸ | property |
| `Clearance_Hepatocyte_AZ` | 33.6 | 5×10⁻⁸ | chemical-space |
| `hERG` | 1.6 | 0.45 | — (n.s.) |
| `Half_Life_Obach` | 0.3 | 0.86 | — (n.s.) |

- **The axis significantly modifies the degradation rate for 6 of 8 endpoints**
  (uncorrected p < 0.05), and **6 of 8 survive a Benjamini–Hochberg FDR
  correction** across the 8 tests (the six significant p-values are all
  ≤ 6×10⁻⁸; the two null ones are 0.45 and 0.86). "Which axis is harder" is not
  a nuisance — it is a real, measurable effect.
- **With only two axes, an earlier pass at this analysis found a clean split by
  task type — that pattern does not survive adding the third axis.** Among the
  three classification endpoints with a significant effect, the hardest axis is
  different in every single case: structural for `BBB_Martins`, property for
  `HIA_Hou`, chemical-space for `Pgp_Broccatelli`. Among the three regression
  endpoints, chemical-space is hardest for `Clearance_Hepatocyte_AZ`, and
  property for both `Clearance_Microsome_AZ` and `VDss_Lombardo`. There is no
  axis that is consistently hardest for any task type or metric — the clean
  two-axis pattern was an artefact of only having two candidates to compare.
  *Caveat:* task type and primary metric remain perfectly confounded
  (classification is always ROC-AUC, regression always Spearman ρ), so a
  metric-driven explanation for any *one* endpoint's direction cannot be ruled
  out — but no such explanation could produce three different "hardest axes"
  among the three classification endpoints alone.
- **Reading.** A benchmark that sweeps only one axis will over- or under-state a
  model's robustness, and by an amount and in a direction that depends on the
  endpoint. There is no single axis that is "the hard one", even within one
  task type.

## TabPFN — reconciling with the prior claims (anchor endpoints only)

Three recent papers report the tabular foundation model **TabPFN** beating
gradient-boosted trees, each under different conditions:

| claim | condition |
| --- | --- |
| **Hollmann et al. 2025, *Nature*** [8]: TabPFN outperforms tuned GBDTs | *general* tabular data, ≤ 10k rows / ≤ 500 features, no tuning |
| **Pinto 2025** [9]: TabPFN on par with CatBoost, ahead on 5 of 16 TDC ADMET tasks | the **standard TDC scaffold split** |
| **Ben Hicham et al. 2026** [10]: TabPFN beats CatBoost/XGBoost/RF, 86.2% vs 19.0% | Polaris / MoleculeACE, **TabPFN paired with a good molecular representation** |

We run `tabpfn` (untuned, CPU-trimmed: PCA to 100 features, 1000-row context, one
estimator) and `tabpfn_chemberta` (TabPFN on the frozen ChemBERTa embeddings, no
PCA — the [10] "good representation" condition) on the two anchor endpoints, on
the original structural and property axes (given TabPFN's per-fold cost, it was
not extended to the chemical-space axis added later for the core grid — see
Limitations).

**1. On the scaffold split we reproduce Pinto's picture.** `BBB_Martins`
`tabpfn` 0.913 vs CatBoost 0.921; `Clearance_Hepatocyte_AZ` `tabpfn` 0.433 vs
CatBoost 0.460 — both within one seed SD.

**2. With PCA-compressed fingerprints, `tabpfn`'s robustness is tree-like.**
Pooled slope with the boosted trees on both endpoints (`BBB_Martins` −0.34;
`Clearance_Hepatocyte_AZ` −0.66); on the regression endpoint it collapses on the
two hardest splits (`cluster_0.4` 0.293, `property_0.25` 0.264; ChemBERTa + MLP
beats it P = 1). So the "drop-in upgrade over GBDTs" reading of [8]–[9] does not
carry over to robustness under distribution shift.

**3. Swapping to the ChemBERTa representation — the [10] condition — helps, and
only for regression.**

- `Clearance_Hepatocyte_AZ`: `tabpfn_chemberta`'s slope goes from −0.66
  (fingerprints) to **−0.20 — the flattest of any model**; its hardest-split
  scores jump (`cluster_0.4` 0.394 vs 0.293, `property_0.25` 0.348 vs 0.264) to
  within one seed SD of ChemBERTa + MLP.
- `BBB_Martins`: no help — `tabpfn_chemberta` is at or below `tabpfn` on almost
  every split (`scaffold` 0.892 vs 0.913), slope −0.39 vs −0.34.
- **Neither variant tops a single split on either endpoint.** So a good
  representation buys TabPFN *robustness parity* on the regression endpoint, not
  the outright dominance [10] reports.

**Bottom line.** None of [8]–[10], whether or not they hold here, changes the
conclusions about ranking instability or axis dependence.

## Cross-cutting

- **The instability is not a Tanimoto-metric artefact.** The fingerprint-free
  property axis produces qualitative ranking shifts on every endpoint, and the
  interaction test shows it is often the *harder* axis; "difficulty" is not a
  single scalar that determines outcome.
- **Metric-choice caveat.** Spearman ρ (the primary regression metric) is
  rank-based and blind to a scale failure that raw metrics catch: the plain
  linear model, on `VDss_Lombardo` / `property_0.25` / seed 2, produces an RMSE
  of 5×10¹⁶ (log₁₀-scale target; a catastrophic Ridge extrapolation) that its
  Spearman score does not flag. Report both rank- and scale-based metrics.
- **Metric-choice sanity check (positive).** Ranking models by ROC-AUC vs by
  accuracy agrees with mean Spearman ρ = 0.92 (averaged over the four
  classification endpoints).

## Implication

For every one of the eight TDC ADMET endpoints tested, the model that would top
the leaderboard on the single scaffold split is beaten by another model on some
harder split — usually another tree ensemble, but for three endpoints a
different model family entirely (always, in this study, on the
physicochemical-extrapolation axis specifically). Whether that matters for a
given benchmark depends on the endpoint in a way that task type does not
predict, and on which of the three difficulty axes the hard split is built from
(a significant effect for six of eight endpoints, with no axis consistently
hardest even within one task type). Benchmark rankings should therefore be
reported against a sweep of split difficulties spanning more than one axis, and
"robust to harder splits" claims should say along which axis.

**For a practitioner picking a model off a TDC ADMET leaderboard**, the
actionable version of this is: do not treat the scaffold-split rank-1 model as
the safe default. Before committing to it, re-score the top 2–3 candidates on
at least one additional split — the physicochemical-extrapolation splits used
here are cheap (no fingerprints needed, just RDKit descriptors) and, per the
above, often expose a *different* kind of failure than a structural/cluster
split would. Prefer the model whose rank stays high across axes over the
model with the single best scaffold-split score.

## Limitations

- Eight endpoints (four classification, four regression). The panel is large
  enough to retire the two-endpoint "regression is less stable" claim but still
  small for the n = 8 descriptor correlations, which are reported as indicative
  only. Task type and primary metric are perfectly confounded (classification
  is always ROC-AUC, regression always Spearman ρ), so a metric-driven
  explanation for any *one* endpoint's axis direction cannot be ruled out — but
  no such explanation could produce three different "hardest axes" among the
  three classification endpoints alone, which argues against a simple
  task-type/metric story.
- Only 5 seeds per split, following TDC's own convention; the seed-bootstrap
  CIs and the mixed-effects models' per-seed variance component are therefore
  built on a coarse resample. More seeds would sharpen the CIs but requires
  re-running the full grid.
- `catboost_tuned` addresses the untuned-tree objection for CatBoost only; the
  other trees and the classical baselines keep light fixed hyperparameters. The
  tuning is deliberately scaffold-only (frozen for the sweep), so it does not
  speak to per-split tuning.
- The two TabPFN variants run on the anchor endpoints only (CPU cost), in a
  trimmed configuration, and — given TabPFN's per-fold cost — scoped to the
  original structural and property axes rather than extended to the
  chemical-space axis added later for the core grid; a GPU / full-context
  TabPFN across all three axes might do better.
- No graph neural network (CPU-cost limited — see
  [`related-work.md`](related-work.md)). k-NN and the linear model are range
  anchors.
- The difficulty axis is a nearest-neighbour Tanimoto statistic even for the
  property- and chemical-space-extrapolation splits; a fully axis-independent
  difficulty metric (e.g. a train-vs-test domain-classifier AUC) is future work.
- The physicochemical-extrapolation axis collapses 8 descriptors into one
  Euclidean distance, treating them as equally weighted and orthogonal. They
  are not: 10 of 28 descriptor pairs have `|r| ≥ 0.5` pooled across the 8
  endpoints, and the first two principal components already explain 73.5% of
  the variance (`experiments/check_property_descriptors.py`; see
  `study-design.md` for the full breakdown). The combined distance cannot
  attribute a molecule's outlyingness to a specific property and is not
  equivalent to sweeping each property independently; a single-property sweep
  was not tested. A covariance-aware (whitened-PCA) distance *is* tested, but
  on the fingerprint (the chemical-space axis) rather than on these 8
  physicochemical descriptors themselves.
- The three "matched" rungs are matched by construction, not by an exact
  difficulty-equalisation procedure; the residual mismatch is a few hundredths
  of the difficulty scale (see `axis_matched_comparison.csv`).
- `hERG` is the small (n ≈ 650) TDC `Tox` set, not the larger Karim collection;
  `VDss_Lombardo` and `Half_Life_Obach` are log₁₀-transformed (Spearman ρ
  unchanged; RMSE/MAE then in log₁₀ units).
