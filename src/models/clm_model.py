"""Chemical language model head.

Input: frozen ChemBERTa embeddings (from src/features.py). Output: prediction.

A lightweight ~2-layer MLP trained on CPU with device='cpu' fixed explicitly.
"""
