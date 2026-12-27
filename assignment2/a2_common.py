"""Shared helpers for Assignment 2: paths, seeds, metrics, thresholds and one training loop.

Used by part1_phishing (CNN), part2_logs (LSTM/GRU), part3_handover and predict.py.
"""
import copy, os, random, time

import numpy as np
import pandas as pd
import torch
from sklearn.metrics import average_precision_score, confusion_matrix, precision_recall_curve, roc_auc_score

SEED = 42
DEVICE = "cpu"   # the assignment asks for a laptop CPU; CPU runs are also reproducible between team laptops

HERE = os.path.dirname(os.path.abspath(__file__))     # the assignment2 folder; paths work from any working directory

# Datasets are NOT in the repository. Put them in data/ (see README) or point the variables below to them.
URL_CSV = os.environ.get("PHIUSIIL_CSV", os.path.join(HERE, "data", "PhiUSIIL_Phishing_URL_Dataset.csv"))
HDFS_DIR = os.environ.get("HDFS_DIR", os.path.join(HERE, "data", "HDFS_v1"))  # Event_traces.csv, anomaly_label.csv, HDFS.log_templates.csv

MODEL_DIR = os.path.join(HERE, "models")            # checkpoints, baselines, thresholds (shipped, < 50 MB)
OUT_DIR = os.path.join(HERE, "outputs")             # split manifests, scored files, tables
FIG_DIR = os.path.join(HERE, "report", "figures")
for d in (MODEL_DIR, OUT_DIR, FIG_DIR):
    os.makedirs(d, exist_ok=True)


def set_seeds(seed=SEED):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.use_deterministic_algorithms(True, warn_only=True)


# ---------------------------------------------------------------- metrics and thresholds

def best_f1_threshold(y, score):
    """Threshold with the highest F1 on (validation) labels y. Rule used for every model."""
    p, r, t = precision_recall_curve(y, score)
    f1 = 2 * p * r / np.clip(p + r, 1e-12, None)
    i = int(np.nanargmax(f1[:-1]))           # the last (p, r) pair has no threshold
    return float(t[i])


def metrics_at(y, score, thr):
    """PR-AUC and ROC-AUC (threshold-free) plus F1, precision, recall, FPR at a fixed threshold."""
    y = np.asarray(y)
    pred = (np.asarray(score) >= thr).astype(int)
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn) if tp + fn else 0.0
    return {
        "PR-AUC": average_precision_score(y, score) if y.sum() else np.nan,
        "ROC-AUC": roc_auc_score(y, score) if 0 < y.sum() < len(y) else np.nan,
        "F1": 2 * prec * rec / (prec + rec) if prec + rec else 0.0,
        "precision": prec, "recall": rec,
        "FPR": fp / (fp + tn) if fp + tn else 0.0,
        "TP": tp, "FP": fp, "FN": fn, "TN": tn,
        "alerts per 10k": 1e4 * (tp + fp) / len(y),
    }


# ---------------------------------------------------------------- PyTorch training (CNN and RNN share it)

def make_loader(X, lengths, y, batch_size=256, shuffle=False, seed=SEED):
    """X: (n, L) int64 padded indices, lengths: (n,) true lengths, y: (n,) 0/1."""
    ds = torch.utils.data.TensorDataset(torch.tensor(np.array(X), dtype=torch.long),       # np.array: writable copy
                                        torch.tensor(np.array(lengths), dtype=torch.long),
                                        torch.tensor(np.array(y), dtype=torch.float32))
    g = torch.Generator().manual_seed(seed)
    return torch.utils.data.DataLoader(ds, batch_size=batch_size, shuffle=shuffle, generator=g)


@torch.no_grad()
def predict_scores(model, loader):
    """Sigmoid scores (0..1) for every row of the loader, in loader order."""
    model.eval()
    out = [torch.sigmoid(model(x.to(DEVICE), lens)).cpu() for x, lens, _ in loader]
    return torch.cat(out).numpy()


def fit(model, train_loader, val_loader, pos_weight, lr=1e-3, max_epochs=10, patience=2):
    """Train with BCEWithLogitsLoss(pos_weight) and Adam; early stopping on validation PR-AUC.

    Returns the model with the best checkpoint loaded and a per-epoch history table.
    """
    model.to(DEVICE)
    loss_fn = torch.nn.BCEWithLogitsLoss(pos_weight=torch.tensor(pos_weight, dtype=torch.float32))
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    y_val = val_loader.dataset.tensors[2].numpy()
    best_ap, best_state, best_epoch, bad, hist = -1.0, None, 0, 0, []
    for epoch in range(1, max_epochs + 1):
        t0 = time.time()
        model.train()
        tr_loss, n = 0.0, 0
        for x, lens, y in train_loader:
            opt.zero_grad()
            loss = loss_fn(model(x.to(DEVICE), lens), y.to(DEVICE))
            loss.backward()
            opt.step()
            tr_loss += loss.item() * len(y); n += len(y)
        # validation: loss and PR-AUC
        model.eval()
        with torch.no_grad():
            logits = torch.cat([model(x.to(DEVICE), lens).cpu() for x, lens, _ in val_loader])
        va_loss = loss_fn(logits, torch.as_tensor(y_val)).item()
        va_ap = average_precision_score(y_val, torch.sigmoid(logits).numpy())
        hist.append({"epoch": epoch, "train_loss": tr_loss / n, "val_loss": va_loss,
                     "val_PR_AUC": va_ap, "seconds": time.time() - t0})
        print(f"epoch {epoch:2d}  train loss {tr_loss / n:.4f}  val loss {va_loss:.4f}  "
              f"val PR-AUC {va_ap:.5f}  ({time.time() - t0:.0f} s)")
        if va_ap > best_ap:
            best_ap, best_state, best_epoch, bad = va_ap, copy.deepcopy(model.state_dict()), epoch, 0
        else:
            bad += 1
            if bad >= patience:
                print(f"early stop: no improvement for {patience} epochs")
                break
    model.load_state_dict(best_state)
    print(f"best epoch {best_epoch}, val PR-AUC {best_ap:.5f}")
    return model, pd.DataFrame(hist)


def n_params(model):
    return sum(p.numel() for p in model.parameters() if p.requires_grad)


def plot_curves(hist, title, path):
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.5))
    ax[0].plot(hist.epoch, hist.train_loss, "o-", label="train")
    ax[0].plot(hist.epoch, hist.val_loss, "o-", label="validation")
    ax[0].set(xlabel="epoch", ylabel="BCE loss (pos_weight)", title=f"{title}: loss"); ax[0].legend()
    ax[1].plot(hist.epoch, hist.val_PR_AUC, "o-", color="C2")
    best = hist.val_PR_AUC.idxmax()
    ax[1].scatter(hist.epoch[best], hist.val_PR_AUC[best], s=120, facecolors="none", edgecolors="k",
                  label=f"best epoch {hist.epoch[best]}")
    ax[1].set(xlabel="epoch", ylabel="PR-AUC", title=f"{title}: validation PR-AUC"); ax[1].legend()
    fig.tight_layout(); fig.savefig(path, dpi=150)
    return fig
