# admet-split-robustness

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

*(being regenerated for the expanded 8-model / 8-split grid; the summary below is
from the earlier 3-model / 5-split run — full numbers in [`results/analysis/`](results/analysis/summary.md))*

The answer is endpoint-dependent. On **`BBB_Martins`** (classification) the
gradient-boosted trees stay ahead of the ChemBERTa MLP at every difficulty level
— the leaderboard order is stable. On **`Clearance_Hepatocyte_AZ`** (regression)
it is not: the trees lead on the scaffold split and easier, but degrade steeply
as the split tightens (slope of ρ vs difficulty ≈ −0.85 CatBoost, −1.24 XGBoost)
while the ChemBERTa MLP is almost flat (≈ −0.26, CI spanning 0) and **overtakes
both** on the two strictest cluster splits.

![performance vs split difficulty](results/figures/degradation.png)
![model ranking across splits](results/figures/ranking_stability.png)

## Study design

**Endpoints** (one classification, one regression):

| endpoint | task | metric |
| --- | --- | --- |
| `BBB_Martins` | blood–brain-barrier penetration (binary) | AUROC |
| `Clearance_Hepatocyte_AZ` | hepatocyte clearance (real-valued) | Spearman ρ |

**Split sweep** — two independent difficulty axes, 8 splits, 5 seeds each:

| axis | splits (easy → hard) | construction |
| --- | --- | --- |
| structural distance | `random`, `cluster_0.8`, `scaffold`, `cluster_0.6`, `cluster_0.4` | Butina clustering of ECFP4 at a Tanimoto cutoff (whole clusters kept together; lower cutoff → larger gap) + TDC's Bemis–Murcko scaffold split |
| physicochemical extrapolation | `property_0.6`, `property_0.4`, `property_0.25` | test drawn from the most property-outlying `tail` fraction in a standardised 8-descriptor space (MW, cLogP, TPSA, HBD, HBA, RotB, FractionCSP3, aromatic rings); smaller tail → deeper into the extremes |

The property axis is deliberately **not** fingerprint-based, so it checks that
any ranking instability is not an artefact of the Tanimoto metric. Difficulty is
still quantified for every split as **`1 − median`** of each test molecule's
nearest-neighbour Tanimoto similarity to the training set, and increases
monotonically along both sweeps on both endpoints.

**Models** (feature vector → prediction, unified interface):

| family | models | input features |
| --- | --- | --- |
| boosted trees | CatBoost, XGBoost, LightGBM | ECFP4 (1024 bit) + ~210 RDKit descriptors |
| classic QSAR | Random Forest, SVM (RBF), k-NN, linear (logistic / ridge) | same, standardised for SVM / k-NN / linear |
| chemical language model | ChemBERTa embeddings + 2-layer MLP | frozen `DeepChem/ChemBERTa-77M-MLM` mean-pooled embeddings |

Hyperparameters are fixed at light defaults (no per-split tuning), so the sweep
measures ranking stability rather than tuning effort. A tabular-foundation-model
baseline (TabPFN) was planned but dropped: CPU inference on the target hardware
is minutes per fold, prohibitive at the full grid scale.

**Analysis:** per-split model rankings; degradation curves (performance vs split
difficulty); Spearman rank correlation between the leaderboard (scaffold) order
and every other split's order, with bootstrap 95% CIs over seeds; a robustness
coefficient (slope of performance vs difficulty) per model.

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
│   ├── raw/               # datasets as downloaded from TDC
│   └── processed/         # deduplicated splits + cached features
├── src/
│   ├── data_loading.py    # TDC retrieval + canonical-SMILES deduplication
│   ├── splits.py          # the four split strategies + nearest-neighbour similarity
│   ├── build_splits.py    # generate and cache every split + its difficulty profile
│   ├── features.py        # ECFP4 + RDKit descriptors; frozen ChemBERTa embeddings
│   ├── build_features.py  # compute both feature matrices once per endpoint and cache them
│   ├── metrics.py         # ROC-AUC / Spearman scoring (primary + secondary)
│   ├── models/            # base + tree_model (CatBoost/XGBoost) + clm_model + registry
│   ├── evaluate.py        # model × split × endpoint × seed → metrics + predictions
│   └── analysis.py        # rankings, degradation curves, rank-correlation CIs
├── experiments/
│   ├── configs/           # experiment settings (YAML)
│   ├── check_splits.py    # validates the generated splits (sizes, coverage, monotonic difficulty)
│   └── check_features.py  # validates the cached features (row alignment, finiteness)
├── tests/                 # pytest correctness suite (see below)
└── results/
    ├── raw_metrics/       # one JSON per model × split × endpoint × seed, + all_metrics.csv
    └── figures/           # degradation curves, ranking-stability plots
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

uv run python -m src.evaluate --smoke          # one grid cell, end-to-end check
uv run python -m src.evaluate                  # full grid -> results/raw_metrics/*.json + all_metrics.csv

uv run python -m src.analysis                  # results/analysis/*.csv + summary.md, results/figures/*.png
```

Feature extraction is CPU-only; ChemBERTa embeddings for both endpoints
(~3,000 molecules total) take a few minutes.

### Tests

```bash
uv run pytest                  # full correctness suite
uv run pytest -m "not slow"    # quick subset (synthetic data only, no artefacts/model needed)
```

`slow` tests cross-check the live extractors against the cached artefacts and
need `build_splits` / `build_features` to have run (they skip cleanly otherwise).

A one-command `make reproduce` (data download → figures) will wrap these as the
remaining stages land.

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
