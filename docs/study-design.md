# Study design

We re-evaluate model rankings on eight TDC ADMET endpoints under a sweep of
train/test splits whose difficulty varies continuously along three independent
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
seeds each (TDC's convention). Eleven splits total: one unbiased baseline plus
three independent difficulty axes.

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
side → larger generalisation gap. The point of keeping whole clusters intact is
to rule out the scenario a random split allows — a near-identical molecule on
each side of the boundary — which Wallach & Heifets (2018) show inflates
ligand-based benchmark scores by rewarding memorisation rather than
generalisation.

**How a cluster split actually assigns train/valid/test** (`_assign_groups` in
`src/splits.py`) — this is a common point of confusion, so spelled out
precisely: Butina clustering at a given cutoff produces some number of
clusters (typically dozens to hundreds, *not* a small fixed count). To build
one split: shuffle the clusters using the split's seed; then walk the shuffled
order and pour clusters — *whole*, never split — first into `test` until the
next cluster would push it past 20% of the dataset, then into `valid` until
the next would push it past 10%, and put everything left over in `train`.
Difficulty is therefore an *emergent* consequence of cluster size, not a
deliberate choice of "the most different clusters go to test": a lower
Tanimoto cutoff merges more molecules into fewer, larger clusters, so whole
neighbourhoods of similar compounds are more likely to land together on one
side of the (still effectively random) partition, widening the train/test gap
on average across seeds. `scaffold` is built the same way, substituting
scaffold groups for Butina clusters.

### Axis 2 — physicochemical extrapolation (3 splits)

| split | construction |
| --- | --- |
| `property_0.6` | test drawn from the most property-outlying 60% of molecules |
| `property_0.4` | … most outlying 40% |
| `property_0.25` | … most outlying 25% — test packed into the property extremes |

This axis operationalises the classic QSAR notion of applicability domain
(distance from the training set in descriptor space) as a continuous sweep,
rather than a binary in/out-of-domain call. The concept rests on two
foundational results predating TDC by well over a decade: similarity to the
training set predicts a model's accuracy on a query molecule (Sheridan,
Feuston, Maiorov & Kearsley, 2004, *J. Chem. Inf. Comput. Sci.* 44(6),
1912–1928, DOI 10.1021/ci049782w), formalised as "applicability domain" by an
ECVAM expert workshop (Netzeva et al., 2005, *ATLA* 33(2), 155–173, DOI
10.1177/026119290503300209).

**This axis works by a different, rank-based mechanism** (`property_split` in
`src/splits.py`), not by the shuffle-and-pour-clusters logic above: outlyingness
is the Euclidean distance from the dataset centroid in a standardised
8-descriptor space (MolWt, cLogP, TPSA, HBD, HBA, rotatable bonds, FractionCSP3,
aromatic rings); molecules are ranked by outlyingness, the most-outlying `tail`
fraction becomes a candidate pool, and `test` is sampled from that pool
(`train`/`valid` split randomly from the rest). A smaller `tail` concentrates
the pool, and hence the test set, further into the property extremes. This
axis is deliberately **not** fingerprint-based, so it checks that any ranking
instability is not an artefact of the Tanimoto metric specifically.

**Is one combined Euclidean distance over 8 descriptors a valid way to define
"physicochemical extrapolation"?** Only partially, and this is a real
limitation, not just a design footnote. Collapsing 8 descriptors into one
distance treats them as equally weighted and orthogonal; they are not. Pooled
across all 8 endpoints:

- 10 of the 28 descriptor pairs have `|r| ≥ 0.5` (up to `r = 0.88` between TPSA
  and H-bond-acceptor count) — MolWt/TPSA/HBD/HBA/RotB form a correlated
  "molecular size / polarity" cluster, and FractionCSP3 anti-correlates with
  aromatic-ring count (`r = -0.63`).
- The first two principal components of the standardised 8-D space already
  explain 73.5% of the variance — effectively ~2 latent factors, not 8
  independent axes.

So the combined distance is dominated by a small number of factors, and it
cannot say *which* individual property drives a given molecule's outlyingness
— a molecule can be "outlying" because of MW alone, cLogP alone, or some
combination, and this axis does not distinguish those cases. It was used
because it gives one difficulty scale applicable identically across all 8
endpoints regardless of which individual property matters most for a given
one. A single-property sweep (e.g. splitting on cLogP alone, repeated per
property) would be more interpretable per property, and a covariance-aware
distance (Mahalanobis, or Euclidean in a PCA-whitened space) would not conflate
correlated descriptors the way raw standardised Euclidean does — the latter is
exactly what Axis 3 below does, on the fingerprint instead of the 8
descriptors.

### Axis 3 — chemical-space extrapolation (3 splits)

| split | construction |
| --- | --- |
| `chemspace_0.6` | test drawn from the most PCA-outlying 60% of molecules |
| `chemspace_0.4` | … most outlying 40% |
| `chemspace_0.25` | … most outlying 25% — test packed into the embedding extremes |

This axis is the structural analogue of Axis 2: same rank-based
pool-then-sample mechanism (`chemspace_split` in `src/splits.py`), but
outlyingness is measured in *chemical* space rather than *physicochemical*
space. Concretely: take each molecule's ECFP4 fingerprint, run PCA on the
fingerprint matrix keeping the components that jointly explain ≥80% of the
bit-vector variance, whiten them (divide each retained component by its own
standard deviation, so every direction counts equally — this also resolves
the Axis 2 "not covariance-aware" complaint, since PCA decorrelates first),
and take the Euclidean norm of each molecule's whitened coordinates from the
origin (PCA already centres the data, so this is distance from the centroid).
Molecules are ranked by that distance; the same tail-pool-then-sample
mechanism as `property_split` builds the split.

Unlike Axis 2, this needed many more components to reach 80% of variance —
roughly 150–280 out of ~600–2000 possible, depending on the endpoint
(`k` is chosen per endpoint by `_chemspace_outlyingness`, not fixed), versus
2 components for 73.5% of the 8-descriptor space. Structural variation in a
2048-bit Morgan fingerprint is spread across far more independent directions
than 8 correlated physicochemical descriptors, so no small number of PCs
captures "the" chemical-space position the way 2 PCs captured "the"
physicochemical position.

This axis directly operationalises the "chemical space" alternative to
scaffold splits that Guo et al. propose (they use UMAP clustering for virtual
screening); here it is folded into the same continuous rank-based difficulty
sweep as Axis 2, and is fingerprint-based like Axis 1 but rank-based like
Axis 2 — a bridge between the two, and a second, independent way (beyond the
Butina-cluster axis) of checking whether ranking instability tracks
structural similarity specifically or physicochemical extrapolation more
generally.

## Difficulty metric

For every split (all three axes) we record the distribution of each test
molecule's nearest-neighbour Tanimoto similarity to the training set; the
headline difficulty value is **`1 − median`** of that distribution. Measured
difficulty increases monotonically along all three sweeps on all endpoints.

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
   construction across all three axes (`cluster_0.8`↔`property_0.6`↔
   `chemspace_0.6`, `cluster_0.6`↔`property_0.4`↔`chemspace_0.4`,
   `cluster_0.4`↔`property_0.25`↔`chemspace_0.25`), with every pairwise
   difference between axes reported with a seed-bootstrap CI.
7. **Interaction test** — a mixed-effects model `score ~ difficulty × axis` on
   the nine parametrised splits (random per-model intercept + slope, per-seed
   variance component). The primary test is a joint likelihood-ratio test (ML
   fit, full model vs a model without the interaction term, df = 2) of whether
   the score-vs-difficulty slope depends on axis identity at all — this
   generalises to any number of axes rather than hard-coding one pairwise
   contrast. The individual `difficulty:axis[T.*]` coefficients (REML fit,
   relative to the `property` reference level) are also reported, as
   descriptive detail on which axis differs and in which direction. Fitted per
   endpoint and pooled (per-endpoint z-scored response).
8. **Cross-endpoint pattern** — one row per endpoint (`endpoint_pattern.csv`):
   ranking instability at the hardest split, number of distinct rank-1 models
   across the sweep, spread of the per-model robustness slopes, alongside
   endpoint descriptors (task, size, difficulty span), with indicative
   (n = 8) correlations.

Grid: 9 models × 11 splits × 8 endpoints × 5 seeds = 3960 cells via
`make reproduce` (`make tune` first tunes the CatBoost baseline). The two TabPFN
variants add 8 splits × 2 anchor endpoints × 5 seeds × 2 = 160 cells via
`make tabpfn` -- given TabPFN's per-fold cost, it remains scoped to the
original two axes (structural, property) rather than extended to the
chemical-space axis. One JSON record per cell (metadata + all metrics + raw
test predictions) so the analysis can resample.
