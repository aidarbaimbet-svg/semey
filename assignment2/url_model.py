"""Part 1: URL helpers and the character-level CNN. Imported by part1_phishing and predict.py."""
import re

import numpy as np
import torch
import torch.nn as nn

PAD, UNK = 0, 1


def normalize_url(u):
    """Format check (1.2): lower-case, drop http:// or https://, a leading www. and a trailing /."""
    u = u.strip().lower()
    u = re.sub(r"^https?://", "", u)
    u = re.sub(r"^www\.", "", u)
    return u.rstrip("/")


def build_char_vocab(urls):
    """Character -> index, built from the TRAINING URLs only. 0 = padding, 1 = unknown character."""
    chars = sorted(set("".join(urls)))
    return {c: i + 2 for i, c in enumerate(chars)}


def encode_urls(urls, vocab, L):
    """Keep the first L characters; pad on the right with 0. Returns (n, L) indices and true lengths."""
    X = np.zeros((len(urls), L), dtype=np.int64)
    lengths = np.zeros(len(urls), dtype=np.int64)
    for i, u in enumerate(urls):
        ids = [vocab.get(c, UNK) for c in u[:L]]
        X[i, :len(ids)] = ids
        lengths[i] = max(len(ids), 1)
    return X, lengths


class CharCNN(nn.Module):
    """Embedding(V, 32) -> Conv1d(kernel 5, 128 filters) -> ReLU -> global max pooling -> dropout -> Linear -> 1 logit."""

    def __init__(self, vocab_size, emb_dim=32, n_filters=128, kernel_size=5, dropout=0.3):
        super().__init__()
        self.emb = nn.Embedding(vocab_size, emb_dim, padding_idx=PAD)
        self.conv = nn.Conv1d(emb_dim, n_filters, kernel_size)
        self.drop = nn.Dropout(dropout)
        self.out = nn.Linear(n_filters, 1)

    def forward(self, x, lengths=None):           # x: (batch, L) character indices
        h = self.emb(x).transpose(1, 2)           # (batch, emb_dim, L): Conv1d wants channels first
        h = torch.relu(self.conv(h))              # (batch, n_filters, L - kernel_size + 1)
        h = h.max(dim=2).values                   # global max pooling: strongest match of each filter anywhere
        return self.out(self.drop(h)).squeeze(1)  # (batch,) logits
