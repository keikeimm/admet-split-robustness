# Study design

We re-evaluate model rankings on two TDC ADMET endpoints under a sweep of
train/test splits whose difficulty varies continuously along two independent
axes, and measure how stable the ranking is.

## Endpoints

| endpoint | task | metric | rows (after dedup) |
| --- | --- | --- | --- |
| `BBB_Martins` | blood–brain-barrier penetration (binary) | ROC-AUC | 1965 |
| `Clearance_Hepatocyte_AZ` | hepatocyte clearance (real-valued) | Spearman ρ | 1020 |

One classification, one regression; both are on the TDC ADMET leaderboard.
Deduplication policy: canonicalise every SMILES with RDKit and collapse exact
structural duplicates — regression labels by median over replicate measurements,
classification labels by majority vote (tied votes dropped). This removes the
train/test leakage that random and cluster splits would otherwise incur.

## Split axes

All splits use a 70/10/20 train/valid/test fraction and are generated with five
seeds each (TDC's convention).

### Axis 1 — structural distance

| split | construction |
| --- | --- |
| `random` | uniform — lower bound on difficulty |
| `cluster_0.8` | Butina clustering of ECFP4 at Tanimoto cutoff 0.8; whole clusters kept on one side |
| `scaffold` | TDC's own Bemis–Murcko scaffold split (the leaderboard anchor) |
| `cluster_0.6` | Butina at Tanimoto 0.6 |
| `cluster_0.4` | Butina at Tanimoto 0.4 — coarsest clusters, largest train/test gap |

Lower Tanimoto cutoff → coarser clusters → whole neighbourhoods forced onto one
side → larger generalisation gap.

### Axis 2 — physicochemical extrapolation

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
| kernel / instance / linear | SVM (RBF), k-NN, linear (logistic / ridge) | same; standardised |
| chemical language model | ChemBERTa embeddings + 2-layer MLP | frozen `DeepChem/ChemBERTa-77M-MLM`, mean-pooled |
| tabular foundation model | TabPFN (PCA-100, 1000-row context, 1 estimator) | same; run as a separate ≈ 3.7 h step (`uv sync --extra tabpfn`, `make tabpfn`) |

## Analysis

For each endpoint (`src/analysis.py`):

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
   seed-bootstrap CI on the difference. Answers whether accuracy depends on
   *which* axis produced a given difficulty level, not just on the difficulty
   level itself.

Grid: 9 models × 8 splits × 2 endpoints × 5 seeds = 720 cells (8 models = 640
via `make reproduce`, plus TabPFN's 80 via `make tabpfn`), one JSON record per
cell (metadata + all metrics + raw test predictions) so the analysis can
resample.
