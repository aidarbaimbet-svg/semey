"""Step 3: two baselines on the saved split. Run from the midterm folder: python src/step2_baselines.py"""
from step1_data import *

def best_threshold(y, s):
    p, r, t = precision_recall_curve(y, s)
    f = 2*p[:-1]*r[:-1] / np.clip(p[:-1]+r[:-1], 1e-12, None)
    return float(t[np.argmax(f)])

def evaluate(y, s, thr):
    pred = (s >= thr).astype(int)
    tn, fp, fn, tp = confusion_matrix(y, pred).ravel()
    return {"PR-AUC": average_precision_score(y, s), "F1": f1_score(y, pred), "precision": precision_score(y, pred),
            "recall": recall_score(y, pred), "FPR": fp/(fp+tn), "FP": int(fp), "FN": int(fn), "threshold": thr}

def vectorize(parts, column):
    t = time.time()
    vec = TfidfVectorizer(analyzer="char", ngram_range=(3,5), max_features=100_000, min_df=3,
                          lowercase=True, sublinear_tf=True, dtype=np.float32)
    X = {"train": vec.fit_transform(parts["train"][column])}
    fit_time = time.time() - t
    for k in ("validation", "test"): X[k] = vec.transform(parts[k][column])
    return vec, X, fit_time

def fit_lr(X, y):
    m = LogisticRegression(C=4.0, max_iter=300, solver="liblinear", random_state=SEED)
    return m.fit(X["train"], y["train"])

def fit_mlp(X, y, epochs=4):
    m = MLPClassifier(hidden_layer_sizes=(64,), batch_size=512, learning_rate_init=1e-3, alpha=1e-5, random_state=SEED)
    order = np.random.RandomState(SEED).permutation(X["train"].shape[0])
    Xs, ys = X["train"][order], y["train"][order]
    best, best_ap = None, -1
    for ep in range(epochs):
        m.partial_fit(Xs, ys, classes=np.array([0,1]))
        ap = average_precision_score(y["validation"], m.predict_proba(X["validation"])[:,1])
        print(f"  epoch {ep+1}: validation PR-AUC {ap:.4f}")
        if ap > best_ap: best, best_ap = copy.deepcopy(m), ap
    return best

def run(parts, column, fit, name):
    y = {k: v.y.values for k, v in parts.items()}
    vec, X, vec_time = vectorize(parts, column)
    t = time.time(); model = fit(X, y); train_time = vec_time + time.time() - t
    s_val = model.predict_proba(X["validation"])[:,1]
    thr = best_threshold(y["validation"], s_val)
    texts = parts["test"][column]
    t = time.time(); s = model.predict_proba(vec.transform(texts))[:,1]; infer = (time.time()-t)/len(texts)*1000
    res = evaluate(y["test"], s, thr)
    res.update({"val PR-AUC": average_precision_score(y["validation"], s_val),
                "train time, s": train_time, "inference, s per 1000": infer})
    print(name, {k: round(v,4) for k, v in res.items()})
    return res, s

res_lr, s_lr = run(team, "canon", fit_lr, "LogReg")
res_mlp, s_mlp = run(team, "canon", fit_mlp, "MLP")

cols = ["PR-AUC","F1","precision","recall","FPR","train time, s","inference, s per 1000"]
baseline = pd.DataFrame({"TF-IDF + LogReg": res_lr, "TF-IDF + MLP": res_mlp}).T[cols].astype(float)
print(baseline.round(4).to_string())
print("\nshare of phishing in test (PR-AUC of a random guess):", round(team["test"].y.mean(), 3))
RESULTS["baselines"] = {"LogReg": res_lr, "MLP": res_mlp}
