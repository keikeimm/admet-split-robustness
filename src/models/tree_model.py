"""CatBoost / XGBoost tree model.

Input: feature vector (ECFP4 + RDKit descriptors). Output: prediction.

Hyperparameters: defaults + light tuning only. Heavy tuning is deliberately
avoided -- this study compares ranking robustness, not peak accuracy.
"""
