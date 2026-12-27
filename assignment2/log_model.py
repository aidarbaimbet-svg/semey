"""Part 2: HDFS event-sequence helpers and the LSTM/GRU model. Imported by part2_logs and predict.py."""
import numpy as np
import torch
import torch.nn as nn
from torch.nn.utils.rnn import pack_padded_sequence

PAD, UNK = 0, 1


def parse_events(s):
    """'[E5,E22,E5]' (Event_traces.csv) or 'E5 E22 E5' (predict.py input) -> ['E5', 'E22', 'E5']."""
    return s.strip("[]").replace(",", " ").split()


def build_event_vocab(seqs):
    """Event ID -> index, built from the TRAINING blocks only. 0 = padding, 1 = unknown event."""
    events = sorted({e for s in seqs for e in s}, key=lambda e: int(e[1:]))
    return {e: i + 2 for i, e in enumerate(events)}


def encode_seqs(seqs, vocab, L):
    """Keep the FIRST L events of each block (truncation); pad on the right with 0."""
    X = np.zeros((len(seqs), L), dtype=np.int64)
    lengths = np.zeros(len(seqs), dtype=np.int64)
    for i, s in enumerate(seqs):
        ids = [vocab.get(e, UNK) for e in s[:L]]
        X[i, :len(ids)] = ids
        lengths[i] = max(len(ids), 1)
    return X, lengths


class LogRNN(nn.Module):
    """Embedding(E, 16) -> one LSTM or GRU layer (64 units, packed) -> last hidden state -> Linear -> 1 logit."""

    def __init__(self, n_events, emb_dim=16, hidden=64, cell="lstm"):
        super().__init__()
        self.emb = nn.Embedding(n_events, emb_dim, padding_idx=PAD)
        rnn = nn.LSTM if cell == "lstm" else nn.GRU
        self.rnn = rnn(emb_dim, hidden, num_layers=1, batch_first=True)
        self.out = nn.Linear(hidden, 1)

    def forward(self, x, lengths):                       # x: (batch, L), lengths: true lengths (<= L)
        packed = pack_padded_sequence(self.emb(x), lengths.cpu(), batch_first=True, enforce_sorted=False)
        _, h = self.rnn(packed)                          # LSTM returns (h_n, c_n), GRU returns h_n
        if isinstance(h, tuple):
            h = h[0]
        return self.out(h[-1]).squeeze(1)                # h[-1]: hidden state after the LAST real event
