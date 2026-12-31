"""Turn the raw grid metrics into the study's tables and figures.

    python -m src.analysis

Reads ``results/raw_metrics/all_metrics.csv`` (written by ``evaluate.py``) and the
per-endpoint ``data/processed/<endpoint>/split_difficulty.csv`` (written by
``build_splits.py``), and writes to ``results/``:

    analysis/rankings.csv                  mean score + rank per endpoint x method x model
    analysis/rank_correlation.csv          method x method Spearman rank-corr (+ vs scaffold, bootstrap CI)
    analysis/pairwise_dominance.csv        P(model A > model B) per method, vs the scaffold order
    analysis/robustness_slopes.csv         slope of score vs split difficulty per model (+ bootstrap CI)
    analysis/axis_robustness_slopes.csv    the same slope, computed separately within each split axis
    analysis/axis_matched_comparison.csv   per-axis score at 3 matched-difficulty rungs, all pairwise diffs (+ bootstrap CI)
    analysis/axis_interaction_test.csv     mixed-effects difficulty x axis interaction (per endpoint + pooled)
    analysis/lead_change_test.csv          largest rank-1 lead change per endpoint, paired seed bootstrap
    analysis/rank_reliability.csv          split-to-split vs seed-to-seed rank correlation at the 3 hardest rungs
    analysis/endpoint_pattern.csv          one row per endpoint: instability metrics vs endpoint descriptors
    analysis/summary.md                    headline numbers
    figures/degradation.pdf                score vs split difficulty, one line per model
    figures/ranking_stability_{1,2}.pdf    model rank vs split (random, then grouped by axis),
                                            four endpoints each (see _ranking_stability_half)
    figures/axis_comparison.pdf            the three axes at matched difficulty, per family,
                                            all eight endpoints in one composite file
    figures/axis_diagram.pdf               schematic of how each axis assigns train/val/test

Each figure is written as a vector PDF (used by the manuscript) plus a PNG of the
same name (preview for the README).

Both endpoint metrics are "higher is better" (ROC-AUC, Spearman), so rank 1 = best.
With only three models the rank-correlation takes coarse values; the pairwise
dominance table is the finer-grained view.

The split sweep has three axes (structural-distance, physicochemical-extrapolation,
chemical-space-extrapolation). ``axis_robustness_slopes`` and
``axis_matched_comparison`` ask directly whether *which axis* a given
difficulty is reached along changes the measured accuracy, holding difficulty
level roughly fixed.
"""

from __future__ import annotations

import itertools
import warnings
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

# The multi-panel figures below are shrunk to the journal's narrow single-column
# \textwidth (127mm) on the printed page, so default (~10pt) rcParams sizes
# become illegible. Panels are also capped at 2 per row (see `_panel_grid`) to
# keep the shrink factor moderate. These sizes are chosen so that, combined
# with that narrower grid, printed text lands at roughly 7-9pt.
plt.rcParams.update({
    # Pinned (it is matplotlib's own default, and ships with it) so a user- or
    # machine-level matplotlibrc cannot change the published figures' font.
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans"],
    # Embed fonts as TrueType, not matplotlib's default Type 3, which
    # publishers' PDF checks commonly reject.
    "pdf.fonttype": 42,
    "font.size": 17,
    "axes.titlesize": 20,
    "axes.labelsize": 17,
    "xtick.labelsize": 16,
    "ytick.labelsize": 16,
    "legend.fontsize": 16,
})

from src.data_loading import ENDPOINTS

ROOT = Path(__file__).resolve().parents[1]
RAW_METRICS = ROOT / "results" / "raw_metrics" / "all_metrics.csv"
PROCESSED = ROOT / "data" / "processed"
ANALYSIS_DIR = ROOT / "results" / "analysis"
FIG_DIR = ROOT / "results" / "figures"

REFERENCE = "scaffold"  # the current TDC leaderboard split
METHOD_ORDER = [
    "random", "cluster_0.8", "property_0.6", "chemspace_0.6", "scaffold",
    "cluster_0.6", "property_0.4", "chemspace_0.4",
    "cluster_0.4", "property_0.25", "chemspace_0.25",
]
# A second, axis-grouped ordering used only for the rank-stability figure:
# random, then each axis's splits together in the order Methods introduces
# them (structural-distance incl.\ scaffold, then physicochemical, then
# chemical-space), rather than METHOD_ORDER's per-rung interleaving or a
# per-endpoint measured-difficulty sort. A fixed, shared column order (same
# splits in the same place in every panel) plus grouping by axis is the point
# of that figure -- a per-panel difficulty sort put "random" in a different
# column on every panel and made the three axes unreadable as three axes.
_FIGURE_METHOD_ORDER = [
    "random",
    "cluster_0.8", "cluster_0.6", "cluster_0.4", "scaffold",
    "property_0.6", "property_0.4", "property_0.25",
    "chemspace_0.6", "chemspace_0.4", "chemspace_0.25",
]
# (group label, column count) for the vertical dividers/labels in that figure,
# consumed in _FIGURE_METHOD_ORDER order after "random".
_FIGURE_METHOD_GROUPS = [("structure", 4), ("property", 3), ("chemspace", 3)]
# Cosmetic relabelling only: the structural-distance axis's splits are named
# "cluster_*" internally after the Butina clustering mechanism that builds
# them (unchanged in the data/code, to avoid touching already-computed
# results), but the paper calls this the "structural-distance axis"
# throughout, so displayed labels use "structure_*" instead.
_METHOD_DISPLAY = {"cluster_0.8": "structure_0.8", "cluster_0.6": "structure_0.6",
                    "cluster_0.4": "structure_0.4"}
# Bootstrap resamples for the CIs. The underlying precision is set by the 5
# seeds, not by the resample count, so 2000 is plenty and keeps `make reproduce`
# to well under a minute for this step.
N_BOOT = 2_000

# The journal's printed-figure box (BMC "Preparing figures"): a full-page-width
# figure is at most 170 mm wide, and 225 mm is the limit for the figure *and its
# legend* together, so the artwork itself is held to MAX_FIG_H_MM below. Every
# figure here is drawn large and then scaled to the page width, so the rule that
# actually binds is on the ratio: scaled to 170 mm wide, the height must still
# fit. `_save_figure` checks each figure against this box and against the 8 pt
# minimum label size at final print size, and `tests/test_analysis.py` checks the
# committed PDFs the same way, so a layout change cannot silently break either.
MAX_FIG_W_MM = 170.0
MAX_FIG_H_MM = 195.0
MIN_PRINT_PT = 8.0
MM_PER_IN = 25.4

# Models group into three families; figures colour by family (three validated
# categorical slots) and separate members within a family by line style.
# Random forest sits with the tree ensembles -- the study's question is whether
# tree-based models keep their lead, and RF is a tree ensemble.
MODEL_FAMILY = {
    "catboost": "tree ensembles", "xgboost": "tree ensembles",
    "lightgbm": "tree ensembles", "random_forest": "tree ensembles",
    "catboost_tuned": "tree ensembles",             # scaffold-tuned CatBoost baseline
    "svm": "kernel / instance / linear", "knn": "kernel / instance / linear",
    "linear": "kernel / instance / linear",
    "chemberta_mlp": "ChemBERTa + MLP",
    "tabpfn": "tabular foundation model",           # on fingerprints (opt-in)
    "tabpfn_chemberta": "tabular foundation model",  # on ChemBERTa embeddings (opt-in)
}

# The headline grid is these 9 models on all 8 endpoints. The two TabPFN
# variants are an opt-in add-on run on the 2 anchor endpoints only, so they are
# excluded from the cross-endpoint tables (which need one model set) and handled
# by `tabpfn_addendum`.
OPTIONAL_MODELS = ("tabpfn", "tabpfn_chemberta")
CORE_MODELS = [m for m in MODEL_FAMILY if m not in OPTIONAL_MODELS]
FAMILY_COLOR = {
    "tree ensembles": "#2a78d6",
    "kernel / instance / linear": "#eb6834",
    "ChemBERTa + MLP": "#1baf7a",
    "tabular foundation model": "#eda100",
}
_MEMBER_STYLE = ["-", "--", ":", "-."]

# The three split axes, restricted to their parametrised sweep (random is the
# shared zero-difficulty anchor for all three; `scaffold` is excluded here --
# it is a fixed external reference, not a point on any threshold/tail sweep).
AXIS_STRUCTURAL = ["random", "cluster_0.8", "cluster_0.6", "cluster_0.4"]
AXIS_PROPERTY = ["random", "property_0.6", "property_0.4", "property_0.25"]
AXIS_CHEMSPACE = ["random", "chemspace_0.6", "chemspace_0.4", "chemspace_0.25"]
AXES = {"structural": AXIS_STRUCTURAL, "property": AXIS_PROPERTY, "chemspace": AXIS_CHEMSPACE}

# Rungs matched by construction: cluster_t, property_t' and chemspace_t' were
# chosen so the three axes reach comparable measured difficulty at the same
# rung (see check_splits.py). "mild" is closest to random, "hard" is the
# strictest split.
MATCHED_RUNGS = [
    ("mild", "cluster_0.8", "property_0.6", "chemspace_0.6"),
    ("medium", "cluster_0.6", "property_0.4", "chemspace_0.4"),
    ("hard", "cluster_0.4", "property_0.25", "chemspace_0.25"),
]


# --------------------------------------------------------------------------- #
# load + merge
# --------------------------------------------------------------------------- #
def load_merged() -> pd.DataFrame:
    if not RAW_METRICS.exists():
        raise FileNotFoundError(f"{RAW_METRICS} missing; run `python -m src.evaluate`")
    m = pd.read_csv(RAW_METRICS)

    diff = pd.concat(
        [
            pd.read_csv(PROCESSED / ep / "split_difficulty.csv")[
                ["endpoint", "method", "seed", "difficulty", "nn_sim_median"]
            ]
            for ep in ENDPOINTS
            if (PROCESSED / ep / "split_difficulty.csv").exists()
        ],
        ignore_index=True,
    )
    merged = m.merge(diff, on=["endpoint", "method", "seed"], how="left")
    if merged["difficulty"].isna().any():
        missing = merged.loc[merged["difficulty"].isna(), ["endpoint", "method", "seed"]]
        raise RuntimeError(f"no difficulty value for:\n{missing.drop_duplicates()}")
    return merged


# --------------------------------------------------------------------------- #
# rankings
# --------------------------------------------------------------------------- #
def rankings_table(m: pd.DataFrame) -> pd.DataFrame:
    g = (
        m.groupby(["endpoint", "method", "model"])["primary_score"]
        .agg(mean_score="mean", sd_score="std", n_seeds="count")
        .reset_index()
    )
    g["rank"] = (
        g.groupby(["endpoint", "method"])["mean_score"]
        .rank(ascending=False, method="min")
        .astype(int)
    )
    g["method"] = pd.Categorical(g["method"], METHOD_ORDER, ordered=True)
    return g.sort_values(["endpoint", "method", "rank"]).reset_index(drop=True)


def _rank_vector(sub: pd.DataFrame, models: list[str]) -> np.ndarray:
    """Ranks (1 = best) of ``models`` from a frame of model->score rows."""
    score = sub.set_index("model")["primary_score"]
    return pd.Series({mdl: score.get(mdl, np.nan) for mdl in models}).rank(ascending=False).to_numpy()


def rank_correlation(m: pd.DataFrame) -> pd.DataFrame:
    """method x method Spearman rank-correlation of the model ordering, per endpoint,
    computed on seed-averaged scores; plus, for every method vs the scaffold
    reference, a bootstrap 95% CI resampling the seeds."""
    from scipy.stats import spearmanr

    def rho(a, b):
        # a constant rank vector (bootstrap resample with a fixed model order)
        # has undefined correlation; treat "same order every time" as rho = 1.
        if np.ptp(a) == 0 and np.ptp(b) == 0:
            return 1.0 if np.allclose(a, b) else np.nan
        return spearmanr(a, b).statistic

    rows = []
    for ep, mep in m.groupby("endpoint"):
        models = sorted(mep["model"].unique())
        seeds = sorted(mep["seed"].unique())
        avg = mep.groupby(["method", "model"])["primary_score"].mean().reset_index()
        methods = [x for x in METHOD_ORDER if x in set(mep["method"])]

        rank_by_method = {me: _rank_vector(avg[avg["method"] == me], models) for me in methods}
        # per (method, seed) rank vector, for the bootstrap
        rv = {
            (me, s): _rank_vector(mep[(mep.method == me) & (mep.seed == s)], models)
            for me in methods
            for s in seeds
        }

        rng = np.random.default_rng(0)
        for a in methods:
            for b in methods:
                row = {
                    "endpoint": ep,
                    "method_a": a,
                    "method_b": b,
                    "spearman": rho(rank_by_method[a], rank_by_method[b]),
                }
                if b == REFERENCE and a != REFERENCE:
                    vals = []
                    for _ in range(N_BOOT):
                        pick = rng.choice(seeds, size=len(seeds), replace=True)
                        ra = np.mean([rv[(a, s)] for s in pick], axis=0)
                        rb = np.mean([rv[(b, s)] for s in pick], axis=0)
                        vals.append(rho(ra, rb))
                    row["ci_low"] = float(np.nanpercentile(vals, 2.5))
                    row["ci_high"] = float(np.nanpercentile(vals, 97.5))
                rows.append(row)
    return pd.DataFrame(rows)


def pairwise_dominance(m: pd.DataFrame) -> pd.DataFrame:
    """For each model pair, the fraction of seeds where model A outscores model B,
    per method. The 'flip' column flags pairs whose majority order differs from
    the scaffold reference."""
    rows = []
    for ep, mep in m.groupby("endpoint"):
        models = sorted(mep["model"].unique())
        wide = mep.pivot_table("primary_score", ["method", "seed"], "model")
        for i, a in enumerate(models):
            for b in models[i + 1 :]:
                per_method = (wide[a] > wide[b]).groupby("method").mean()
                ref_pref = per_method.get(REFERENCE, np.nan)
                for meth, p in per_method.items():
                    rows.append(
                        {
                            "endpoint": ep,
                            "model_a": a,
                            "model_b": b,
                            "method": meth,
                            "p_a_beats_b": float(p),
                            "flips_vs_scaffold": bool(
                                np.isfinite(ref_pref) and (p >= 0.5) != (ref_pref >= 0.5)
                            ),
                        }
                    )
    out = pd.DataFrame(rows)
    out["method"] = pd.Categorical(out["method"], METHOD_ORDER, ordered=True)
    return out.sort_values(["endpoint", "model_a", "model_b", "method"]).reset_index(drop=True)


def _slope_with_ci(sub: pd.DataFrame, rng: np.random.Generator) -> dict:
    """OLS slope of primary_score vs difficulty on ``sub``, with a bootstrap 95%
    CI resampling its seeds. Shared by ``robustness_slopes`` and
    ``axis_robustness_slopes`` so the two use exactly the same statistic."""
    x, y = sub["difficulty"].to_numpy(), sub["primary_score"].to_numpy()
    slope, intercept = np.polyfit(x, y, 1)
    r = np.corrcoef(x, y)[0, 1]

    seeds = sorted(sub["seed"].unique())
    boot = []
    for _ in range(N_BOOT):
        take = sub[sub["seed"].isin(rng.choice(seeds, len(seeds), replace=True))]
        if take["difficulty"].nunique() > 1:
            boot.append(np.polyfit(take["difficulty"], take["primary_score"], 1)[0])
    return {
        "slope": float(slope),
        "slope_ci_low": float(np.percentile(boot, 2.5)),
        "slope_ci_high": float(np.percentile(boot, 97.5)),
        "r": float(r),
        "score_at_easiest": float(intercept + slope * x.min()),
        "score_at_hardest": float(intercept + slope * x.max()),
    }


def robustness_slopes(m: pd.DataFrame) -> pd.DataFrame:
    """OLS slope of primary_score vs split difficulty per (endpoint, model),
    over all (method, seed) points, with a bootstrap 95% CI (resampling seeds).
    A flatter (less negative) slope = more robust to harder splits."""
    rng = np.random.default_rng(0)
    rows = [
        {"endpoint": ep, "model": model, **_slope_with_ci(sub, rng)}
        for (ep, model), sub in m.groupby(["endpoint", "model"])
    ]
    out = pd.DataFrame(rows)
    out["robustness_rank"] = (
        out.groupby("endpoint")["slope"].rank(ascending=False, method="min").astype(int)
    )
    return out.sort_values(["endpoint", "robustness_rank"]).reset_index(drop=True)


def axis_robustness_slopes(m: pd.DataFrame) -> pd.DataFrame:
    """The same slope as ``robustness_slopes``, computed separately within each
    split axis (``AXES``, all three anchored at ``random``). Answers directly:
    does a model degrade at a different *rate* depending on which axis its
    difficulty comes from?"""
    rng = np.random.default_rng(0)
    rows = []
    for (ep, model), sub_all in m.groupby(["endpoint", "model"]):
        for axis, methods in AXES.items():
            sub = sub_all[sub_all["method"].isin(methods)]
            rows.append({"endpoint": ep, "model": model, "axis": axis, **_slope_with_ci(sub, rng)})
    out = pd.DataFrame(rows)

    diffs = out.pivot(index=["endpoint", "model"], columns="axis", values="slope")

    diff_cols = []
    for a, b in itertools.combinations(AXES, 2):
        col = f"slope_diff_{a}_minus_{b}"
        diffs[col] = diffs[a] - diffs[b]
        diff_cols.append(col)
    out = out.merge(diffs[diff_cols].reset_index(), on=["endpoint", "model"])
    return out.sort_values(["endpoint", "model", "axis"]).reset_index(drop=True)


def axis_matched_comparison(m: pd.DataFrame) -> pd.DataFrame:
    """At three difficulty rungs matched by construction (``MATCHED_RUNGS``),
    compare the three axes directly: mean score at each axis, plus every
    pairwise difference (with a seed-bootstrap 95% CI), per model. This is the
    most direct test of whether accuracy depends on *which* split axis is
    used, independent of difficulty level."""

    rng = np.random.default_rng(0)
    axis_names = ["structural", "property", "chemspace"]
    rows = []
    for ep, mep in m.groupby("endpoint"):
        for model, msub in mep.groupby("model"):
            for rung, meth_struct, meth_prop, meth_chem in MATCHED_RUNGS:
                methods = dict(zip(axis_names, (meth_struct, meth_prop, meth_chem)))
                series = {
                    axis: msub[msub.method == meth].set_index("seed")["primary_score"]
                    for axis, meth in methods.items()
                }
                row = {
                    "endpoint": ep, "model": model,
                    "family": MODEL_FAMILY.get(model, "?"), "rung": rung,
                }
                for axis, meth in methods.items():
                    row[f"difficulty_{axis}"] = float(
                        mep.loc[mep.method == meth, "difficulty"].mean()
                    )
                    row[f"score_{axis}"] = float(series[axis].mean())

                sig_any = False
                for a, b in itertools.combinations(axis_names, 2):
                    seeds = sorted(set(series[a].index) & set(series[b].index))
                    boot = []
                    for _ in range(N_BOOT):
                        pick = rng.choice(seeds, size=len(seeds), replace=True)
                        boot.append(series[a].loc[pick].mean() - series[b].loc[pick].mean())
                    lo, hi = float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))
                    sig = (lo > 0) or (hi < 0)
                    sig_any = sig_any or sig
                    row[f"diff_{a}_minus_{b}"] = float(series[a].mean() - series[b].mean())
                    row[f"diff_{a}_minus_{b}_ci_low"] = lo
                    row[f"diff_{a}_minus_{b}_ci_high"] = hi
                    row[f"significant_{a}_minus_{b}"] = sig
                row["significant"] = sig_any  # any of the 3 pairwise contrasts is significant
                rows.append(row)
    out = pd.DataFrame(rows)
    out["rung"] = pd.Categorical(out["rung"], ["mild", "medium", "hard"], ordered=True)
    return out.sort_values(["endpoint", "rung", "model"]).reset_index(drop=True)


# --------------------------------------------------------------------------- #
# interaction test: is "the axis matters" statistically real, not just descriptive?
# --------------------------------------------------------------------------- #
def _interaction_frame(m: pd.DataFrame) -> pd.DataFrame:
    """Long frame for the mixed model: the 9 parametrised threshold/tail splits
    (3 per axis), labelled by axis, with difficulty centred per endpoint and
    score z-scored per endpoint so endpoints can be pooled on one scale.
    ``random`` is dropped -- it is the shared anchor of all three axes and
    cannot be attributed to one, and keeping it would double-count. ``axis`` is
    categorical with ``property`` as the reference level (arbitrary but fixed,
    for readable coefficients), so patsy emits ``axis[T.structural]`` and
    ``axis[T.chemspace]`` dummies."""
    methods_by_axis = {axis: [x for x in ms if x != "random"] for axis, ms in AXES.items()}
    all_methods = [x for ms in methods_by_axis.values() for x in ms]
    d = m[m["method"].isin(all_methods)].copy()
    axis_of = {x: axis for axis, ms in methods_by_axis.items() for x in ms}
    d["axis"] = pd.Categorical(
        d["method"].map(axis_of), categories=["property", "structural", "chemspace"]
    )
    d["score_z"] = d.groupby("endpoint")["primary_score"].transform(
        lambda s: (s - s.mean()) / s.std(ddof=0)
    )
    d["difficulty_c"] = d.groupby("endpoint")["difficulty"].transform(lambda s: s - s.mean())
    d["seed"] = d["seed"].astype(str)
    return d


def _fit_interaction(df: pd.DataFrame, response: str) -> dict:
    """Fit ``response ~ difficulty_c * axis`` as a mixed model.

    The primary test is an omnibus likelihood-ratio test of the whole
    ``difficulty_c:axis`` interaction block (ML fit, full model
    ``difficulty_c * axis`` vs reduced ``difficulty_c + axis``, same
    random-effects structure in both): does the score-vs-difficulty slope
    depend on axis identity *at all*? This generalises to any number of axes
    (df = n_axes - 1) rather than hard-coding one pairwise contrast. The
    individual ``difficulty_c:axis[T.*]`` coefficients (REML fit of the full
    model) are also kept as descriptive detail on which axis differs from the
    ``property`` reference, and in which direction.

    Tries the richer random-effects structure first (per-model random intercept
    + slope, per-seed variance component); if that does not converge, falls back
    to a per-model random intercept only. Records which structure was used.
    Never raises -- problems are reported, not thrown."""
    import statsmodels.formula.api as smf
    from scipy.stats import chi2

    out = {"response": response, "n_obs": int(len(df)), "n_models": int(df["model"].nunique())}
    full_f = f"{response} ~ difficulty_c * axis"
    reduced_f = f"{response} ~ difficulty_c + axis"
    specs = [
        ("model RE: intercept+slope, seed VC",
         dict(groups=df["model"], re_formula="~difficulty_c", vc_formula={"seed": "0 + C(seed)"})),
        ("model RE: intercept only",
         dict(groups=df["model"])),
    ]
    for label, kw in specs:
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                full_ml = smf.mixedlm(full_f, df, **kw).fit(method=["lbfgs"], maxiter=200, reml=False)
                reduced_ml = smf.mixedlm(reduced_f, df, **kw).fit(method=["lbfgs"], maxiter=200, reml=False)
        except Exception as exc:  # noqa: BLE001
            out["error"] = f"{type(exc).__name__}: {exc}"
            continue
        out["re_structure"] = label
        out["converged"] = bool(full_ml.converged and reduced_ml.converged)

        interaction_terms = [t for t in full_ml.params.index if t.startswith("difficulty_c:axis")]
        df_lrt = len(interaction_terms)
        # Accept the LRT once both log-likelihoods are finite, regardless of
        # the optimizer's own (often overly conservative) convergence flag --
        # a near-perfect fit can leave `.converged` False while `.llf` is a
        # perfectly good number. Guard against the opposite failure too: a
        # degenerate near-zero residual variance can blow `.llf` up to +-inf,
        # which must not silently propagate as `inf - inf = nan`.
        llf_ok = bool(df_lrt) and np.isfinite(full_ml.llf) and np.isfinite(reduced_ml.llf)
        if llf_ok:
            stat = max(2.0 * (full_ml.llf - reduced_ml.llf), 0.0)
            out["lrt_stat"] = float(stat)
            out["lrt_df"] = int(df_lrt)
            out["lrt_p"] = float(chi2.sf(stat, df_lrt))

        # Descriptive per-contrast coefficients, from a REML fit (point
        # estimates/SEs are the conventional choice for reporting, even though
        # the LRT above uses ML for validity).
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                full_reml = smf.mixedlm(full_f, df, **kw).fit(method=["lbfgs"], maxiter=200)
            out["terms"] = {
                term: {
                    "coef": float(full_reml.params[term]),
                    "se": float(full_reml.bse[term]),
                    "z": float(full_reml.tvalues[term]),
                    "p": float(full_reml.pvalues[term]),
                }
                for term in interaction_terms
            }
        except Exception:  # noqa: BLE001
            out["terms"] = {}

        if llf_ok:
            return out
    return out


def axis_interaction_test(m: pd.DataFrame) -> pd.DataFrame:
    """Mixed-effects test of the paper's central claim that *which axis* produces
    a split's difficulty changes model accuracy, not just the difficulty level.

    For each endpoint (and pooled, on the per-endpoint z-scored response) we
    fit ``score ~ difficulty * axis`` (axis: structural / property /
    chemspace) with random per-model intercept+slope and a per-seed variance
    component. One ``row_type="omnibus"`` row per (scope, endpoint) carries the
    joint likelihood-ratio test of the difficulty:axis interaction (the
    headline "does axis matter" claim); ``row_type="coefficient"`` rows carry
    the individual axis-vs-property contrasts as descriptive detail."""
    d = _interaction_frame(m)
    fits = []
    for ep, dep in d.groupby("endpoint"):
        fits.append(("endpoint", ep, _fit_interaction(dep, "primary_score")))
    fits.append(("pooled", "pooled (z-scored)", _fit_interaction(d, "score_z")))

    rows = []
    for scope, label, res in fits:
        base = {
            "scope": scope,
            "endpoint": label,
            "response": res["response"],
            "n_obs": res["n_obs"],
            "n_models": res["n_models"],
            "converged": res.get("converged", False),
            "re_structure": res.get("re_structure", ""),
            "error": res.get("error", ""),
        }
        omnibus = dict(base, row_type="omnibus", term="difficulty_c:axis (joint)")
        if "lrt_p" in res:
            omnibus.update(
                lrt_stat=res["lrt_stat"], lrt_df=res["lrt_df"], p=res["lrt_p"],
                significant=bool(res["lrt_p"] < 0.05),
            )
        rows.append(omnibus)
        for term, val in res.get("terms", {}).items():
            r = dict(base, row_type="coefficient", term=term, **val)
            r["significant"] = bool(val["p"] < 0.05)
            rows.append(r)
    out = pd.DataFrame(rows)

    # Multiple-testing correction (Benjamini-Hochberg) across the 8 per-endpoint
    # omnibus difficulty:axis tests -- the headline claim is "significant for
    # N/8 endpoints", so that family of 8 is what needs correcting, not the
    # pooled confirmatory test or the descriptive per-contrast coefficients
    # alongside it.
    mask = (out["scope"] == "endpoint") & (out["row_type"] == "omnibus") & out["p"].notna()
    out["p_fdr_bh"] = np.nan
    out["significant_fdr_bh"] = False
    if mask.sum():
        from statsmodels.stats.multitest import multipletests

        rej, p_adj, _, _ = multipletests(out.loc[mask, "p"], alpha=0.05, method="fdr_bh")
        out.loc[mask, "p_fdr_bh"] = p_adj
        out.loc[mask, "significant_fdr_bh"] = rej
    return out


# --------------------------------------------------------------------------- #
# is the ranking change bigger than seed noise?
# --------------------------------------------------------------------------- #
# The three hardest rungs, one per axis, fixed in advance so that
# ``rank_reliability`` tests a pre-specified split rather than the split whose
# reshuffle happens to be largest.
HARD_RUNGS = ["cluster_0.4", "property_0.25", "chemspace_0.25"]


def lead_change_test(m: pd.DataFrame) -> pd.DataFrame:
    """Per endpoint, the largest observed rank-1 lead change, with a paired
    seed bootstrap.

    The scaffold-split winner is compared against the model that takes rank 1
    on the split where it leads the scaffold winner by the widest margin. Both
    models see the same train/test partition at each seed, so the per-seed
    score difference is paired; the bootstrap resamples the five seeds.

    ``p_lead_change`` is the fraction of resamples in which the challenger is
    still ahead on that split, and ``p_joint`` the fraction in which the
    scaffold order *and* the reversed order both hold in the same resample.
    The table is selected on the observed margin, so these are descriptive
    measures of how firmly a single reversal sits above seed noise, not
    multiplicity-corrected tests; ``rank_reliability`` carries the
    pre-specified test."""
    rows = []
    for ep, mep in m.groupby("endpoint"):
        seeds = sorted(mep["seed"].unique())
        wide = mep.pivot_table("primary_score", ["method", "seed"], "model")
        avg = wide.groupby("method", observed=True).mean()
        methods = [x for x in METHOD_ORDER if x in avg.index]
        winner = avg.loc[REFERENCE].idxmax()

        best = None
        for meth in methods:
            if meth == REFERENCE:
                continue
            challenger = avg.loc[meth].idxmax()
            if challenger == winner:
                continue
            margin = avg.loc[meth, challenger] - avg.loc[meth, winner]
            if best is None or margin > best[2]:
                best = (meth, challenger, margin)
        if best is None:
            rows.append({"endpoint": ep, "scaffold_winner": winner, "method": None})
            continue

        meth, challenger, _ = best
        d_split = (wide[challenger] - wide[winner]).loc[meth].to_numpy()
        d_ref = (wide[challenger] - wide[winner]).loc[REFERENCE].to_numpy()
        rng = np.random.default_rng(0)
        pick = rng.integers(0, len(seeds), size=(N_BOOT, len(seeds)))
        bs_split, bs_ref = d_split[pick].mean(axis=1), d_ref[pick].mean(axis=1)
        rows.append({
            "endpoint": ep,
            "scaffold_winner": winner,
            "method": meth,
            "challenger": challenger,
            "scaffold_margin": float(-d_ref.mean()),
            "split_margin": float(d_split.mean()),
            "split_margin_sd": float(d_split.std(ddof=1)),
            "ci_low": float(np.percentile(bs_split, 2.5)),
            "ci_high": float(np.percentile(bs_split, 97.5)),
            "p_lead_change": float((bs_split > 0).mean()),
            "p_joint": float(((bs_split > 0) & (bs_ref < 0)).mean()),
        })
    return pd.DataFrame(rows)


def _spearman_rows(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Row-wise Spearman correlation of two stacks of score vectors."""
    ra = np.argsort(np.argsort(a, axis=-1), axis=-1).astype(float)
    rb = np.argsort(np.argsort(b, axis=-1), axis=-1).astype(float)
    ca = ra - ra.mean(-1, keepdims=True)
    cb = rb - rb.mean(-1, keepdims=True)
    return (ca * cb).sum(-1) / np.sqrt((ca * ca).sum(-1) * (cb * cb).sum(-1))


def rank_reliability(m: pd.DataFrame) -> pd.DataFrame:
    """Does a hard split reshuffle the ranking by more than seed noise does?

    Seed noise alone already moves the ranking, so a cross-split rank
    correlation below 1 is not by itself evidence that the split changed
    anything. We therefore measure both quantities the same way, from disjoint
    seed subsets. Splitting the five seeds into a 2-seed and a 3-seed subset
    (all ten partitions), ``rho_within`` is the mean Spearman correlation
    between the two scaffold-split rankings estimated from the two subsets ---
    the reliability ceiling under seed noise --- and ``rho_cross`` the same
    correlation between the scaffold ranking from one subset and the hard
    split's ranking from the other. ``delta`` is the gap between them.

    Each (split, seed) score vector is centred and scaled to unit standard
    deviation across models first, so that the difficulty drop and the wider
    score spread of a hard split, neither of which changes a ranking, do not
    enter the comparison. Under the null that the split leaves the model
    ordering unchanged, the two splits' scaled vectors are then exchangeable
    within a seed, so the reference distribution of ``delta`` is obtained by
    swapping the two splits' vectors for a subset of seeds. With five seeds
    there are only ``2**5 = 32`` such assignments, so the test enumerates all
    of them and ``p_perm`` is exact; the smallest attainable p-value is
    ``1/32 = 0.031``."""
    rows = []
    for ep, mep in m.groupby("endpoint"):
        models = sorted(mep["model"].unique())
        seeds = sorted(mep["seed"].unique())
        wide = mep.pivot_table("primary_score", ["method", "seed"], "model")[models]

        def scaled(meth: str) -> np.ndarray:
            a = wide.loc[meth].loc[seeds].to_numpy()
            return (a - a.mean(1, keepdims=True)) / a.std(1, ddof=1, keepdims=True)

        parts = [
            ([seeds.index(s) for s in c], [seeds.index(s) for s in seeds if s not in c])
            for c in itertools.combinations(seeds, 2)
        ]
        ref = scaled(REFERENCE)

        def both(a_mat: np.ndarray, b_mat: np.ndarray) -> tuple[float, float]:
            lo = np.stack([a_mat[lo_i].mean(0) for lo_i, _ in parts])
            hi = np.stack([a_mat[hi_i].mean(0) for _, hi_i in parts])
            b_lo = np.stack([b_mat[lo_i].mean(0) for lo_i, _ in parts])
            b_hi = np.stack([b_mat[hi_i].mean(0) for _, hi_i in parts])
            within = float(_spearman_rows(lo, hi).mean())
            cross = float(
                0.5 * (_spearman_rows(lo, b_hi).mean() + _spearman_rows(hi, b_lo).mean())
            )
            return within, cross

        for rung in HARD_RUNGS:
            if rung not in set(wide.index.get_level_values("method")):
                continue
            hard = scaled(rung)
            within, cross = both(ref, hard)
            delta = within - cross
            n_assign = 2 ** len(seeds)
            hits = 0
            for bits in range(n_assign):
                swap = np.array(
                    [[(bits >> i) & 1] for i in range(len(seeds))], dtype=bool
                )
                w_p, c_p = both(np.where(swap, hard, ref), np.where(swap, ref, hard))
                hits += (w_p - c_p) >= delta
            rows.append({
                "endpoint": ep,
                "method": rung,
                "n_models": len(models),
                "n_seeds": len(seeds),
                "rho_within": within,
                "rho_cross": cross,
                "delta": delta,
                "p_perm": hits / n_assign,
                "p_floor": 1.0 / n_assign,
            })
    out = pd.DataFrame(rows)
    out["method"] = pd.Categorical(out["method"], METHOD_ORDER, ordered=True)
    return out.sort_values(["endpoint", "method"]).reset_index(drop=True)


# --------------------------------------------------------------------------- #
# figures
# --------------------------------------------------------------------------- #
def _style_axis(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(True, color="0.9", linewidth=0.6)
    ax.set_axisbelow(True)


def _save_figure(fig, stem: str, png_dpi: int = 150) -> Path:
    """Write ``<stem>.pdf`` (the manuscript / submission version) and
    ``<stem>.png`` (a preview for the README) and return the PDF path.

    The PDF is vector, so it meets the journal's >= 600 dpi line-art rule at any
    print size. ``dpi=600`` there only affects the heatmap cells, the one raster
    element. ``CreationDate`` is dropped so that re-runs give identical files."""
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    out = FIG_DIR / f"{stem}.pdf"
    fig.savefig(out, dpi=600, bbox_inches="tight", metadata={"CreationDate": None})
    fig.savefig(FIG_DIR / f"{stem}.png", dpi=png_dpi, bbox_inches="tight")
    w_mm, h_mm, min_pt = _print_geometry(fig)
    if h_mm > MAX_FIG_H_MM or min_pt < MIN_PRINT_PT:
        warnings.warn(
            f"{stem}: scaled to {MAX_FIG_W_MM:.0f} mm wide it prints "
            f"{w_mm:.0f} x {h_mm:.0f} mm with its smallest label at "
            f"{min_pt:.1f} pt (limits: height <= {MAX_FIG_H_MM:.0f} mm, "
            f"label >= {MIN_PRINT_PT:.0f} pt)",
            stacklevel=2,
        )
    plt.close(fig)
    return out


def _print_geometry(fig) -> tuple[float, float, float]:
    """``(width_mm, height_mm, smallest_label_pt)`` for ``fig`` once scaled to
    the journal's full page width.

    The saved file is the figure's tight bounding box, not ``figsize``, so the
    measurement is taken from that box. Scaling to 170 mm shrinks every label by
    the same factor, so the smallest printed label is the smallest nominal font
    size in the figure times that factor."""
    bbox = fig.get_tightbbox(fig.canvas.get_renderer())
    w_mm, h_mm = bbox.width * MM_PER_IN, bbox.height * MM_PER_IN
    scale = MAX_FIG_W_MM / w_mm
    sizes = [
        t.get_fontsize()
        for t in fig.findobj(matplotlib.text.Text)
        if t.get_text().strip() and t.get_visible()
    ]
    return MAX_FIG_W_MM, h_mm * scale, (min(sizes) if sizes else 0.0) * scale


def _member_styles(models: list[str]) -> dict[str, str]:
    style = {}
    for fam in FAMILY_COLOR:
        members = [mm for mm in models if MODEL_FAMILY.get(mm) == fam]
        for i, mm in enumerate(members):
            style[mm] = _MEMBER_STYLE[i % len(_MEMBER_STYLE)]
    return style


def _family_legend(fig, present: set[str] | None = None):
    """Legend swatch per model family; pass ``present`` to drop families with no
    members in the current frame (e.g. the TabPFN family in the 9-model grid)."""
    fams = [f for f in FAMILY_COLOR if present is None or f in present]
    handles = [plt.Line2D([], [], color=FAMILY_COLOR[f], lw=2.5, label=f) for f in fams]
    fig.legend(
        handles=handles, loc="lower center", ncol=len(handles),
        frameon=False, fontsize=17, bbox_to_anchor=(0.5, 0.01),
    )


def _panel_grid(n: int, cell_w: float, cell_h: float, max_cols: int = 2):
    """A subplots grid that wraps to multiple rows for many endpoints. Returns
    ``(fig, axes_flat)`` with unused trailing axes already removed."""
    ncols = min(n, max_cols)
    nrows = -(-n // ncols)  # ceil
    fig, axes = plt.subplots(
        nrows, ncols, figsize=(cell_w * ncols, cell_h * nrows), squeeze=False
    )
    flat = axes.flatten()
    for ax in flat[n:]:
        ax.remove()
    return fig, flat[:n]


def figure_degradation(m: pd.DataFrame) -> Path:
    """Score vs split difficulty, one panel per endpoint. Kept at 2 panels per
    row (not wider): the journal's single-column \\textwidth is only 127mm, so
    more columns would shrink each panel (and its text) rather than help. The
    x-axis label and title wording are identical across all 8 panels, so each
    is written once (shared bottom label / one legend) instead of 8 times;
    the y-axis label is shown once per row (endpoints are grouped
    classification-then-regression, so the metric is constant within a row)."""
    eps = [e for e in ENDPOINTS if e in m["endpoint"].unique()]
    ncols = 2
    # 3.4 (not 4.3) in of cell height: at 2 columns x 4 rows the taller cell
    # printed 239 mm at full page width, over the journal's 225 mm limit for
    # figure plus legend. A score-vs-difficulty line over 4 split levels reads
    # fine in a wider-than-tall panel, so the height is what gives way.
    fig, axflat = _panel_grid(len(eps), 6.4, 3.4, max_cols=ncols)
    styles = _member_styles(sorted(m["model"].unique()))

    for i, (ax, ep) in enumerate(zip(axflat, eps)):
        mep = m[m["endpoint"] == ep]
        metric = mep["primary_metric"].iloc[0]

        for model, sub in mep.groupby("model"):
            fam = MODEL_FAMILY.get(model, "?")
            c = FAMILY_COLOR.get(fam, "0.4")
            per = (
                sub.groupby("method")
                .agg(d=("difficulty", "mean"), s=("primary_score", "mean"))
                .sort_values("d")
            )
            ax.plot(per["d"], per["s"], styles.get(model, "-"), color=c, lw=1.3, alpha=0.85)

        # bold family-mean line
        for fam, col in FAMILY_COLOR.items():
            fam_models = [mm for mm in mep["model"].unique() if MODEL_FAMILY.get(mm) == fam]
            fsub = mep[mep["model"].isin(fam_models)]
            per = (
                fsub.groupby("method")
                .agg(d=("difficulty", "mean"), s=("primary_score", "mean"))
                .sort_values("d")
            )
            ax.plot(per["d"], per["s"], "-", color=col, lw=3, marker="o", ms=5)

        d_scaf = mep.loc[mep["method"] == REFERENCE, "difficulty"].mean()
        ax.axvline(d_scaf, color="0.5", lw=1, ls="--")
        ax.text(d_scaf, ax.get_ylim()[1], " scaffold", color="0.4", va="top", fontsize=16)

        _style_axis(ax)
        ax.set_title(ep, fontsize=20)
        if i % ncols == 0:
            ax.set_ylabel(f"test {metric}")

    # One shared x-axis label instead of the same sentence under all 8 panels.
    # Placed with an explicit fig.text (not fig.supxlabel, whose automatic
    # offset can collide with the legend below it) inside a fixed, reserved
    # bottom band, alongside the legend, both at in-bounds y coordinates so
    # bbox_inches="tight" does not pad the saved image with extra blank space.
    fig.text(0.5, 0.075, "split difficulty  (1 − median nearest-neighbour Tanimoto)",
              ha="center", fontsize=17)
    _family_legend(fig, {MODEL_FAMILY.get(mm) for mm in m["model"].unique()})
    fig.suptitle(
        "Performance vs split difficulty  (thick = family mean; thin = individual models)",
        fontsize=22, y=1.02,
    )
    fig.tight_layout(rect=(0, 0.11, 1, 0.97))
    fig.subplots_adjust(hspace=0.32, wspace=0.22)
    return _save_figure(fig, "degradation")


def _ranking_stability_half(ranks: pd.DataFrame, eps: list[str],
                              suffix: str, title_suffix: str) -> Path:
    """One half (4 endpoints, 2x2) of the rank-stability heatmap.

    The journal asks for multi-panel figures in a single file, and allows
    parts that cannot be combined to be submitted separately. This figure is
    that case, and the reason is arithmetic rather than taste: each panel is a
    9-model x 11-split grid whose cells carry a printed rank digit, so a row
    has to be about 0.4 in tall for the digit to sit inside it. Nine rows plus
    the rotated split labels make a panel roughly 6 in tall, and eight such
    panels stacked two-wide come to 236 mm once scaled to the 170 mm text
    width -- past the 225 mm height limit. Four panels print at about 185 mm,
    with every label above 8 pt. (An 8-panel version that does fit the box was
    tried first; its digits overlapped between rows.)

    The 9 model names on the y-axis are the same set, in the same order, in
    all 4 panels, so they are only spelled out on the left column; the right
    column keeps the tick marks (so rows still line up) but drops the
    redundant text, which buys back the width the digits and split labels
    need."""
    n_models = ranks["model"].nunique()
    ncols = 2
    fig, axflat = _panel_grid(len(eps), 5.6, 0.5 * n_models + 1.6, max_cols=ncols)
    model_order = [mm for fam in FAMILY_COLOR for mm in sorted(MODEL_FAMILY) if MODEL_FAMILY[mm] == fam]

    for i, (ax, ep) in enumerate(zip(axflat, eps)):
        rep = ranks[ranks["endpoint"] == ep]
        methods = [x for x in _FIGURE_METHOD_ORDER if x in set(rep["method"])]
        grid = rep.pivot_table("rank", "model", "method", observed=False).reindex(
            index=[mm for mm in model_order if mm in set(rep["model"])], columns=methods
        )
        n_rows = grid.shape[0]
        ax.imshow(grid.values, cmap="Blues_r", aspect="auto", vmin=1, vmax=n_models)
        for r in range(grid.shape[0]):
            for c in range(grid.shape[1]):
                ax.text(c, r, int(grid.values[r, c]), ha="center", va="center", fontsize=20,
                        color="white" if grid.values[r, c] <= n_models / 2 else "0.2")
        ax.set_xticks(range(len(methods)))
        ax.set_xticklabels([_METHOD_DISPLAY.get(x, x) for x in methods],
                             rotation=35, ha="right", fontsize=18)
        ax.set_yticks(range(grid.shape[0]))
        if i % ncols == 0:
            ax.set_yticklabels([f"{mm}" for mm in grid.index], fontsize=18)
            for tick, mm in zip(ax.get_yticklabels(), grid.index):
                tick.set_color(FAMILY_COLOR.get(MODEL_FAMILY.get(mm), "0.2"))
        else:
            ax.set_yticklabels([])
        ax.set_title(ep, fontsize=22, y=1.02)
        ax.spines[:].set_visible(False)

        # Visually group the fixed columns into random + the three axes
        # (rather than 1+4+3+3 = 11 columns that otherwise read as
        # independent splits): a vertical divider at each group boundary. The
        # blocks used to carry a bold label as well, but each column's own
        # tick label already begins with the axis name, so the labels only
        # repeated what was underneath them.
        boundary = 0
        for _label, count in _FIGURE_METHOD_GROUPS:
            ax.plot([boundary + 0.5, boundary + 0.5], [-0.5, n_rows - 0.5],
                     color="0.3", lw=1.5, clip_on=False)
            boundary += count

    # Short title on purpose: the earlier version also spelled out
    # "1 = best; columns: random, then each axis, mild -> hard" on the same
    # line, which made the title wider than the panels. The title then set the
    # figure's width, and every label shrank when the figure was scaled to the
    # page. The manuscript legend already says what the ranks and columns are.
    fig.suptitle(f"Model rank per split{title_suffix}", fontsize=24, y=1.02)
    fig.tight_layout()
    # hspace carries the rotated split labels under the top row clear of the
    # bottom row's title.
    fig.subplots_adjust(wspace=0.08, hspace=0.55)
    return _save_figure(fig, f"ranking_stability_{suffix}")


def figure_ranking_stability(ranks: pd.DataFrame) -> tuple[Path, Path]:
    """Rank heatmap: models (rows, grouped by family) x splits (columns, fixed
    order: random, then each axis's splits grouped together, mild to hard, in
    the order Methods introduces the three axes). Darker = better rank; the
    eye checks whether the dark band stays in the same rows within a group.
    Split into two 4-endpoint figures (see ``_ranking_stability_half``), which
    is the one figure here that cannot be combined into a single file."""
    eps = [e for e in ENDPOINTS if e in ranks["endpoint"].unique()]
    half = len(eps) // 2
    p1 = _ranking_stability_half(ranks, eps[:half], "1", " (endpoints 1-4)")
    p2 = _ranking_stability_half(ranks, eps[half:], "2", " (endpoints 5-8)")
    return p1, p2


_AXIS_LINE_STYLE = {"structural": "-", "property": "--", "chemspace": ":"}
_AXIS_LABEL = {
    "structural": "structural / distance",
    "property": "property / extrapolation",
    "chemspace": "chemspace / PCA-embedding",
}


def figure_axis_comparison(axis_cmp: pd.DataFrame) -> Path:
    """Family-mean score at each matched-difficulty rung, one line per axis
    (solid = structural, dashed = property, dotted = chemspace), so the eye
    can compare the three curves directly instead of reading the diff table.
    All eight endpoints, in one file.

    This was two 4-endpoint files. The journal wants the parts of one figure
    submitted as a single composite file, and these panels carry only three
    x-positions each, so they take a wider-than-tall cell without losing
    anything: at 2 columns x 4 rows of 6.5 x 3.4 in the combined figure still
    prints inside the 170 x 225 mm box with every label above 8 pt."""
    eps = [e for e in ENDPOINTS if e in axis_cmp["endpoint"].unique()]
    fig, axflat = _panel_grid(len(eps), 6.5, 3.4, max_cols=2)
    rungs = ["mild", "medium", "hard"]
    x = np.arange(len(rungs))
    score_cols = [f"score_{a}" for a in _AXIS_LINE_STYLE]

    for ax, ep in zip(axflat, eps):
        sub = axis_cmp[axis_cmp["endpoint"] == ep]
        for fam, col in FAMILY_COLOR.items():
            fsub = sub[sub["family"] == fam]
            if fsub.empty:
                continue
            g = fsub.groupby("rung", observed=True)[score_cols].mean().reindex(rungs)
            for axis, ls in _AXIS_LINE_STYLE.items():
                ax.plot(x, g[f"score_{axis}"], ls + "o", color=col, lw=2.5, ms=7,
                         mfc=("white" if ls != "-" else col), label=f"{fam} ({axis})")
        ax.set_xticks(x)
        ax.set_xticklabels(rungs, fontsize=18)
        ax.tick_params(axis="y", labelsize=18)
        _style_axis(ax)
        ax.set_title(ep, fontsize=24)
        ax.set_xlabel("matched difficulty rung", fontsize=20)
        ax.set_ylabel(f"test {ENDPOINTS[ep].metric}", fontsize=20)

    # Two small orthogonal legends (colour = family, linestyle = axis) instead
    # of one 9-entry combined legend: color x linestyle is a grid, so showing
    # each dimension once is both more compact and easier to read than
    # spelling out all nine combinations. Drawn *inside* two of the data
    # panels (a standard, self-clipping ax.legend call) rather than as a
    # figure-level legend, which -- via bbox_to_anchor -- silently inflated
    # the saved (bbox_inches="tight") canvas far beyond the plotted panels.
    present = set(axis_cmp["family"].unique())
    family_handles = [
        plt.Line2D([], [], color=col, lw=3, label=fam)
        for fam, col in FAMILY_COLOR.items() if fam in present
    ]
    axis_handles = [
        plt.Line2D([], [], color="0.25", lw=2.5, ls=ls, marker="o", ms=7,
                    mfc=("white" if ls != "-" else "0.25"), label=_AXIS_LABEL[axis])
        for axis, ls in _AXIS_LINE_STYLE.items()
    ]
    axflat[0].legend(handles=family_handles, loc="best", frameon=True,
                      framealpha=0.9, fontsize=17, title="colour = family",
                      title_fontsize=17)
    axflat[1].legend(handles=axis_handles, loc="best", frameon=True,
                      framealpha=0.9, fontsize=17, title="line style = axis",
                      title_fontsize=17)
    fig.suptitle(
        "Score by matched difficulty rung, per axis (all eight endpoints)",
        fontsize=22, y=1.02,
    )
    fig.tight_layout()
    fig.subplots_adjust(hspace=0.75)
    return _save_figure(fig, "axis_comparison")


_SPLIT_ROLE_COLOR = {"train": "#3d6cb5", "validation": "#9aa0a6", "test": "#c0392b"}


def figure_axis_diagram() -> Path:
    """Schematic (synthetic points, not real data) of how each axis assigns
    molecules to train/validation/test, for readers who find the mechanism
    harder to follow in prose than in a picture. Panel 1 is one mechanism
    (whole clusters move together); panels 2-3 are a second, shared mechanism
    (rank by distance from a training-set centroid, sample test from the
    outlying tail) applied to two different feature spaces."""
    rng = np.random.default_rng(0)
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 5.2))

    # --- Panel 1: structural-distance axis -- whole clusters move together ---
    ax = axes[0]
    blobs = [((0.25, 0.7), "train"), ((0.72, 0.75), "train"),
             ((0.28, 0.25), "validation"), ((0.75, 0.28), "test")]
    for (cx, cy), role in blobs:
        pts = rng.normal((cx, cy), 0.075, size=(11, 2))
        ax.scatter(*pts.T, s=90, color=_SPLIT_ROLE_COLOR[role],
                   edgecolor="white", linewidth=0.6, zorder=3)
        ax.add_patch(plt.Circle((cx, cy), 0.135, fill=False, ls="--", lw=1.4,
                                 color="0.4", zorder=2))
    ax.set_title("Axis 1: structural distance", fontsize=17)
    ax.text(0.5, -0.06,
            "Butina clusters (or scaffolds), shuffled\nand moved whole into train / val / test",
            ha="center", va="top", fontsize=17, transform=ax.transAxes)

    # --- Panels 2-3: rank by distance from centroid, tail -> test pool ---
    panel_spec = [
        (axes[1], "Axis 2: physicochemical\nextrapolation",
         "distance = Euclidean,\n8 standardised descriptors", 1),
        (axes[2], "Axis 3: chemical-space\nextrapolation",
         "distance = Euclidean,\nwhitened PCA of ECFP4", 2),
    ]
    for ax, title, note, seed in panel_spec:
        pts = np.random.default_rng(seed).normal((0.5, 0.5), 0.19, size=(44, 2))
        centroid = pts.mean(axis=0)
        dist = np.linalg.norm(pts - centroid, axis=1)
        order = np.argsort(dist)
        role = np.full(len(pts), "train", dtype=object)
        role[order[-9:]] = "test"           # most-outlying tail -> test candidate pool
        role[order[-13:-9]] = "validation"
        ax.scatter(*pts.T, s=55, c=[_SPLIT_ROLE_COLOR[r] for r in role],
                   edgecolor="white", linewidth=0.5, zorder=3)
        ax.scatter(*centroid, marker="+", s=240, color="0.2", linewidth=2.4, zorder=4)
        ax.add_patch(plt.Circle(centroid, np.sort(dist)[-9], fill=False, ls="--",
                                 lw=1.4, color="0.4", zorder=2))
        ax.set_title(title, fontsize=17)
        ax.text(0.5, -0.06, note, ha="center", va="top", fontsize=17,
                transform=ax.transAxes)

    for ax in axes:
        ax.set_xlim(-0.05, 1.05)
        ax.set_ylim(-0.05, 1.05)
        ax.set_xticks([])
        ax.set_yticks([])
        for s in ax.spines.values():
            s.set_color("0.75")

    handles = [plt.Line2D([], [], marker="o", ls="", ms=11, color=c, mec="white", label=r)
               for r, c in _SPLIT_ROLE_COLOR.items()]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False,
               fontsize=16, bbox_to_anchor=(0.5, -0.03))
    fig.suptitle(
        "How each axis assigns molecules to train / validation / test  (schematic, not real data)",
        fontsize=18, y=1.04,
    )
    fig.tight_layout(rect=(0, 0.12, 1, 1))
    return _save_figure(fig, "axis_diagram", png_dpi=200)


# --------------------------------------------------------------------------- #
# driver
# --------------------------------------------------------------------------- #
def _metric_choice_note(m: pd.DataFrame) -> list[str]:
    """Sanity-check the headline conclusions against secondary metrics: does a
    scale-sensitive metric (RMSE) tell a different story than the rank-based
    primary metric (Spearman), and do classification's secondary metrics agree
    with ROC-AUC on the ranking?"""
    lines = []
    reg = m[m["primary_metric"] == "spearman"]
    if "metric_rmse" in reg.columns:
        blowups = reg[reg["metric_rmse"] > 5 * reg["metric_rmse"].median()]
        if len(blowups):
            worst = blowups.loc[blowups["metric_rmse"].idxmax()]
            lines.append(
                f"- Caution: RMSE (unlike Spearman rho) is not scale-free. The "
                f"`{worst['model']}` model on `{worst['endpoint']}` / "
                f"`{worst['method']}` (seed {int(worst['seed'])}) has RMSE = "
                f"{worst['metric_rmse']:.3g} (vs a median of "
                f"{reg['metric_rmse'].median():.1f}), i.e. a small number of "
                f"(model, split, seed) cells extrapolate to extreme raw values "
                f"even though their rank-based score looks unremarkable -- a "
                f"caution for reading the raw-scale metrics in "
                f"`results/raw_metrics/all_metrics.csv`."
            )

    clf = m[m["primary_metric"] == "roc_auc"]
    if len(clf) and "metric_accuracy" in clf.columns:
        agree = []
        for ep, mep in clf.groupby("endpoint"):
            piv = mep.groupby("model")[["metric_roc_auc", "metric_accuracy"]].mean()
            agree.append(piv["metric_roc_auc"].corr(piv["metric_accuracy"], method="spearman"))
        lines.append(
            f"- Classification ranking is consistent across metrics: mean-over-splits "
            f"model order by ROC-AUC vs by accuracy has Spearman rho = "
            f"{np.mean(agree):.2f} (averaged over endpoints)."
        )
    return lines


HARDEST_PER_AXIS = ["cluster_0.4", "property_0.25", "chemspace_0.25"]


def _endpoint_descriptors(m: pd.DataFrame) -> pd.DataFrame:
    """Per-endpoint facts that might explain how unstable its ranking is:
    task, dataset size, label balance (classification), and how hard the
    three axes get. Uses only info already in the merged frame + split_difficulty."""
    rows = []
    for ep, mep in m.groupby("endpoint"):
        task = mep["primary_metric"].iloc[0]
        d_hard = mep[mep["method"].isin(HARDEST_PER_AXIS)]["difficulty"].mean()
        d_easy = mep[mep["method"] == "random"]["difficulty"].mean()
        try:
            sd = pd.read_csv(PROCESSED / ep / "split_difficulty.csv")
            n = int((sd["n_train"] + sd["n_valid"] + sd["n_test"]).iloc[0])
        except Exception:
            n = int(mep.groupby(["method", "seed", "model"]).ngroups)
        rows.append(
            {
                "endpoint": ep,
                "task": "classification" if task == "roc_auc" else "regression",
                "n_molecules": n,
                "difficulty_random": float(d_easy),
                "difficulty_hard": float(d_hard),
                "difficulty_span": float(d_hard - d_easy),
            }
        )
    return pd.DataFrame(rows)


def endpoint_pattern(m: pd.DataFrame, rc: pd.DataFrame, slopes: pd.DataFrame,
                     ranks: pd.DataFrame) -> pd.DataFrame:
    """Turn the per-endpoint results into one row per endpoint (the "A" analysis:
    is ranking instability a pattern, and does it track any endpoint property?).

    Columns: instability metrics (rank-corr vs scaffold at the hardest split of
    each axis; how many distinct models take rank 1 across the 11 splits;
    spread of the per-model robustness slopes) alongside endpoint descriptors
    (task, size, difficulty span). With 8 endpoints the correlations at the
    bottom of the summary are indicative, not conclusive."""

    desc = _endpoint_descriptors(m).set_index("endpoint")
    rows = []
    for ep in desc.index:
        rcep = rc[(rc.endpoint == ep) & (rc.method_b == REFERENCE)]
        rho_hard = rcep[rcep.method_a.isin(HARDEST_PER_AXIS)]["spearman"]
        rho_struct = rcep[rcep.method_a == "cluster_0.4"]["spearman"]
        rho_prop = rcep[rcep.method_a == "property_0.25"]["spearman"]
        rho_chem = rcep[rcep.method_a == "chemspace_0.25"]["spearman"]
        slope_ep = slopes[slopes.endpoint == ep]["slope"]
        rank1 = ranks[(ranks.endpoint == ep) & (ranks["rank"] == 1)]
        # worst-case pairwise agreement among the three hardest splits (one per
        # axis) -- 1.0 would mean axis identity does not matter once matched
        # for difficulty; generalises the old single cluster_0.4-vs-property_0.25
        # pair to all 3 pairs among the 3 axes' hardest rungs.
        cross_vals = []
        for a, b in itertools.combinations(HARDEST_PER_AXIS, 2):
            v = rc[(rc.endpoint == ep) & (rc.method_a == a) & (rc.method_b == b)]["spearman"]
            if len(v):
                cross_vals.append(v.iloc[0])
        rows.append(
            {
                "endpoint": ep,
                **desc.loc[ep].to_dict(),
                "rank_corr_vs_scaffold_hardest": float(rho_hard.min()) if len(rho_hard) else np.nan,
                "rank_corr_structural_hardest": float(rho_struct.iloc[0]) if len(rho_struct) else np.nan,
                "rank_corr_property_hardest": float(rho_prop.iloc[0]) if len(rho_prop) else np.nan,
                "rank_corr_chemspace_hardest": float(rho_chem.iloc[0]) if len(rho_chem) else np.nan,
                "cross_axis_rank_corr": float(min(cross_vals)) if cross_vals else np.nan,
                "n_distinct_rank1_models": int(rank1["model"].nunique()),
                "robustness_slope_spread": float(slope_ep.max() - slope_ep.min()) if len(slope_ep) else np.nan,
                "worst_robustness_slope": float(slope_ep.min()) if len(slope_ep) else np.nan,
            }
        )
    return pd.DataFrame(rows)


def _pattern_lines(pat: pd.DataFrame) -> list[str]:
    lines = ["\n## Cross-endpoint pattern (8 endpoints, 9-model grid)\n"]
    show = pat[[
        "endpoint", "task", "n_molecules", "difficulty_span",
        "rank_corr_vs_scaffold_hardest", "cross_axis_rank_corr",
        "n_distinct_rank1_models", "worst_robustness_slope",
    ]].copy()
    lines.append("```\n" + show.round(3).to_string(index=False) + "\n```\n")

    n_unstable = int((pat["rank_corr_vs_scaffold_hardest"] < 0.7).sum())
    n_rank1_moves = int((pat["n_distinct_rank1_models"] > 1).sum())
    lines.append(
        f"- The hardest split reorders the ranking (rank-corr vs scaffold < 0.7) "
        f"for {n_unstable}/{len(pat)} endpoints; the rank-1 model changes across "
        f"the sweep for {n_rank1_moves}/{len(pat)}."
    )
    clf = pat[pat.task == "classification"]
    reg = pat[pat.task == "regression"]
    if len(clf) and len(reg):
        lines.append(
            f"- Mean hardest-split rank-corr: classification "
            f"{clf['rank_corr_vs_scaffold_hardest'].mean():+.2f} "
            f"(n={len(clf)}) vs regression "
            f"{reg['rank_corr_vs_scaffold_hardest'].mean():+.2f} (n={len(reg)})."
        )
    # indicative correlations (Spearman, n=8) of instability with endpoint props
    inst = -pat["rank_corr_vs_scaffold_hardest"]  # higher = more unstable
    for col in ("n_molecules", "difficulty_span", "worst_robustness_slope"):
        if pat[col].notna().sum() >= 4 and pat[col].nunique() > 1:
            rho = inst.corr(pat[col], method="spearman")
            lines.append(f"- instability vs {col}: Spearman rho = {rho:+.2f} (n={len(pat)}, indicative).")
    return lines


def tabpfn_addendum(m_full: pd.DataFrame) -> list[str]:
    """The two TabPFN variants run on the 2 anchor endpoints only, so they are
    kept out of the cross-endpoint tables. This reports them on their own:
    per-endpoint degradation slope, whether either ever tops a split (checked
    against *every* model run for that endpoint), and the scaffold-split mean
    (for the "TabPFN =~ CatBoost on the leaderboard split" comparison).

    Given TabPFN's per-fold cost, it remains scoped to the original two axes
    (structural, property) it was designed against; it was not extended to the
    chemical-space axis added later for the core 9-model grid."""
    tp = m_full[m_full["model"].isin(OPTIONAL_MODELS)]
    if tp.empty:
        return [
            "\n## TabPFN variants\n",
            "Not run in this pass (`uv sync --extra tabpfn && make tabpfn`).",
        ]
    lines = ["\n## TabPFN variants (opt-in add-on; anchor endpoints only)\n"]
    rng = np.random.default_rng(0)
    for ep, gep in tp.groupby("endpoint"):
        allep = m_full[m_full["endpoint"] == ep]
        per_split_best = (
            allep.groupby(["method", "model"])["primary_score"].mean().reset_index()
            .loc[lambda d: d.groupby("method")["primary_score"].idxmax()]
        )
        tops = sorted(set(per_split_best["model"]) & set(OPTIONAL_MODELS))
        cat_scaf = allep[(allep.model == "catboost") & (allep.method == "scaffold")][
            "primary_score"
        ].mean()
        lines.append(
            f"\n**{ep}** (metric {gep['primary_metric'].iloc[0]}; "
            f"CatBoost scaffold mean {cat_scaf:.3f}) — TabPFN tops: "
            f"{', '.join(tops) if tops else 'no split'}"
        )
        for mdl, gm in gep.groupby("model"):
            sl = _slope_with_ci(gm, rng)
            scaf = gm[gm.method == "scaffold"]["primary_score"].mean()
            hard = {
                me: gm[gm.method == me]["primary_score"].mean()
                for me in ("cluster_0.4", "property_0.25")
            }
            lines.append(
                f"- {mdl}: slope {sl['slope']:+.3f} "
                f"[{sl['slope_ci_low']:+.3f}, {sl['slope_ci_high']:+.3f}]; "
                f"scaffold {scaf:.3f}; cluster_0.4 {hard['cluster_0.4']:.3f}; "
                f"property_0.25 {hard['property_0.25']:.3f}"
            )
    return lines


def _interaction_lines(interaction: pd.DataFrame) -> list[str]:
    """Prose for the difficulty x axis mixed-model interaction test."""
    lines = [
        "\n## Does the split axis matter? (mixed-effects interaction test)\n",
        "Model: `score ~ difficulty * axis` (axis: structural / property / "
        "chemspace) on the 9 parametrised splits (3 per axis), random "
        "per-model intercept + slope, per-seed variance component. The "
        "primary test is a joint likelihood-ratio test (ML fit, df = 2) of "
        "whether the score-vs-difficulty slope depends on axis identity at "
        "all; the individual `difficulty:axis[T.*]` coefficients (REML fit, "
        "relative to the `property` reference) are reported alongside as "
        "descriptive detail on which axis differs and in which direction.\n",
    ]
    omni = interaction[interaction["row_type"] == "omnibus"]
    n_sig = 0
    for _, r in omni.iterrows():
        if r["scope"] != "endpoint":
            continue
        if pd.isna(r.get("p", np.nan)):
            lines.append(f"- {r['endpoint']}: model did not fit ({r.get('error', 'n/a')}).")
            continue
        sig = bool(r.get("significant", False))
        sig_fdr = bool(r.get("significant_fdr_bh", False))
        n_sig += sig
        verdict = "significant" if sig else "not significant"
        conv = "" if r.get("converged") else " [did not fully converge]"
        p_fdr = r.get("p_fdr_bh", np.nan)
        fdr_note = (
            f", FDR-adjusted p = {p_fdr:.3g} ({'survives' if sig_fdr else 'does not survive'})"
            if pd.notna(p_fdr) else ""
        )
        lines.append(
            f"- {r['endpoint']}: LRT chi2({int(r['lrt_df'])}) = {r['lrt_stat']:.2f}, "
            f"p = {r['p']:.3g} — {verdict}{conv}{fdr_note}."
        )
        contrasts = interaction[
            (interaction["scope"] == "endpoint") & (interaction["endpoint"] == r["endpoint"])
            & (interaction["row_type"] == "coefficient")
        ]
        for _, c in contrasts.iterrows():
            axis_name = c["term"].split("[T.")[-1].rstrip("]")
            lines.append(
                f"    - vs property, {axis_name}: coef = {c['coef']:+.3f} "
                f"(SE {c['se']:.3f}, p = {c['p']:.3g})"
            )
    n_sig_fdr = int(
        ((interaction["row_type"] == "omnibus") & (interaction["scope"] == "endpoint")
         & interaction["significant_fdr_bh"]).sum()
    )
    lines.append(
        f"\nThe axis significantly modifies the degradation slope for {n_sig}/8 "
        f"endpoints (uncorrected p < 0.05); {n_sig_fdr}/8 survive a "
        "Benjamini-Hochberg FDR correction across the 8 tests."
    )
    return lines


def _reliability_lines(lead_change, reliability) -> list[str]:
    lines = ["\n## Is the ranking change bigger than seed noise?\n",
             "Largest rank-1 lead change per endpoint (paired seed bootstrap; selected on "
             "the observed margin, so descriptive):\n"]
    for _, r in lead_change.iterrows():
        if not isinstance(r.get("method"), str):
            lines.append(f"- {r.endpoint}: scaffold winner {r.scaffold_winner} leads on every split")
            continue
        lines.append(
            f"- {r.endpoint}: {r.challenger} over {r.scaffold_winner} at {r.method}, "
            f"+{r.split_margin:.3f} (95% CI [{r.ci_low:+.3f}, {r.ci_high:+.3f}]), "
            f"lead change held in {r.p_lead_change:.0%} of resamples "
            f"(both orders together {r.p_joint:.0%})"
        )
    lines.append("\nSplit-to-split vs seed-to-seed rank correlation at the three hardest rungs "
                 "(permutation p, floor 1/32 = 0.031):\n")
    for _, r in reliability.iterrows():
        lines.append(
            f"- {r.endpoint} / {r.method}: rho_within = {r.rho_within:.3f}, "
            f"rho_cross = {r.rho_cross:.3f}, delta = {r.delta:+.3f}, p = {r.p_perm:.3f}"
        )
    for rung, grp in reliability.groupby("method", observed=True):
        lines.append(
            f"- mean delta at {rung}: {grp['delta'].mean():+.3f} "
            f"({int((grp['delta'] > 0).sum())}/{len(grp)} endpoints reshuffle more than seed noise)"
        )
    return lines


def _write_summary(ranks, rc, slopes, dom, axis_slopes, axis_cmp, interaction,
                   lead_change, reliability, pat, m, m_full) -> Path:
    lines = ["# Analysis summary\n"]
    lines.extend(_pattern_lines(pat))
    lines.extend(_reliability_lines(lead_change, reliability))
    lines.append("")
    for ep in ranks["endpoint"].unique():
        lines.append(f"\n## {ep}\n")

        rep = ranks[ranks.endpoint == ep].copy()
        rep["family"] = rep["model"].map(MODEL_FAMILY)
        fam_piv = rep.pivot_table("mean_score", "family", "method", observed=False)
        lines.append("Family-mean primary score by split (columns easy → hard):\n")
        lines.append("```\n" + fam_piv.round(3).to_string() + "\n```\n")

        best_model = rep.loc[rep.groupby("method", observed=True)["mean_score"].idxmax()]
        line = " / ".join(f"{r.method}: {r.model}" for _, r in best_model.iterrows())
        lines.append(f"\nBest model per split — {line}\n")

        rcep = rc[(rc.endpoint == ep) & (rc.method_b == REFERENCE) & (rc.method_a != REFERENCE)]
        lines.append("\nSpearman rank correlation of each split's full model order vs scaffold "
                     "(seed-bootstrap 95% CI):\n")
        for _, r in rcep.iterrows():
            lines.append(f"- {r.method_a}: rho = {r.spearman:+.2f} "
                         f"[{r.get('ci_low', float('nan')):+.2f}, {r.get('ci_high', float('nan')):+.2f}]")

        flips = dom[(dom.endpoint == ep) & (dom.flips_vs_scaffold)]
        flips = flips[flips["p_a_beats_b"].sub(0.5).abs() >= 0.3]  # decisive flips only
        if len(flips):
            lines.append(f"\nDecisive model-pair flips vs scaffold ({len(flips)}"
                         f"{'; showing 12' if len(flips) > 12 else ''}):\n")
            for _, r in flips.head(12).iterrows():
                lines.append(f"- {r.method}: {r.model_a} vs {r.model_b} "
                             f"(P({r.model_a}>{r.model_b}) = {r.p_a_beats_b:.2f})")
        else:
            lines.append("\nNo decisive model-pair flips vs scaffold.")

        lines.append("\nRobustness (slope of score vs difficulty, less negative = more robust):\n")
        for _, r in slopes[slopes.endpoint == ep].iterrows():
            lines.append(f"- {r.model:14s} slope = {r.slope:+.3f} "
                         f"[{r.slope_ci_low:+.3f}, {r.slope_ci_high:+.3f}]  (r = {r.r:+.2f})")

        # -- does the split AXIS (not just its difficulty) change the outcome? -- #

        cross_lines = []
        for a, b in itertools.combinations(HARDEST_PER_AXIS, 2):
            hard = rc[(rc.endpoint == ep) & (rc.method_a == a) & (rc.method_b == b)]
            if len(hard):
                cross_lines.append(f"{a} vs {b}: rho = {hard.iloc[0].spearman:+.2f}")
        if cross_lines:
            lines.append(
                "\nCross-axis check: pairwise agreement on model order between the "
                "hardest split of each axis (1.0 would mean axis identity does not "
                "matter once matched for difficulty): " + "; ".join(cross_lines) + "."
            )

        acmp = axis_cmp[axis_cmp.endpoint == ep]
        for a, b in itertools.combinations(["structural", "property", "chemspace"], 2):
            sig_col = f"significant_{a}_minus_{b}"
            diff_col = f"diff_{a}_minus_{b}"
            if sig_col not in acmp.columns:
                continue
            n_sig = int(acmp[sig_col].sum())
            lines.append(
                f"\nAxis comparison at matched difficulty ({a} minus {b}, same rung): "
                f"{n_sig}/{len(acmp)} (model, rung) cells differ significantly "
                f"(95% CI excludes 0)."
            )
            sig = acmp[acmp[sig_col]].sort_values(diff_col)
            for _, r in sig.head(6).iterrows():
                sign = f"{a} harder" if r[diff_col] < 0 else f"{b} harder"
                lines.append(
                    f"- {r.model} @ {r.rung}: {sign} by {abs(r[diff_col]):.3f} "
                    f"[{r[diff_col + '_ci_low']:+.3f}, {r[diff_col + '_ci_high']:+.3f}]"
                )

        aslopes = axis_slopes[axis_slopes.endpoint == ep].pivot(
            index="model", columns="axis", values="slope"
        )
        lines.append(
            "\nRobustness slope by axis (structural / property / chemspace; large "
            "spread across columns = a model is much more sensitive to one axis "
            "than the others):\n"
        )
        lines.append("```\n" + aslopes.round(3).to_string() + "\n```")
        lines.append("")

    lines.extend(_interaction_lines(interaction))
    lines.append("")

    lines.extend(tabpfn_addendum(m_full))
    lines.append("")

    lines.append("## Metric-choice robustness\n")
    lines.extend(_metric_choice_note(m))
    lines.append("")

    ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)
    out = ANALYSIS_DIR / "summary.md"
    out.write_text("\n".join(lines))
    return out


def main() -> None:
    m_full = load_merged()
    # the headline cross-endpoint analysis uses the 9-model grid common to all
    # endpoints; the 2 TabPFN variants (anchor endpoints only) are reported
    # separately by tabpfn_addendum inside _write_summary.
    m = m_full[m_full["model"].isin(CORE_MODELS)].copy()
    ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)

    ranks = rankings_table(m)
    rc = rank_correlation(m)
    dom = pairwise_dominance(m)
    slopes = robustness_slopes(m)
    axis_slopes = axis_robustness_slopes(m)
    axis_cmp = axis_matched_comparison(m)
    interaction = axis_interaction_test(m)
    lead_change = lead_change_test(m)
    reliability = rank_reliability(m)
    pat = endpoint_pattern(m, rc, slopes, ranks)

    ranks.to_csv(ANALYSIS_DIR / "rankings.csv", index=False)
    rc.to_csv(ANALYSIS_DIR / "rank_correlation.csv", index=False)
    dom.to_csv(ANALYSIS_DIR / "pairwise_dominance.csv", index=False)
    slopes.to_csv(ANALYSIS_DIR / "robustness_slopes.csv", index=False)
    axis_slopes.to_csv(ANALYSIS_DIR / "axis_robustness_slopes.csv", index=False)
    axis_cmp.to_csv(ANALYSIS_DIR / "axis_matched_comparison.csv", index=False)
    interaction.to_csv(ANALYSIS_DIR / "axis_interaction_test.csv", index=False)
    lead_change.to_csv(ANALYSIS_DIR / "lead_change_test.csv", index=False)
    reliability.to_csv(ANALYSIS_DIR / "rank_reliability.csv", index=False)
    pat.to_csv(ANALYSIS_DIR / "endpoint_pattern.csv", index=False)

    f1 = figure_degradation(m)
    f2a, f2b = figure_ranking_stability(ranks)
    f3 = figure_axis_comparison(axis_cmp)
    f4 = figure_axis_diagram()
    summ = _write_summary(
        ranks, rc, slopes, dom, axis_slopes, axis_cmp, interaction,
        lead_change, reliability, pat, m, m_full
    )

    print("wrote:")
    for p in (
        ANALYSIS_DIR / "rankings.csv",
        ANALYSIS_DIR / "rank_correlation.csv",
        ANALYSIS_DIR / "pairwise_dominance.csv",
        ANALYSIS_DIR / "robustness_slopes.csv",
        ANALYSIS_DIR / "axis_robustness_slopes.csv",
        ANALYSIS_DIR / "axis_matched_comparison.csv",
        ANALYSIS_DIR / "axis_interaction_test.csv",
        ANALYSIS_DIR / "lead_change_test.csv",
        ANALYSIS_DIR / "rank_reliability.csv",
        ANALYSIS_DIR / "endpoint_pattern.csv",
        summ, f1, f2a, f2b, f3, f4,
    ):
        try:
            p = p.relative_to(ROOT)
        except ValueError:
            pass
        print(f"  {p}")
    print("\n" + summ.read_text())


if __name__ == "__main__":
    main()
