# admet-split-robustness

[![test](https://github.com/keikeimm/admet-split-robustness/actions/workflows/test.yml/badge.svg)](https://github.com/keikeimm/admet-split-robustness/actions/workflows/test.yml)

**How much of the TDC ADMET leaderboard ranking is an artefact of the split?**

The Therapeutics Data Commons (TDC) ADMET benchmark ranks models on a single,
fixed Bemis–Murcko scaffold split. That split measures generalisation only in a
binary way (same scaffold or not) and draws exactly one train/test boundary.
This project re-evaluates several model families under a *sweep* of splits whose
difficulty varies continuously, and asks how stable the resulting ranking is.

- Docs: [`motivation`](docs/motivation.md) · [`related-work`](docs/related-work.md) · [`study-design`](docs/study-design.md) · [`results`](docs/results.md) · [`references`](docs/references.md)
- Target venue: *Journal of Cheminformatics* (benchmark study)
- Compute: **CPU only** — every model is chosen to run without a GPU

## Result so far

*(9 models, 11 splits, 5 seeds, 8 endpoints = 3960 cells; + 2 TabPFN variants on
2 anchor endpoints, scoped to the original 2 axes — full numbers in
[`docs/results.md`](docs/results.md) and
[`results/analysis/`](results/analysis/summary.md))*

**For all eight endpoints, the model that tops the standard scaffold split is
never the top model across the whole difficulty sweep** — some harder split
unseats it every time, on at least one of the three axes. For five of the eight
the churn stays inside the tree-ensemble family (a different boosted tree wins
the hard split); for three (`BBB_Martins`, `Clearance_Hepatocyte_AZ`,
`Half_Life_Obach`) the tree lead is overturned by ChemBERTa + MLP or SVM and the
full ranking's Spearman correlation with the scaffold order drops to
**0.28–0.57**. In every one of these three cases the overturn happens on the
physicochemical-extrapolation axis specifically — the chemical-space axis's
hardest split never displaces the tree/ensemble lead on any of the eight
endpoints. Task type does **not** predict which happens — the two-endpoint
pilot's "regression is less stable" claim does not survive the wider panel.

A mixed-effects test (a joint likelihood-ratio test across all three axes)
confirms the split **axis** significantly changes the score-vs-difficulty slope
for **6 of 8** endpoints — but *which* axis is hardest varies by endpoint: among
the three classification endpoints with a significant effect, each of the three
axes (structural, property, chemical-space) is hardest exactly once, so there is
no universally harder axis, not even within one task type.

A CatBoost **tuned** once on the scaffold split (which becomes the single best
model on that split for `Clearance_Hepatocyte_AZ` and `HIA_Hou`) degrades just as
steeply as the untuned trees on every endpoint: the fragility is not a tuning
artefact.

**TabPFN** on the two anchor endpoints (PCA fingerprints and, separately,
ChemBERTa embeddings) never tops a split, though `tabpfn_chemberta` has the
flattest `Clearance_Hepatocyte_AZ` degradation slope of any model (−0.20).

![how each axis assigns train/val/test](results/figures/axis_diagram.png)
![performance vs split difficulty](results/figures/degradation.png)
![model rank per split, endpoints 1-4](results/figures/ranking_stability_1.png)
![model rank per split, endpoints 5-8](results/figures/ranking_stability_2.png)
![the three axes at matched difficulty, endpoints 1-4](results/figures/axis_comparison_1.png)
![the three axes at matched difficulty, endpoints 5-8](results/figures/axis_comparison_2.png)

## Study design

**Endpoints** — two anchors (worked examples) + a six-endpoint panel:

| endpoint | task | metric | role |
| --- | --- | --- | --- |
| `BBB_Martins` | blood–brain-barrier penetration | AUROC | anchor |
| `Clearance_Hepatocyte_AZ` | hepatocyte intrinsic clearance | Spearman ρ | anchor |
| `HIA_Hou`, `Pgp_Broccatelli`, `hERG` | absorption / transport / tox (binary) | AUROC | panel |
| `Clearance_Microsome_AZ`, `VDss_Lombardo`*, `Half_Life_Obach`* | clearance / distribution / kinetics | Spearman ρ | panel |

<sub>* log₁₀-transformed (spans > 4 orders of magnitude); Spearman ρ unchanged.</sub>

**Split sweep** — 11 splits, 5 seeds each: one unbiased baseline plus three
independent difficulty axes:

| | splits | construction |
| --- | --- | --- |
| baseline | `random` | uniform random assignment — no structural or physicochemical bias; the shared zero-difficulty anchor, not a rung of any axis below |
| structural distance (4) | `cluster_0.8`, `scaffold`, `cluster_0.6`, `cluster_0.4` | Butina clustering of ECFP4 at a Tanimoto cutoff (whole clusters kept together; lower cutoff → larger gap) + TDC's Bemis–Murcko scaffold split |
| physicochemical extrapolation (3) | `property_0.6`, `property_0.4`, `property_0.25` | test drawn from the most property-outlying `tail` fraction in a standardised 8-descriptor space (MW, cLogP, TPSA, HBD, HBA, RotB, FractionCSP3, aromatic rings); smaller tail → deeper into the extremes |
| chemical-space extrapolation (3) | `chemspace_0.6`, `chemspace_0.4`, `chemspace_0.25` | same tail-pool-then-sample mechanism as the property axis, but outlyingness is distance from centroid in a whitened PCA embedding of the ECFP4 fingerprint (≥80% of bit-vector variance retained) instead of the 8 descriptors |

The property and chemical-space axes use a different, rank-based mechanism from
the structural-distance axis; the property axis is deliberately **not**
fingerprint-based (so it checks that any ranking instability is not an artefact
of the Tanimoto metric), while the chemical-space axis *is* fingerprint-based,
bridging the other two. Difficulty is quantified for every split as
**`1 − median`** of each test molecule's nearest-neighbour Tanimoto similarity to
the training set, and increases monotonically along all three sweeps on all
eight endpoints.

**Models** (feature vector → prediction, unified interface):

| family | models | input features |
| --- | --- | --- |
| tree ensembles | CatBoost, XGBoost, LightGBM, Random Forest | ECFP4 (1024 bit) + ~210 RDKit descriptors |
| tree ensembles (tuned) | `catboost_tuned` — CatBoost tuned once per endpoint on the scaffold split, then frozen | same |
| kernel / instance / linear | SVM (RBF), k-NN, linear (logistic / ridge) | same, standardised |
| chemical language model | ChemBERTa embeddings + 2-layer MLP | frozen `DeepChem/ChemBERTa-77M-MLM` mean-pooled embeddings |
| tabular foundation model | TabPFN — `tabpfn` (CPU-trimmed: PCA-100, 1000-row context, 1 estimator) and `tabpfn_chemberta` (ChemBERTa embeddings, no PCA) | anchor endpoints only |

The 9 models run on all 8 endpoints. `catboost_tuned` is the "tuned tree
baseline" — it tests whether "trees crash on hard splits" is explained by
insufficient tuning. Every other model keeps light fixed hyperparameters (no
per-split tuning), so the sweep measures ranking stability, not tuning effort.
The two TabPFN variants run separately (`uv sync --extra tabpfn && make tabpfn`)
on the anchor endpoints only, because one fold is ≈ 136–200 s on the 4-core CPU
here. A graph neural network is left for a
follow-up (same constraint). Rationale and citations for the model choices:
[`docs/related-work.md`](docs/related-work.md).

**Analysis:** per-split model rankings; degradation curves (performance vs split
difficulty); Spearman rank correlation between the leaderboard (scaffold) order
and every other split's order, with bootstrap 95% CIs over seeds; a robustness
coefficient (slope of performance vs difficulty) per model; per-axis robustness
slopes and matched-rung comparisons; a mixed-effects `score ~ difficulty × axis`
interaction test (per endpoint + pooled); and a one-row-per-endpoint
cross-endpoint pattern table.

## Pipeline

```
data_loading  ──►  build_splits  ──►  build_features  ──►  evaluate  ──►  analysis
   raw TDC          splits +           ECFP4+desc /          metrics +      rankings,
   + dedup          difficulty         ChemBERTa             predictions    curves, CIs
 [implemented]     [implemented]      [implemented]         [implemented]  [implemented]
```

Correctness is guarded by a `pytest` suite (`tests/`): split leak-freeness and
difficulty ordering, feature row-alignment and batch-order invariance, metric
sign/range, per-model sanity (learns a known signal, deterministic per seed),
and an end-to-end pipeline check on a synthetic endpoint that fails if
train/test leak or features/labels get misaligned.

## Repository layout

```
admet-split-robustness/
├── data/
│   ├── raw/               # datasets as downloaded from TDC (regenerated, not tracked)
│   └── processed/         # deduplicated splits + cached features; the split
│                          # indices, nearest-neighbour similarities, difficulty
│                          # summaries, and tuned-CatBoost params ARE tracked
│                          # (force-added -- see .gitignore) for transparency;
│                          # the bulky feature matrices (*.npy, ~55 MB) are not
├── src/
│   ├── data_loading.py    # TDC retrieval + canonical-SMILES deduplication
│   ├── splits.py          # the four split strategies + nearest-neighbour similarity
│   ├── build_splits.py    # generate and cache every split + its difficulty profile
│   ├── features.py        # ECFP4 + RDKit descriptors; frozen ChemBERTa embeddings
│   ├── build_features.py  # compute both feature matrices once per endpoint and cache them
│   ├── metrics.py         # ROC-AUC / Spearman scoring (primary + secondary)
│   ├── models/            # base + tree_model, sklearn_model, clm_model, tabpfn_model + registry
│   ├── evaluate.py        # model × split × endpoint × seed → metrics + predictions
│   └── analysis.py        # rankings, degradation curves, rank-correlation CIs, robustness slopes
├── experiments/
│   ├── configs/           # experiment settings (YAML)
│   ├── check_splits.py    # validates the generated splits (sizes, coverage, monotonic difficulty)
│   ├── check_features.py  # validates the cached features (row alignment, finiteness)
│   ├── tune_catboost.py   # scaffold-only hyperparameter search for catboost_tuned
│   ├── record_run_metadata.py  # snapshots git commit + package versions used
│   └── run_tabpfn.py      # runs the optional TabPFN cells
├── tests/                 # pytest correctness suite (see below), incl.
│                          # test_grid_integrity.py, which checks the
│                          # *committed* all_metrics.csv for missing/duplicate
│                          # cells and out-of-range metrics
├── docs/                  # motivation, related work, study design, results, references
├── paper/                 # Journal of Cheminformatics manuscript (BMC LaTeX) + submission guide
└── results/
    ├── raw_metrics/       # all_metrics.csv (tracked: the flat per-cell metric
    │                      # table analysis.py consumes); the bulkier per-cell
    │                      # JSON records with raw predictions are not tracked
    ├── analysis/          # rankings, rank correlation, dominance, robustness
    │                      # slopes, summary.md, run_metadata.json (tracked)
    └── figures/           # axis_diagram, degradation, ranking_stability_1/2,
                           # axis_comparison_1/2 (.pdf: manuscript, .png: preview)
```

## Reproduce

In one step, after `uv sync`: **`make reproduce`** (runs the chain below; every
stage caches its output, so re-runs only redo what changed). `make test` runs the
pytest suite.

```bash
uv sync                                        # locked env: Python 3.11, CPU-only torch

uv run python -m src.build_splits              # data/processed/<endpoint>/{splits,nn_sim}/, split_difficulty.csv
uv run python -m experiments.check_splits      # sanity checks on the above

uv run python -m src.build_features            # data/processed/<endpoint>/features/{fingerprint_descriptors,chemberta}.npy
uv run python -m experiments.check_features    # sanity checks on the above

uv run python -m experiments.tune_catboost     # data/processed/<endpoint>/tuned_catboost.json (for catboost_tuned)

uv run python -m src.evaluate --smoke          # one grid cell, end-to-end check
uv run python -m src.evaluate                  # full grid -> results/raw_metrics/*.json + all_metrics.csv

uv run python -m src.analysis                  # results/analysis/*.csv + summary.md, results/figures/*.{pdf,png}
```

Feature extraction is CPU-only; ChemBERTa embeddings for all eight endpoints
(~7,400 molecules total) take ~10 min. Tuning is ~40 min; the full 3960-cell
grid is a few hours on a 4-core CPU (the deep-tree `catboost_tuned` cells and
ChemBERTa + MLP dominate).

Optional TabPFN cells (anchor endpoints only, not in the default grid):

```bash
uv sync --extra tabpfn
uv run python -m experiments.run_tabpfn        # both variants, BBB_Martins + Clearance_Hepatocyte_AZ; re-run src.analysis after
```

### Tests

```bash
uv run pytest                  # full correctness suite
uv run pytest -m "not slow"    # quick subset (synthetic data only, no artefacts/model needed)
```

`slow` tests cross-check the live extractors against the cached artefacts and
need `build_splits` / `build_features` to have run (they skip cleanly otherwise).
`tests/test_grid_integrity.py` is fast (it just reads the committed
`all_metrics.csv`, tracked in git) and checks the actual grid output for
missing cells, duplicates, and out-of-range metrics — it skips cleanly if
`all_metrics.csv` isn't there yet, and otherwise runs on every `pytest`
invocation without needing the models or a rebuild.

### Data preprocessing

TDC ships both endpoints with duplicate structures (replicate measurements in
`Clearance_Hepatocyte_AZ`; a few name collisions in `BBB_Martins`). We
canonicalise every SMILES with RDKit and collapse exact structural duplicates —
regression labels by median, classification labels by majority vote (tied votes
dropped). This removes the train/test leakage that random and cluster splits
would otherwise incur. `src.data_loading.dedup_report` prints the exact effect
(`BBB_Martins` 2030 → 1965 rows; `Clearance_Hepatocyte_AZ` 1213 → 1020).

## Dependencies

Managed with [uv](https://docs.astral.sh/uv/); `pyproject.toml` + `uv.lock` are
the single source of truth (Python 3.11, `torch` from the PyTorch CPU wheel
index). `pyproject.toml` documents why several packages are version-pinned
(notably `PyTDC==0.4.1`, the version used by the TDC ADMET leaderboard papers and
the last without the single-cell genomics dependency stack).
