# Motivation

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

## The open question

Several independent studies report that gradient-boosted tree ensembles
(XGBoost, CatBoost, LightGBM) consistently beat chemical language models and
graph neural networks on the TDC ADMET leaderboard (see
[`related-work.md`](related-work.md)). Whether that ordering survives a change in
*how hard*, or *how differently*, the train/test split is drawn is open — and
that is what this project measures.

- Study design: [`study-design.md`](study-design.md)
- What earlier benchmarks compared: [`related-work.md`](related-work.md)
- Findings: [`results.md`](results.md)
