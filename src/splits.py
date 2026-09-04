"""Train/valid/test split strategies of varying difficulty.

Implemented in Phase 2:
  - random_split           : plain random 7:1:2 (lower bound reference)
  - tdc_scaffold_split     : TDC official Bemis-Murcko scaffold split (anchor)
  - cluster_split(threshold): ECFP4 + Tanimoto clustering, cluster-level assignment
                              (lower threshold => stricter split)

Each strategy supports 5 seeds. For every split we also compute the
train/test nearest-neighbour Tanimoto similarity distribution, used as the
difficulty axis of the degradation curves.
"""
