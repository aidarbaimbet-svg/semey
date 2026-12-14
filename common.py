"""Shared helpers for Part A (Tasks 1-2). Imported by 01_data_audit and 02_cleaning_splits."""
import glob, hashlib, os, random, re
import numpy as np
import pandas as pd

SEED = 42
DATA_DIR = os.environ.get("CICIDS_DIR", "data/MachineLearningCSV")   # folder with the 8 CSVs
ART_DIR = "artifacts"                                                 # outputs shared with B and C
os.makedirs(ART_DIR, exist_ok=True)


def set_seeds(seed=SEED):
    random.seed(seed); np.random.seed(seed)
    os.environ["PYTHONHASHSEED"] = str(seed)
    try:
        import torch; torch.manual_seed(seed)
    except ImportError:
        pass


def day_of(fname):
    f = os.path.basename(fname).lower()
    for d in ["monday", "tuesday", "wednesday", "thursday-workinghours-morning",
              "thursday-workinghours-afternoon", "friday-workinghours-morning",
              "friday-workinghours-afternoon-portscan", "friday-workinghours-afternoon-ddos"]:
        if f.startswith(d):
            return {"thursday-workinghours-morning": "Thu AM", "thursday-workinghours-afternoon": "Thu PM",
                    "friday-workinghours-morning": "Fri AM", "friday-workinghours-afternoon-portscan": "Fri PM PortScan",
                    "friday-workinghours-afternoon-ddos": "Fri PM DDoS"}.get(d, d[:3].capitalize())
    return f


def load_raw(data_dir=DATA_DIR):
    """Load all CSVs: strip column names, float32 numerics, keep 'day' and 'row_id'."""
    files = sorted(glob.glob(os.path.join(data_dir, "*.csv")))
    assert len(files) == 8, f"expected 8 CSV files in {data_dir}, found {len(files)}"
    parts = []
    for f in files:
        # latin-1 never fails; the broken byte in 'Web Attack <byte> ...' labels is repaired later
        cols = pd.read_csv(f, encoding="latin-1", nrows=0).columns.str.strip()
        dtypes = {i: ("object" if c == "Label" else "float32") for i, c in enumerate(cols)}
        df = pd.read_csv(f, encoding="latin-1", skipinitialspace=True, dtype=dtypes, header=0, names=list(cols))
        df["day"] = day_of(f)
        parts.append(df)
    df = pd.concat(parts, ignore_index=True)
    df["row_id"] = np.arange(len(df), dtype=np.int64)          # stable id used in the split manifest
    return df


def feature_cols(df):
    return [c for c in df.columns if c not in ("Label", "day", "row_id", "label_orig", "y")]


def row_hash(X):
    """64-bit hash of every feature vector (index ignored)."""
    return pd.util.hash_pandas_object(X, index=False).values


def identical_columns(X):
    """Return {dropped_col: kept_col} for columns that are exact copies of an earlier column."""
    digest = {}
    for c in X.columns:
        digest.setdefault(hashlib.md5(X[c].to_numpy().tobytes()).hexdigest(), []).append(c)
    dup = {}
    for cols in digest.values():
        keep = cols[0]
        for c in cols[1:]:
            if np.array_equal(X[keep].to_numpy(), X[c].to_numpy(), equal_nan=True):
                dup[c] = keep
    return dup


def fix_label(s):
    """'Web Attack <broken byte> Brute Force' -> 'Web Attack - Brute Force'."""
    return (s.astype(str).str.strip()
             .str.replace(r"^Web Attack\s+\S+\s+", "Web Attack - ", regex=True)
             .str.replace("Sql Injection", "SQL Injection"))


# columns that physically cannot be negative (durations, IATs, lengths, counts, window sizes, rates)
NONNEG_PATTERN = r"Duration|IAT|Length|Packets|Bytes|Init_Win|Active|Idle|Subflow|Header|Segment|min_seg|act_data"


# ---------------------------------------------------------------- shared helpers for Tasks 3-6
from sklearn.metrics import average_precision_score, roc_auc_score, precision_recall_curve


def load_splits():
    return np.load(f"{ART_DIR}/data_splits.npz", allow_pickle=True)


def threshold_max_f1(y, p):
    """Decision threshold = argmax F1 on the validation set (rule used for every model)."""
    prec, rec, thr = precision_recall_curve(y, p)
    f1 = 2 * prec * rec / (prec + rec + 1e-12)
    return float(thr[np.nanargmax(f1[:-1])])


def metrics_at(y, p, thr):
    y = np.asarray(y); pred = p >= thr
    tp = int(((pred == 1) & (y == 1)).sum()); fp = int(((pred == 1) & (y == 0)).sum())
    fn = int(((pred == 0) & (y == 1)).sum()); tn = int(((pred == 0) & (y == 0)).sum())
    prec = tp / max(tp + fp, 1); rec = tp / max(tp + fn, 1)
    return {"PR-AUC": average_precision_score(y, p), "ROC-AUC": roc_auc_score(y, p),
            "F1": 2 * prec * rec / max(prec + rec, 1e-12), "precision": prec, "recall": rec,
            "FPR": fp / max(fp + tn, 1), "accuracy": (tp + tn) / len(y), "TP": tp, "FP": fp, "FN": fn, "TN": tn, "thr": thr}


def mlp_namespace():
    """Run the code cells of 04_mlp.ipynb that are tagged 'mlp-code' (single source of truth for the MLP)."""
    import nbformat
    ns = {}
    for c in nbformat.read("04_mlp.ipynb", 4).cells:
        if "mlp-code" in c.metadata.get("tags", []):
            exec(c.source, ns)
    return ns


# --- preprocessing functions used inside the sklearn Pipeline (kept here so the pickled pipeline can be loaded anywhere) ---
def inf_to_nan(a):
    a = np.asarray(a, dtype=np.float32).copy(); a[~np.isfinite(a)] = np.nan; return a


def slog1p(a):
    return np.sign(a) * np.log1p(np.abs(a))
