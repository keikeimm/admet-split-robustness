# Motivation

## Why ADMET benchmark design matters

Early prediction of ADMET properties (absorption, distribution, metabolism,
excretion, toxicity) is central to reducing late-stage attrition in drug
discovery: a candidate that fails on pharmacokinetics or
safety late in development wastes far more of a programme's budget than one
screened out early [1].

To address this, machine-learning-based ADMET prediction is expected to help
early in drug discovery. Adoption in industry nevertheless remains limited: for *ADME* prediction
specifically (absorption, distribution, metabolism, excretion — this survey's
own category, distinct from ADMET, which adds toxicity), reported uptake is
around 29% [2], and the barrier is less raw model accuracy than whether a
prediction can be *trusted* enough to act on. Restricted access to
pharmacokinetic data and inconsistent benchmarking practice across studies are
also implicated in this trust gap [3]. Benchmarking practice is part of that
trust problem: a reported leaderboard rank is only informative if the
leaderboard's split is representative of how the model will actually be
deployed.

The Therapeutics Data Commons (TDC) [4] is the dataset and benchmark suite
this study uses to examine that practice, because it is the **de facto
standard for ADMET property prediction**: its ADMET group packages 22 curated
endpoints behind one API, and it is the leaderboard against which essentially
every recent gradient-boosted-tree and tabular-foundation-model ADMET method
reports results (see [`related-work.md`](related-work.md) and references
[8]/[9]/[11]/[12]). TDC's ADMET leaderboard evaluates models under a
**Bemis–Murcko scaffold split**: the stated rationale is that compound
structures change continually in drug discovery, so a useful model must
generalise from a known compound set to structurally distant unknown drugs,
and a scaffold split emulates that distance [4]. (The 70/10/20 train/valid/test
ratio used here also follows [4].) This concern is not new: whether a model
can be trusted on chemistry it was not trained on is the classic QSAR
**applicability domain** question, formalised as early as an ECVAM expert
workshop in 2005 [6], with a direct empirical precedent showing that
similarity to the training set predicts prediction accuracy on unseen
compounds [5] — TDC's scaffold-split rationale continues a line of reasoning
roughly two decades old, not a benchmark-era invention.

## Two limitations of the standard split

**It is binary.** Generalisation difficulty is captured only as "same scaffold
or not". How far structural similarity has to drop before predictive
performance starts to break down — the continuous trend — is not measured.
Guo et al. [7] make the related point that scaffold splits *overestimate*
performance because molecules with different scaffolds are often still similar,
and propose a continuous UMAP-clustering alternative; this is the closest prior
work, and this study extends it (see below).

**It is a single boundary.** The scaffold assignment that defines the test set
is fixed. How much a leaderboard would reshuffle under a different, equally
defensible boundary has not been quantified. There is no prior work on this;
it is this study's own contribution.

## The open question

Several independent studies report that gradient-boosted tree ensembles
(XGBoost, CatBoost, LightGBM) consistently beat chemical language models and
graph neural networks on the TDC ADMET leaderboard (see
[`related-work.md`](related-work.md)). Whether that ordering survives a change in
*how hard*, or *how differently*, the train/test split is drawn is open — and
that is what this project measures.

Relative to [7], which compares the scaffold split against one alternative
(UMAP clustering) for virtual screening, this study runs a **continuous
difficulty sweep along three independent axes** (structural-cluster,
physicochemical-extrapolation, and chemical-space-extrapolation — the last a
continuous, rank-based operationalisation of the same "chemical space"
alternative [7] uses UMAP clustering for) and asks specifically how the TDC
ADMET *leaderboard ranking* moves, on a regression endpoint as well as a
classification one.

---

- Study design: [`study-design.md`](study-design.md)
- What earlier benchmarks compared: [`related-work.md`](related-work.md)
- Findings: [`results.md`](results.md)
- Full citations: [`references.md`](references.md)
