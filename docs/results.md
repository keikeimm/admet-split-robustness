# Results

> **Being regenerated** for the expanded grid (8 models, 8 splits, 5 seeds, 2
> endpoints). The prose below is from the earlier 3-model / 5-split run and will
> be rewritten from the new numbers. Machine-generated tables live in
> [`../results/analysis/summary.md`](../results/analysis/summary.md); figures in
> [`../results/figures/`](../results/figures/).

## Headline (earlier run)

**The answer depends on the endpoint.**

On the **classification** endpoint (`BBB_Martins`, ROC-AUC) the leaderboard order
was stable across the whole sweep. CatBoost and XGBoost swapped first place from
split to split (within-seed noise), but both stayed ahead of the
ChemBERTa-embedding MLP at every difficulty level, and all three degraded at
similar rates (slope of AUROC vs difficulty ≈ −0.33 to −0.43).

On the **regression** endpoint (`Clearance_Hepatocyte_AZ`, Spearman ρ) the order
was **not** stable. On the scaffold split and everything easier the tree models
led (CatBoost first). But as the split tightened they fell off steeply
(slope ≈ −0.85 for CatBoost, −1.24 for XGBoost) while the ChemBERTa MLP barely
moved (slope ≈ −0.26, 95% CI spanning zero). On the two strictest cluster splits
the ChemBERTa MLP overtook both tree models — at `cluster_0.4` it outscored
XGBoost on every one of the five seeds.

## Implication

The gradient-boosted-tree advantage reported on the TDC ADMET leaderboard is, for
this metabolic-stability regression endpoint, sensitive to where the scaffold
split draws the train/test boundary: a stricter — or merely differently drawn —
boundary put a different model family on top.

## Limitations

- Two endpoints, one classification and one regression — the endpoint-dependence
  of the result means more endpoints are needed before generalising.
- Light, untuned hyperparameters. A tuned tree baseline could be more robust.
- No graph neural network and no tabular foundation model (CPU cost — see
  [`related-work.md`](related-work.md)).
- The difficulty axis is a nearest-neighbour Tanimoto statistic; the property
  split axis partially decouples from it but a fully independent difficulty
  metric is future work.
