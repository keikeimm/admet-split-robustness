# Motivation

> **Draft.** The framing below is stable; the closing "Findings" paragraph is a
> placeholder to be written from the experimental results and reconciled with
> the final numbers and dataset names.

## Why ADMET benchmark design matters

Early prediction of ADMET properties (absorption, distribution, metabolism,
excretion, toxicity) helps drug programmes drop doomed candidates before they
consume development budget, and a large number of machine-learning models have
been proposed for the task. Adoption in industry nevertheless remains limited —
for ADME prediction specifically, reported uptake is around 29% — and the
barrier is less raw model accuracy than whether a prediction can be *trusted*
enough to act on.

To support that kind of trust assessment, the Therapeutics Data Commons (TDC)
ADMET benchmark evaluates models under a **Bemis–Murcko scaffold split**: the
rationale is that real medicinal-chemistry programmes keep moving into new
chemical territory, so a useful model must generalise from a known set of
compounds to structurally distant unknown ones, and a scaffold split is meant to
imitate that distance.

## Two limitations of the standard split

**It is binary.** Generalisation difficulty is captured only as "same scaffold
or not". How far structural similarity has to drop before predictive
performance starts to break down — the continuous trend — is not measured.

**It is a single boundary.** The scaffold assignment that defines the test set
is fixed. How much a leaderboard would reshuffle under a different, equally
defensible boundary has not been quantified.

On top of this, several independent studies report that gradient-boosted tree
ensembles (XGBoost, CatBoost) consistently beat chemical language models and
graph neural networks on the TDC ADMET leaderboard. Whether that ordering
survives a change in how hard, or how differently, the split is drawn is open.

## What this study does

We re-evaluate model rankings on two TDC ADMET endpoints
(`BBB_Martins`, classification; `Clearance_Hepatocyte_AZ`, regression) under a
sweep of train/test splits whose difficulty varies continuously — from a random
split, through loose structural-cluster splits, the standard scaffold split, and
on to strict cluster splits. Split difficulty is made explicit as the
distribution of each test molecule's nearest-neighbour Tanimoto similarity to
the training set. For each split we compare CPU-only models from two families —
gradient-boosted trees on fingerprints+descriptors (CatBoost, XGBoost) and a
chemical language model used as a frozen feature extractor (ChemBERTa embeddings
+ a small MLP) — on:

1. the ranking they produce at each difficulty level;
2. how steeply each model degrades as difficulty increases (a robustness
   coefficient);
3. the rank correlation between the standard-scaffold ("leaderboard") ordering
   and every other split's ordering, with confidence intervals over seeds.

A tabular foundation model (TabPFN) was part of the original plan but is not
included: its CPU inference cost on the target hardware (minutes per fold) is
prohibitive across the full grid of splits, seeds and endpoints.

## Findings

> Draft, from the current run (2 endpoints, 3 models, 5 seeds per split). Numbers
> are in `results/analysis/`; figures in `results/figures/`.

**The answer depends on the endpoint.**

On the **classification** endpoint (`BBB_Martins`, ROC-AUC) the leaderboard order
is stable across the whole sweep. CatBoost and XGBoost swap first place from split
to split (within-seed noise), but both stay ahead of the ChemBERTa-embedding MLP
at every difficulty level, and all three degrade at similar rates
(slope of AUROC vs difficulty ≈ −0.33 to −0.43).

On the **regression** endpoint (`Clearance_Hepatocyte_AZ`, Spearman ρ) the order
is **not** stable. On the standard scaffold split and everything easier, the tree
models lead (CatBoost first). But as the split tightens they fall off steeply
(slope ≈ −0.85 for CatBoost, −1.24 for XGBoost) while the ChemBERTa MLP barely
moves (slope ≈ −0.26, 95% CI spanning zero). On the two strictest cluster splits
the ChemBERTa MLP overtakes both tree models — at `cluster_0.4` it outscores
XGBoost on every one of the five seeds.

**Implication.** The gradient-boosted-tree advantage reported on the TDC ADMET
leaderboard is, for this metabolic-stability regression endpoint, an artefact of
where the scaffold split happens to draw the train/test boundary. A stricter — or
merely differently drawn — boundary puts a different model family on top. The
result should be read with the study's limits in mind: two endpoints, three
models, light untuned hyperparameters, and a rank statistic that is coarse with
only three models (the pairwise-dominance and slope analyses carry the weight).
