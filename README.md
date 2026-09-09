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

*(10 models, 8 splits, 5 seeds, 2 endpoints — draft; full numbers in
[`docs/results.md`](docs/results.md) and [`results/analysis/`](results/analysis/summary.md))*

The ranking is far less stable for the regression endpoint than the
classification one, and the instability appears on the **non-Tanimoto** property
split axis too. But the two axes are not interchangeable: at matched difficulty,
*which* axis is used changes the outcome — a lot for classification, less for
regression. **TabPFN**, the modern tabular-foundation-model comparator (run on
PCA-compressed fingerprints and, separately, on ChemBERTa embeddings), never
tops a single split on either endpoint.

- **`BBB_Martins`** (classification): tree ensembles (Random Forest best on 7/8
  splits) hold ranks 1–4 across the sweep — *except* the most extreme
  property-extrapolation split, where the model order vs scaffold drops to
  ρ = 0.48 and ChemBERTa + MLP takes first. The two hardest splits of each axis
  agree on model order with only ρ = 0.50, and most models degrade 2–3× faster
  along the structural axis than the property axis at matched difficulty. Both
  TabPFN variants track the tree ensembles (robustness slope −0.34 / −0.39) — the
  ChemBERTa representation does not help here.
- **`Clearance_Hepatocyte_AZ`** (regression): the rank-1 model migrates
  CatBoost → Random Forest → ChemBERTa + MLP as the split hardens (both axes).
  Boosted trees degrade steeply (slope of ρ vs difficulty −0.9 to −1.2);
  ChemBERTa + MLP is near-flat overall (−0.35) — though that flatness is
  concentrated on the structural axis (−0.23 vs −0.63 on property alone).
  Fingerprint-`tabpfn` is mid-pack (−0.66) and collapses on the hard splits like
  the trees, but `tabpfn_chemberta` — TabPFN on the same ChemBERTa embeddings —
  has the *flattest* slope of all ten models (−0.20) and matches ChemBERTa + MLP
  on the hardest splits, the one place the [9] "good representation" condition
  reproduces. The two hardest splits of each axis agree on model order with
  ρ = 0.82, so the "harder splits favour ChemBERTa + MLP" headline is fairly
  axis-independent even though the per-model robustness numbers are not.

![performance vs split difficulty](results/figures/degradation.png)
![model rank per split](results/figures/ranking_stability.png)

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
| tree ensembles | CatBoost, XGBoost, LightGBM, Random Forest | ECFP4 (1024 bit) + ~210 RDKit descriptors |
| kernel / instance / linear | SVM (RBF), k-NN, linear (logistic / ridge) | same, standardised |
| chemical language model | ChemBERTa embeddings + 2-layer MLP | frozen `DeepChem/ChemBERTa-77M-MLM` mean-pooled embeddings |
| tabular foundation model | TabPFN — `tabpfn` (CPU-trimmed: PCA-100, 1000-row context, 1 estimator) and `tabpfn_chemberta` | `tabpfn`: ECFP4 + descriptors; `tabpfn_chemberta`: frozen ChemBERTa embeddings (no PCA) |

Hyperparameters are fixed at light defaults (no per-split tuning), so the sweep
measures ranking stability rather than tuning effort. The two TabPFN variants are
run separately (`uv sync --extra tabpfn && make tabpfn`) because one fold is
≈ 136–200 s on the 4-core CPU here (each 80-cell sub-grid took ≈ 3.7 h); the
committed results and figures include both. A graph neural network is left for a
follow-up (same constraint). Rationale and citations for the model choices:
[`docs/related-work.md`](docs/related-work.md).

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
│   ├── models/            # base + tree_model, sklearn_model, clm_model, tabpfn_model + registry
│   ├── evaluate.py        # model × split × endpoint × seed → metrics + predictions
│   └── analysis.py        # rankings, degradation curves, rank-correlation CIs, robustness slopes
├── experiments/
│   ├── configs/           # experiment settings (YAML)
│   ├── check_splits.py    # validates the generated splits (sizes, coverage, monotonic difficulty)
│   ├── check_features.py  # validates the cached features (row alignment, finiteness)
│   └── run_tabpfn.py      # runs the optional TabPFN cells
├── tests/                 # pytest correctness suite (see below)
├── docs/                  # motivation, related work, study design, results, references
├── paper/                 # Journal of Cheminformatics manuscript (BMC LaTeX) + submission guide
└── results/
    ├── raw_metrics/       # one JSON per model × split × endpoint × seed, + all_metrics.csv
    ├── analysis/          # rankings, rank correlation, dominance, robustness slopes, summary.md
    └── figures/           # degradation.png, ranking_stability.png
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
(~3,000 molecules total) take a few minutes. The full grid is ~30 min on a
4-core CPU (CatBoost cells dominate).

Optional TabPFN cells (not in the default grid):

```bash
uv sync --extra tabpfn
uv run python -m experiments.run_tabpfn        # writes into results/raw_metrics/; re-run src.analysis after
```

### Tests

```bash
uv run pytest                  # full correctness suite
uv run pytest -m "not slow"    # quick subset (synthetic data only, no artefacts/model needed)
```

`slow` tests cross-check the live extractors against the cached artefacts and
need `build_splits` / `build_features` to have run (they skip cleanly otherwise).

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
