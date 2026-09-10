# Study design

We re-evaluate model rankings on eight TDC ADMET endpoints under a sweep of
train/test splits whose difficulty varies continuously along two independent
axes, and measure how stable the ranking is.

## Endpoints

Two **anchor** endpoints, carried from the start of the study and used as the
worked examples, plus a **panel** of six more that turns the two-endpoint
observation into a pattern.

| endpoint | task | metric | rows (dedup) | role |
| --- | --- | --- | --- | --- |
| `BBB_Martins` | blood–brain-barrier penetration | ROC-AUC | 1965 | anchor |
| `Clearance_Hepatocyte_AZ` | hepatocyte intrinsic clearance | Spearman ρ | 1020 | anchor |
| `HIA_Hou` | human intestinal absorption | ROC-AUC | 578 | panel |
| `Pgp_Broccatelli` | P-glycoprotein inhibition | ROC-AUC | 1212 | panel |
| `hERG` | hERG channel blockade | ROC-AUC | 645 | panel |
| `Clearance_Microsome_AZ` | microsomal intrinsic clearance | Spearman ρ | 1102 | panel |
| `VDss_Lombardo` | steady-state volume of distribution (log₁₀) | Spearman ρ | 1111 | panel |
| `Half_Life_Obach` | terminal half-life (log₁₀) | Spearman ρ | 665 | panel |

Four classification, four regression; all are TDC ADMET tasks (seven from the
`ADME` group, `hERG` from `Tox`). `VDss_Lombardo` and `Half_Life_Obach` span more
than four orders of magnitude and are log₁₀-transformed: this leaves the
rank-based primary metric (Spearman ρ) exactly unchanged and keeps model training
and the raw-scale metrics (RMSE/MAE, then in log₁₀ units) well-behaved.

Deduplication policy: canonicalise every SMILES with RDKit and collapse exact
structural duplicates — regression labels by median over replicate measurements,
classification labels by majority vote (tied votes dropped). This removes the
train/test leakage that random and cluster splits would otherwise incur.

## Split axes

All splits use a 70/10/20 train/valid/test fraction and are generated with five
seeds each (TDC's convention). Eight splits total: one unbiased baseline plus
two independent difficulty axes.

### Baseline — random

| split | construction |
| --- | --- |
| `random` | uniform random assignment — no structural or physicochemical bias in either direction |

`random` is neither a structural-distance split nor a physicochemical
one — it introduces no deliberate bias at all, so it is the natural
zero-difficulty point. It is used as the shared low-difficulty anchor when
fitting a slope *within* each axis (`axis_robustness_slopes` in
`src/analysis.py`), but it is not itself a rung of either axis.

### Axis 1 — structural distance (4 splits)

| split | construction |
| --- | --- |
| `cluster_0.8` | Butina clustering of ECFP4 at Tanimoto cutoff 0.8; whole clusters kept on one side |
| `scaffold` | TDC's own Bemis–Murcko scaffold split (the leaderboard anchor) |
| `cluster_0.6` | Butina at Tanimoto 0.6 |
| `cluster_0.4` | Butina at Tanimoto 0.4 — coarsest clusters, largest train/test gap |

Lower Tanimoto cutoff → coarser clusters → whole neighbourhoods forced onto one
side → larger generalisation gap.

### Axis 2 — physicochemical extrapolation (3 splits)

| split | construction |
| --- | --- |
| `property_0.6` | test drawn from the most property-outlying 60% of molecules |
| `property_0.4` | … most outlying 40% |
| `property_0.25` | … most outlying 25% — test packed into the property extremes |

Outlyingness = Euclidean distance from the dataset centroid in a standardised
8-descriptor space (MolWt, cLogP, TPSA, HBD, HBA, rotatable bonds, FractionCSP3,
aromatic rings). This axis is **not** fingerprint-based, so it checks that any
ranking instability is not an artefact of the Tanimoto metric.

## Difficulty metric

For every split (both axes) we record the distribution of each test molecule's
nearest-neighbour Tanimoto similarity to the training set; the headline
difficulty value is **`1 − median`** of that distribution. Measured difficulty
increases monotonically along both sweeps on both endpoints, which is checked by
`experiments/check_splits.py`.

## Models

Three families, all CPU-only, all with a unified `fit` / `predict` interface and
light fixed hyperparameters (no per-split tuning). See
[`related-work.md`](related-work.md) for why these and not others.

| family | models | features |
| --- | --- | --- |
| tree ensembles | CatBoost, XGBoost, LightGBM, Random Forest | ECFP4 (1024 bit) + ~210 RDKit descriptors |
| tree ensembles (tuned) | `catboost_tuned` — CatBoost with per-endpoint hyperparameters tuned once on the scaffold split (seed 0, 24-config random search) and then frozen for the whole sweep | same |
| kernel / instance / linear | SVM (RBF), k-NN, linear (logistic / ridge) | same; standardised |
| chemical language model | ChemBERTa embeddings + 2-layer MLP | frozen `DeepChem/ChemBERTa-77M-MLM`, mean-pooled |
| tabular foundation model | `tabpfn` (PCA-100, 1000-row context, 1 estimator) and `tabpfn_chemberta` (ChemBERTa embeddings, no PCA) | run as a separate step on the 2 anchor endpoints only (`uv sync --extra tabpfn`, `make tabpfn`) |

The default grid is the 9 models on all 8 endpoints. `catboost_tuned` is the
"tuned tree baseline": it answers the objection that trees only degrade fastest
on hard splits *because* they were left untuned — the tuning is done exactly as a
leaderboard submission would (once, on the scaffold split, no peeking at the
harder splits). The two TabPFN variants are an opt-in add-on on the anchor
endpoints only, kept out of the cross-endpoint tables so those compare one model
set; `src/analysis.py` reports them separately.

## Analysis

The headline cross-endpoint analysis uses the 9-model grid common to all
endpoints. For each endpoint (`src/analysis.py`):

1. **Rankings** — model order by mean primary score at each split.
2. **Degradation curves** — primary score vs split difficulty, per model /
   family, with an OLS trend.
3. **Rank correlation** — Spearman ρ between the scaffold ("leaderboard")
   ordering and every other split's ordering, with a seed-bootstrap 95% CI.
4. **Pairwise dominance** — for each model pair and split, the fraction of seeds
   where model A beats model B, and whether that majority order flips relative to
   the scaffold split.
5. **Robustness coefficient** — OLS slope of score vs difficulty per model, with
   a bootstrap CI; a flatter (less negative) slope = more robust to harder
   splits.
6. **Axis comparison** — the same two questions repeated *within each split
   axis separately* (holding `random` + the axis's own three thresholds/tails
   fixed): (a) an axis-specific robustness slope per model, to check whether a
   model's apparent robustness is symmetric across axes or concentrated on one;
   (b) a direct score comparison at three difficulty rungs matched by
   construction across the two axes (`cluster_0.8`↔`property_0.6`,
   `cluster_0.6`↔`property_0.4`, `cluster_0.4`↔`property_0.25`), with a
   seed-bootstrap CI on the difference.
7. **Interaction test** — a mixed-effects model `score ~ difficulty × axis` on
   the six parametrised splits (random per-model intercept + slope, per-seed
   variance component). The `difficulty:axis` term makes the "the axis matters"
   claim inferential rather than descriptive: a non-zero coefficient means the
   score-vs-difficulty slope itself differs between the two axes. Fitted per
   endpoint and pooled (per-endpoint z-scored response).
8. **Cross-endpoint pattern** — one row per endpoint (`endpoint_pattern.csv`):
   ranking instability at the hardest split, number of distinct rank-1 models
   across the sweep, spread of the per-model robustness slopes, alongside
   endpoint descriptors (task, size, difficulty span), with indicative
   (n = 8) correlations.

Grid: 9 models × 8 splits × 8 endpoints × 5 seeds = 2880 cells via
`make reproduce` (`make tune` first tunes the CatBoost baseline). The two TabPFN
variants add 8 splits × 2 anchor endpoints × 5 seeds × 2 = 160 cells via
`make tabpfn`. One JSON record per cell (metadata + all metrics + raw test
predictions) so the analysis can resample.
