# admet-split-robustness

**How much of the TDC ADMET leaderboard ranking is an artefact of the split?**

The Therapeutics Data Commons (TDC) ADMET benchmark ranks models on a single,
fixed Bemis–Murcko scaffold split. That split measures generalisation only in a
binary way (same scaffold or not) and draws exactly one train/test boundary.
This project re-evaluates several model families under a *sweep* of splits whose
difficulty varies continuously, and asks how stable the resulting ranking is.

- Background and rationale: [`docs/motivation.md`](docs/motivation.md)
- Target venue: *Journal of Cheminformatics* (benchmark study)
- Compute: **CPU only** — every model is chosen to run without a GPU

## Study design

**Endpoints** (one classification, one regression):

| endpoint | task | metric |
| --- | --- | --- |
| `BBB_Martins` | blood–brain-barrier penetration (binary) | AUROC |
| `Clearance_Hepatocyte_AZ` | hepatocyte clearance (real-valued) | Spearman ρ |

**Split sweep** (easy → hard), 5 seeds each:

| split | construction |
| --- | --- |
| `random` | uniform 70/10/20 — lower bound on difficulty |
| `cluster_0.8` | Butina clustering of ECFP4 at Tanimoto 0.8, whole clusters kept together |
| `scaffold` | TDC's own Bemis–Murcko scaffold split (the leaderboard anchor) |
| `cluster_0.6` | as above, Tanimoto 0.6 |
| `cluster_0.4` | as above, Tanimoto 0.4 — coarsest clusters, largest train/test gap |

Difficulty is quantified per split as **`1 − median`** of each test molecule's
nearest-neighbour Tanimoto similarity to the training set. Measured difficulty
increases monotonically along the sweep on both endpoints
(`random < cluster_0.8 < {scaffold ≈ cluster_0.6} < cluster_0.4`).

**Models** (feature vector → prediction, unified interface):

| model | input features |
| --- | --- |
| CatBoost, XGBoost | ECFP4 + ~200 RDKit descriptors |
| TabPFN | same, no tuning |
| ChemBERTa + MLP | frozen `DeepChem/ChemBERTa-77M-MLM` embeddings |

**Analysis:** per-split model rankings; degradation curves (performance vs split
difficulty); Spearman rank correlation between the leaderboard (scaffold) order
and every other split's order, with bootstrap 95% CIs over seeds; a robustness
coefficient (slope of performance vs difficulty) per model.

## Pipeline

```
data_loading  ──►  build_splits  ──►  build_features  ──►  evaluate  ──►  analysis
   raw TDC          splits +           ECFP4+desc /          metrics +      rankings,
   + dedup          difficulty         ChemBERTa             predictions    curves, CIs
 [implemented]     [implemented]      [implemented]         [ planned ]    [ planned ]
```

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
│   ├── models/            # tree_model, tabpfn_model, clm_model
│   ├── evaluate.py        # model × split × endpoint × seed → metrics + predictions
│   └── analysis.py        # rankings, degradation curves, rank-correlation CIs
├── experiments/
│   ├── configs/           # experiment settings (YAML)
│   ├── check_splits.py    # validates the generated splits (sizes, coverage, monotonic difficulty)
│   └── check_features.py  # validates the cached features (row alignment, finiteness)
└── results/
    ├── raw_metrics/       # one record per model × split × endpoint × seed
    └── figures/           # degradation curves, ranking-stability plots
```

## Reproduce

```bash
uv sync                                        # locked env: Python 3.11, CPU-only torch

uv run python -m src.build_splits              # data/processed/<endpoint>/{splits,nn_sim}/, split_difficulty.csv
uv run python -m experiments.check_splits      # sanity checks on the above

uv run python -m src.build_features            # data/processed/<endpoint>/features/{fingerprint_descriptors,chemberta}.npy
uv run python -m experiments.check_features    # sanity checks on the above
```

Feature extraction is CPU-only; ChemBERTa embeddings for both endpoints
(~3,000 molecules total) take a few minutes.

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
