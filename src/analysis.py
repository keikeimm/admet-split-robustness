"""Turn the raw grid metrics into the study's tables and figures.

    python -m src.analysis

Reads ``results/raw_metrics/all_metrics.csv`` (written by ``evaluate.py``) and the
per-endpoint ``data/processed/<endpoint>/split_difficulty.csv`` (written by
``build_splits.py``), and writes to ``results/``:

    analysis/rankings.csv                  mean score + rank per endpoint x method x model
    analysis/rank_correlation.csv          method x method Spearman rank-corr (+ vs scaffold, bootstrap CI)
    analysis/pairwise_dominance.csv        P(model A > model B) per method, vs the scaffold order
    analysis/robustness_slopes.csv         slope of score vs split difficulty per model (+ bootstrap CI)
    analysis/summary.md                    headline numbers
    figures/degradation.png                score vs split difficulty, one line per model
    figures/ranking_stability.png          model rank vs split (ordered by difficulty)

Both endpoint metrics are "higher is better" (ROC-AUC, Spearman), so rank 1 = best.
With only three models the rank-correlation takes coarse values; the pairwise
dominance table is the finer-grained view.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.data_loading import ENDPOINTS

ROOT = Path(__file__).resolve().parents[1]
RAW_METRICS = ROOT / "results" / "raw_metrics" / "all_metrics.csv"
PROCESSED = ROOT / "data" / "processed"
ANALYSIS_DIR = ROOT / "results" / "analysis"
FIG_DIR = ROOT / "results" / "figures"

REFERENCE = "scaffold"  # the current TDC leaderboard split
METHOD_ORDER = ["random", "cluster_0.8", "scaffold", "cluster_0.6", "cluster_0.4"]
N_BOOT = 10_000

# fixed model -> colour (data-viz categorical slots 1-3, validated all-pairs)
MODEL_COLOR = {"catboost": "#2a78d6", "xgboost": "#eb6834", "chemberta_mlp": "#1baf7a"}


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


def robustness_slopes(m: pd.DataFrame) -> pd.DataFrame:
    """OLS slope of primary_score vs split difficulty per (endpoint, model),
    over all (method, seed) points, with a bootstrap 95% CI (resampling seeds).
    A flatter (less negative) slope = more robust to harder splits."""
    rng = np.random.default_rng(0)
    rows = []
    for (ep, model), sub in m.groupby(["endpoint", "model"]):
        x, y = sub["difficulty"].to_numpy(), sub["primary_score"].to_numpy()
        slope, intercept = np.polyfit(x, y, 1)
        r = np.corrcoef(x, y)[0, 1]

        seeds = sorted(sub["seed"].unique())
        boot = []
        for _ in range(N_BOOT):
            take = sub[sub["seed"].isin(rng.choice(seeds, len(seeds), replace=True))]
            if take["difficulty"].nunique() > 1:
                boot.append(np.polyfit(take["difficulty"], take["primary_score"], 1)[0])
        rows.append(
            {
                "endpoint": ep,
                "model": model,
                "slope": float(slope),
                "slope_ci_low": float(np.percentile(boot, 2.5)),
                "slope_ci_high": float(np.percentile(boot, 97.5)),
                "r": float(r),
                "score_at_easiest": float(intercept + slope * x.min()),
                "score_at_hardest": float(intercept + slope * x.max()),
            }
        )
    out = pd.DataFrame(rows)
    out["robustness_rank"] = (
        out.groupby("endpoint")["slope"].rank(ascending=False, method="min").astype(int)
    )
    return out.sort_values(["endpoint", "robustness_rank"]).reset_index(drop=True)


# --------------------------------------------------------------------------- #
# figures
# --------------------------------------------------------------------------- #
def _style_axis(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(True, color="0.9", linewidth=0.6)
    ax.set_axisbelow(True)


def _shared_legend(fig, ax):
    handles = [
        plt.Line2D([], [], color=MODEL_COLOR[mdl], lw=2, marker="o", ms=6, label=mdl)
        for mdl in MODEL_COLOR
    ]
    fig.legend(
        handles=handles, loc="lower center", ncol=len(handles),
        frameon=False, fontsize=9, bbox_to_anchor=(0.5, -0.01),
    )


def figure_degradation(m: pd.DataFrame, slopes: pd.DataFrame) -> Path:
    eps = [e for e in ENDPOINTS if e in m["endpoint"].unique()]
    fig, axes = plt.subplots(1, len(eps), figsize=(6.2 * len(eps), 4.6), squeeze=False)

    for ax, ep in zip(axes[0], eps):
        mep = m[m["endpoint"] == ep]
        metric = mep["primary_metric"].iloc[0]
        for model, sub in mep.groupby("model"):
            c = MODEL_COLOR.get(model, "0.4")
            ax.scatter(sub["difficulty"], sub["primary_score"], s=14, color=c, alpha=0.35, linewidths=0)
            per = sub.groupby("method").agg(d=("difficulty", "mean"), s=("primary_score", "mean")).sort_values("d")
            ax.plot(per["d"], per["s"], "-o", color=c, lw=2, ms=5, label=model)
            row = slopes[(slopes.endpoint == ep) & (slopes.model == model)].iloc[0]
            xs = np.array([mep["difficulty"].min(), mep["difficulty"].max()])
            ax.plot(xs, row["score_at_easiest"] + (row["slope"]) * (xs - xs[0]), color=c, lw=1, ls=":")

        d_scaf = mep.loc[mep["method"] == REFERENCE, "difficulty"].mean()
        ax.axvline(d_scaf, color="0.5", lw=1, ls="--")
        ax.text(d_scaf, ax.get_ylim()[1], " scaffold", color="0.4", va="top", fontsize=9)

        _style_axis(ax)
        ax.set_title(ep, fontsize=11)
        ax.set_xlabel("split difficulty  (1 − median nearest-neighbour Tanimoto)")
        ax.set_ylabel(f"test {metric}")

    _shared_legend(fig, axes[0][0])
    fig.suptitle("Performance vs split difficulty  (dotted = OLS fit; dashed = scaffold)", fontsize=12, y=1.02)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    out = FIG_DIR / "degradation.png"
    fig.savefig(out, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return out


def figure_ranking_stability(ranks: pd.DataFrame) -> Path:
    eps = [e for e in ENDPOINTS if e in ranks["endpoint"].unique()]
    fig, axes = plt.subplots(1, len(eps), figsize=(5.6 * len(eps), 4.2), squeeze=False)

    for ax, ep in zip(axes[0], eps):
        rep = ranks[ranks["endpoint"] == ep]
        methods = [x for x in METHOD_ORDER if x in set(rep["method"])]
        xpos = {meth: i for i, meth in enumerate(methods)}
        for model, sub in rep.groupby("model"):
            sub = sub.set_index("method").reindex(methods)
            ax.plot(
                [xpos[x] for x in methods], sub["rank"], "-o",
                color=MODEL_COLOR.get(model, "0.4"), lw=2, ms=7, label=model,
            )
        ax.set_yticks(range(1, rep["rank"].max() + 1))
        ax.invert_yaxis()
        ax.set_xticks(list(xpos.values()))
        ax.set_xticklabels(methods, rotation=30, ha="right")
        _style_axis(ax)
        ax.grid(True, axis="y", color="0.9", linewidth=0.6)
        ax.set_title(ep, fontsize=11)
        ax.set_ylabel("model rank  (1 = best)")

    _shared_legend(fig, axes[0][0])
    fig.suptitle("Model ranking across splits (nominal difficulty order, easy → hard)", fontsize=12, y=1.02)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    out = FIG_DIR / "ranking_stability.png"
    fig.savefig(out, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return out


# --------------------------------------------------------------------------- #
# driver
# --------------------------------------------------------------------------- #
def _write_summary(ranks, rc, slopes, dom) -> Path:
    lines = ["# Analysis summary\n"]
    for ep in ranks["endpoint"].unique():
        lines.append(f"\n## {ep}\n")
        lines.append("Ranking by split (mean primary score, rank in brackets):\n")
        piv = ranks[ranks.endpoint == ep].pivot_table(
            "mean_score", "model", "method", observed=False
        )
        lines.append("```\n" + piv.round(3).to_string() + "\n```\n")

        rcep = rc[(rc.endpoint == ep) & (rc.method_b == REFERENCE) & (rc.method_a != REFERENCE)]
        lines.append("\nRank correlation of each split's model order vs scaffold "
                     "(seed-bootstrap 95% CI):\n")
        for _, r in rcep.iterrows():
            lines.append(f"- {r.method_a}: rho = {r.spearman:+.2f} "
                         f"[{r.get('ci_low', float('nan')):+.2f}, {r.get('ci_high', float('nan')):+.2f}]")

        flips = dom[(dom.endpoint == ep) & (dom.flips_vs_scaffold)]
        if len(flips):
            lines.append("\nModel-pair orderings that flip vs scaffold:\n")
            for _, r in flips.iterrows():
                lines.append(f"- {r.method}: {r.model_a} vs {r.model_b} "
                             f"(P({r.model_a}>{r.model_b}) = {r.p_a_beats_b:.2f})")
        else:
            lines.append("\nNo model-pair ordering flips vs scaffold.")

        lines.append("\nRobustness (slope of score vs difficulty, less negative = more robust):\n")
        for _, r in slopes[slopes.endpoint == ep].iterrows():
            lines.append(f"- {r.model}: slope = {r.slope:+.3f} "
                         f"[{r.slope_ci_low:+.3f}, {r.slope_ci_high:+.3f}]  (r = {r.r:+.2f})")
        lines.append("")

    ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)
    out = ANALYSIS_DIR / "summary.md"
    out.write_text("\n".join(lines))
    return out


def main() -> None:
    m = load_merged()
    ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)

    ranks = rankings_table(m)
    rc = rank_correlation(m)
    dom = pairwise_dominance(m)
    slopes = robustness_slopes(m)

    ranks.to_csv(ANALYSIS_DIR / "rankings.csv", index=False)
    rc.to_csv(ANALYSIS_DIR / "rank_correlation.csv", index=False)
    dom.to_csv(ANALYSIS_DIR / "pairwise_dominance.csv", index=False)
    slopes.to_csv(ANALYSIS_DIR / "robustness_slopes.csv", index=False)

    f1 = figure_degradation(m, slopes)
    f2 = figure_ranking_stability(ranks)
    summ = _write_summary(ranks, rc, slopes, dom)

    print("wrote:")
    for p in (
        ANALYSIS_DIR / "rankings.csv",
        ANALYSIS_DIR / "rank_correlation.csv",
        ANALYSIS_DIR / "pairwise_dominance.csv",
        ANALYSIS_DIR / "robustness_slopes.csv",
        summ, f1, f2,
    ):
        print(f"  {p.relative_to(ROOT)}")
    print("\n" + summ.read_text())


if __name__ == "__main__":
    main()
