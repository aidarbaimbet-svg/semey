"""Score new URLs or HDFS log blocks with the saved detectors.

Usage (from the assignment2 folder):
    python predict.py INPUT.csv [OUTPUT.csv]

INPUT.csv must have a column `url` (scored by the character CNN) or a column `events`
(scored by the LSTM; events written as 'E5 E22 E5 E11' or '[E5,E22,E5,E11]').
The output has the same rows and columns plus `score` (0 to 1) and `alert` (1 if score >= the threshold
chosen on validation). Default output name: INPUT_scored.csv.
"""
import json, os, sys

import pandas as pd
import torch

from a2_common import MODEL_DIR, predict_scores, make_loader
from log_model import LogRNN, encode_seqs, parse_events
from url_model import CharCNN, encode_urls


def load_url_model():
    meta = json.load(open(os.path.join(MODEL_DIR, "url_cnn_meta.json")))
    model = CharCNN(len(meta["vocab"]) + 2, emb_dim=meta["emb_dim"], n_filters=meta["n_filters"],
                    kernel_size=meta["kernel_size"], dropout=meta["dropout"])
    model.load_state_dict(torch.load(os.path.join(MODEL_DIR, "url_cnn.pt")))
    return model, meta


def load_log_model():
    meta = json.load(open(os.path.join(MODEL_DIR, "log_rnn_meta.json")))
    model = LogRNN(len(meta["vocab"]) + 2, emb_dim=meta["emb_dim"], hidden=meta["hidden"], cell=meta["cell"])
    model.load_state_dict(torch.load(os.path.join(MODEL_DIR, "log_rnn.pt")))
    return model, meta


def score(df):
    """Return (scores, threshold, detector name) for a DataFrame with a `url` or an `events` column."""
    if "url" in df.columns:
        model, meta = load_url_model()
        X, lengths = encode_urls(df["url"].astype(str).tolist(), meta["vocab"], meta["L"])
        name = "char-CNN (URLs)"
    elif "events" in df.columns:
        model, meta = load_log_model()
        X, lengths = encode_seqs([parse_events(str(s)) for s in df["events"]], meta["vocab"], meta["L"])
        name = f"{meta['cell'].upper()} (HDFS blocks)"
    else:
        sys.exit("the input CSV needs a column 'url' or a column 'events'")
    scores = predict_scores(model, make_loader(X, lengths, [0] * len(df), batch_size=1024))
    return scores, meta["threshold"], name


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    src = sys.argv[1]
    dst = sys.argv[2] if len(sys.argv) > 2 else os.path.splitext(src)[0] + "_scored.csv"
    df = pd.read_csv(src)
    scores, thr, name = score(df)
    df["score"] = scores.round(6)
    df["alert"] = (scores >= thr).astype(int)
    df.to_csv(dst, index=False)
    print(f"{name}: scored {len(df)} rows from {src}, threshold {thr:.4f} (chosen on validation), "
          f"alerts {df.alert.sum()} -> {dst}")


if __name__ == "__main__":
    main()
