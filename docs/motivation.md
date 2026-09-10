# Motivation

## Why ADMET benchmark design matters

In drug discovery, the later a candidate's failure on pharmacokinetics or
safety is discovered, the more of a programme's budget has already been spent
reaching that point. Identifying such failures as early as possible is
therefore central to reducing costly late-stage attrition — specifically the
kind driven by ADMET properties (absorption, distribution, metabolism,
excretion, toxicity) — a point long recognised in the pharmaceutical
literature [1].

A large number of machine-learning models have been proposed for this
early-prediction task. Adoption in industry nevertheless remains limited: for
*ADME* prediction specifically (absorption, distribution, metabolism,
excretion — this survey's own category, distinct from ADMET, which adds
toxicity), reported uptake is around 29% [2], and the barrier is less raw
model accuracy than whether a prediction can be *trusted* enough to act on.
That trust gap is not only about accuracy: a recent scoping review of
AI-driven pharmacokinetic property prediction identifies restricted access to
*in vivo* and clinical PK data (largely retained by industry and not
released), the high cost and consequent scarcity of some measurements (e.g.
brain PK), and heterogeneous datasets/endpoints/validation protocols across
studies that make reported model performance difficult to compare, as further
barriers [3]. Benchmarking practice is part of that trust problem: a reported
leaderboard rank is only informative if the leaderboard's split is
representative of how the model will actually be deployed.

The Therapeutics Data Commons (TDC) [4] is the dataset and benchmark suite
this study uses to examine that practice, because it is the **de facto
standard for ADMET property prediction**: its ADMET group packages 22 curated
endpoints behind one API, and it is the leaderboard against which essentially
every recent gradient-boosted-tree and tabular-foundation-model ADMET method
reports results (see [`related-work.md`](related-work.md) and references
[6]/[7]/[9]/[10]). TDC's ADMET leaderboard evaluates models under a
**Bemis–Murcko scaffold split**: the stated rationale is that compound
structures change continually in drug discovery, so a useful model must
generalise from a known compound set to structurally distant unknown drugs,
and a scaffold split emulates that distance [4]. (The 70/10/20 train/valid/test
ratio used here also follows [4].)

## Two limitations of the standard split

**It is binary.** Generalisation difficulty is captured only as "same scaffold
or not". How far structural similarity has to drop before predictive
performance starts to break down — the continuous trend — is not measured.
Guo et al. [5] make the related point that scaffold splits *overestimate*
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

Relative to [5], which compares the scaffold split against one alternative
(UMAP clustering) for virtual screening, this study runs a **continuous
difficulty sweep along two independent axes** (structural-cluster and
physicochemical-extrapolation) and asks specifically how the TDC ADMET
*leaderboard ranking* moves, on a regression endpoint as well as a
classification one.

---

- Study design: [`study-design.md`](study-design.md)
- What earlier benchmarks compared: [`related-work.md`](related-work.md)
- Findings: [`results.md`](results.md)
- Full citations: [`references.md`](references.md)
