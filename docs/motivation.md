# Motivation

## Why ADMET benchmark design matters

Early prediction of ADMET properties (absorption, distribution, metabolism,
excretion, toxicity) helps drug programmes drop doomed candidates before they
consume development budget, and a large number of machine-learning models have
been proposed for the task. Adoption in industry nevertheless remains limited —
for ADME prediction specifically, reported uptake is around 29%, lower than for
tasks with cleaner, easier-to-validate data [1] — and the barrier is less raw
model accuracy than whether a prediction can be *trusted* enough to act on.

To support that kind of trust assessment, the Therapeutics Data Commons (TDC)
ADMET benchmark evaluates models under a **Bemis–Murcko scaffold split**: the
stated rationale is that compound structures change continually in drug
discovery, so a useful model must generalise from a known compound set to
structurally distant unknown drugs, and a scaffold split emulates that
distance [2]. (The 70/10/20 train/valid/test ratio used here also follows [2].)

## Two limitations of the standard split

**It is binary.** Generalisation difficulty is captured only as "same scaffold
or not". How far structural similarity has to drop before predictive
performance starts to break down — the continuous trend — is not measured.
Guo et al. [3] make the related point that scaffold splits *overestimate*
performance because molecules with different scaffolds are often still similar,
and propose a continuous UMAP-clustering alternative; this is the closest prior
work, and this study extends it (see below).

**It is a single boundary.** The scaffold assignment that defines the test set
is fixed. How much a leaderboard would reshuffle under a different, equally
defensible boundary has not been quantified. There is no direct prior work on
this; indirect evidence that reliability is uneven across the space a single
scaffold split carves out comes from [4], which finds generic scaffolds to be
calibration-failure hotspots.

## The open question

Several independent studies report that gradient-boosted tree ensembles
(XGBoost, CatBoost, LightGBM) consistently beat chemical language models and
graph neural networks on the TDC ADMET leaderboard (see
[`related-work.md`](related-work.md)). Whether that ordering survives a change in
*how hard*, or *how differently*, the train/test split is drawn is open — and
that is what this project measures.

Relative to [3], which compares the scaffold split against one alternative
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
