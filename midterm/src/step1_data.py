"""Steps 1-2: load, clean, split, leakage checks. Run from the repository root: python src/step1_data.py"""
import os
os.makedirs('splits', exist_ok=True)
import copy, gzip, hashlib, json, platform, random, re, time, warnings
from urllib.parse import urlsplit
import numpy as np, pandas as pd, sklearn, tldextract
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import average_precision_score, f1_score, precision_score, recall_score, confusion_matrix, precision_recall_curve
from sklearn.model_selection import train_test_split

SEED = 42
random.seed(SEED); np.random.seed(SEED)
DATA = "phreshphish_urls.csv.gz"
RESULTS = {}
print("python", platform.python_version(), "| sklearn", sklearn.__version__, "| pandas", pd.__version__)

def defang(u):
    return str(u).replace("http", "hxxp").replace(".", "[.]")

sha = hashlib.sha256(open(DATA, "rb").read()).hexdigest()
raw = pd.read_csv(DATA)
raw["row_id"] = np.arange(len(raw))
raw["date"] = pd.to_datetime(raw["date"])
print("sha256:", sha)
print("rows:", len(raw), "| date range:", raw.date.min().date(), "to", raw.date.max().date())
print(raw.label.value_counts().to_string())
print("\nofficial split x class"); print(pd.crosstab(raw.split, raw.label).to_string())
print("\nmissing values"); print(raw[["url","label","date","lang","target"]].isna().sum().to_string())
print("\nexact duplicate URLs:", raw.url.duplicated().sum())
RESULTS["raw"] = {"rows": len(raw), "sha256": sha, "classes": raw.label.value_counts().to_dict(),
                  "date_min": str(raw.date.min().date()), "date_max": str(raw.date.max().date()),
                  "lang_missing": int(raw.lang.isna().sum()), "en_share": float((raw.lang=="en").mean())}

def parse(u):
    try:
        p = urlsplit(u if "://" in u else "http://" + u)
        return p.scheme, (p.hostname or ""), p.netloc, p.path, p.query, p.fragment
    except ValueError:
        return None

parsed = [parse(u) for u in raw.url]
ok = np.array([p is not None and p[1] != "" for p in parsed])
shape = pd.DataFrame({
    "label": raw.label[ok].values,
    "https": [u.startswith("https://") for u in raw.url[ok]],
    "www": [p[1].startswith("www.") for p, k in zip(parsed, ok) if k],
    "no path, no query": [p[3] in ("", "/") and p[4] == "" for p, k in zip(parsed, ok) if k],
    "no scheme": ["://" not in u for u in raw.url[ok]],
})
shape_table = (shape.groupby("label").mean() * 100).round(1)
print(shape_table.to_string())
RESULTS["shape"] = shape_table.to_dict()

log = []
df = raw[ok].copy()
log.append(("1. unparseable / no host", len(raw) - len(df)))

def canonical(p):
    scheme, host, netloc, path, query, frag = p
    netloc = netloc.lower()
    netloc = netloc[4:] if netloc.startswith("www.") else netloc
    path = "" if path == "/" else path
    return netloc + path + ("?" + query if query else "") + ("#" + frag if frag else "")

df["canon"] = [canonical(p) for p, k in zip(parsed, ok) if k]
df["host"] = [p[1][4:] if p[1].startswith("www.") else p[1] for p, k in zip(parsed, ok) if k]
log.append(("2. canonicalisation (rewrites, removes none)", 0))

n = len(df); conflict = df.groupby("canon").label.transform("nunique") > 1
df = df[~conflict]; log.append(("3. conflicting labels", n - len(df)))
n = len(df); df = df.sort_values(["date", "row_id"]).drop_duplicates("canon", keep="first")
log.append(("4. canonical duplicates", n - len(df)))

ext = tldextract.TLDExtract(suffix_list_urls=(), include_psl_private_domains=True)  # offline suffix list
def reg_domain(h):
    e = ext(h)
    return f"{e.domain}.{e.suffix}" if e.domain and e.suffix else h
df["domain"] = df.host.map(reg_domain)
df["y"] = (df.label == "phish").astype(int)
df = df.sort_values("row_id").reset_index(drop=True)
for s, k in log: print(f"{s:48s} removed {k}")
print("rows left:", len(df))
RESULTS["cleaning"] = log; RESULTS["clean_rows"] = len(df)

test = df[df.split == "test"]
pool = df[(df.split == "train") & (~df.domain.isin(set(test.domain)))]
cut = pool.date.quantile(0.85, interpolation="nearest")
val = pool[pool.date > cut]
train = pool[(pool.date <= cut) & (~pool.domain.isin(set(val.domain)))]
team = {"train": train, "validation": val, "test": test}

def split_table(parts):
    return pd.DataFrame({k: {"rows": len(v), "benign": int((v.y==0).sum()), "phish": int((v.y==1).sum()),
                             "phish %": round(100*v.y.mean(),1), "from": v.date.min().date(), "to": v.date.max().date()}
                         for k, v in parts.items()}).T
print("validation starts after", cut.date())
print("rows removed from official train by the domain rule:", int((df.split=="train").sum() - len(train) - len(val)))
print(split_table(team).to_string())
RESULTS["team_split"] = json.loads(split_table(team).to_json(orient="index", default_handler=str))
RESULTS["domain_removed"] = int((df.split=="train").sum() - len(train) - len(val))

def template(s):  # near-duplicate key: no query/fragment, digit runs collapsed
    return re.sub(r"\d+", "0", re.split(r"[?#]", s)[0])

def leakage(parts):
    tr, te = parts["train"], parts["test"]
    return {"exact duplicate URLs train/test": int(te.canon.isin(set(tr.canon)).sum()),
            "near-duplicate URLs train/test": int(te.canon.map(template).isin(set(tr.canon.map(template))).sum()),
            "test rows whose domain is in train": int(te.domain.isin(set(tr.domain)).sum()),
            "validation rows whose domain is in train": int(parts["validation"].domain.isin(set(tr.domain)).sum())}

leak_team = leakage(team); print(leak_team)
assert leak_team["exact duplicate URLs train/test"] == 0
assert leak_team["test rows whose domain is in train"] == 0

rand_tr, rest = train_test_split(df, test_size=0.30, stratify=df.y, random_state=SEED)
rand_va, rand_te = train_test_split(rest, test_size=0.50, stratify=rest.y, random_state=SEED)
rand = {"train": rand_tr, "validation": rand_va, "test": rand_te}
for name, parts in [("split_team", team), ("split_random", rand)]:
    idx = pd.concat([pd.DataFrame({"row_id": v.row_id, "part": k}) for k, v in parts.items()]).sort_values("row_id")
    idx.to_csv("splits/" + name + "_index.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    print(name, idx.part.value_counts().to_dict())
