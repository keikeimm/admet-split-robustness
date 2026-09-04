"""Feature extraction (Phase 3).

  - get_fingerprint_descriptors(smiles_list): ECFP4 (1024 bit) + ~200 RDKit
    descriptors, shared by the tree models and TabPFN.
  - get_chemberta_embeddings(smiles_list): frozen ChemBERTa embeddings
    (mean / [CLS] pooling), CPU-only, small batch size.

Features are computed once per endpoint and cached under data/processed/.
"""
