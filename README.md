# DLC Assignment 1: Leakage-Free Data Preparation and MLP-Based Intrusion Detection

**Course:** Deep Learning in Cybersecurity (DLC), Weeks 1-2  |  **Dataset:** CIC-IDS2017 (`MachineLearningCSV`)
**Team:** semey  |  **Members:** Baimbet Aidar, Daurenov Adilzhan, Torekhan Zhasulan

## What this project is about

Network intrusion detection papers often report near-perfect scores. A large part of that comes from **data leakage**: the same traffic record (or a copy of it) ends up in both the training and the test set, or the preprocessing is fitted on data the model should never have seen. This project builds the whole pipeline **without leakage**, trains models on it, and then shows how much a careless pipeline would inflate the results.

The task is binary: **BENIGN (0)** versus **attack (1)**, on the 8 daily CSV files of CIC-IDS2017 (2,830,743 flows, 78 features plus a label).

```mermaid
flowchart LR
    A[8 raw CSVs] --> B[Task 1: audit]
    B --> C[Task 2: clean columns, values, labels]
    C --> D[remove duplicates and conflicting rows]
    D --> E[stratified 70/15/15 split, seed 42]
    E --> F[preprocessing fitted on train only]
    F --> G[Task 3: baselines]
    F --> H[Task 4: MLP]
    G --> I[Task 5: one-time test evaluation]
    H --> I
    A --> J[Task 6: naive pipeline vs clean pipeline]
    I --> J
```

The order matters: columns first, then duplicates, then the split, and only then anything that learns from data (imputation, scaling, feature selection).

## The six tasks

| # | Task | Notebook | Participant | Status |
|---|---|---|---|---|
| 1 | Data audit: duplicates, conflicting labels, NaN/Inf, negative values, broken labels | `01_data_audit.ipynb` | A | done |
| 2 | Cleaning, leakage-free 70/15/15 split, preprocessing fitted on train only | `02_cleaning_splits.ipynb` | A | done |
| 3 | Baselines: logistic regression and a tree-based model, tuned on validation | `03_baselines.ipynb` | B | done |
| 4 | PyTorch MLP (3 seeds, early stopping on validation PR-AUC) | `04_mlp.ipynb` | C | done |
| 5 | Test evaluation (test set scored once), confusion matrix, per-attack recall, error analysis | `05_evaluation.ipynb` | B | done |
| 6 | Leakage demonstration: naive pipeline against the clean one | `06_leakage.ipynb` | C | done |

Deliverables: the notebooks above, the report (`report/`), this README, and the contribution statement (`docs/CONTRIBUTIONS.md`).

## Part A results (Tasks 1 and 2)

| step | result |
|---|---|
| Raw data | 2,830,743 rows, 78 features, attack share 19.70% |
| Exact duplicates | 331,200 rows (11.70%) |
| Conflicting duplicates (same features, different label) | 719 feature vectors in 7,144 rows |
| Missing and infinite values | 1,358 NaN cells (`Flow Bytes/s`) and 4,376 Inf cells (in 2,867 rows) |
| Negative values | 2,446,321 cells in 13 columns |
| Constant columns / identical columns | 8 / 14 |
| Broken labels | 3 web-attack labels (2,180 rows) with a damaged character |
| After cleaning | 2,199,160 rows (-22.3%), attack share 15.287% |
| Features entering the model | 74 (63 after dropping copies and `Destination Port`, plus 12 negative-value flags, minus 1 constant) |
| Split (stratified, seed 42) | train 1,539,412 / validation 329,874 / test 329,874, attack share 15.287% in each |
| Overlap of feature hashes between splits | **0 / 0 / 0** (train-val, train-test, val-test) |

Rare classes in the test set: Heartbleed 1, SQL Injection 3, Infiltration 4 flows. Per-class recall on them is therefore not statistically meaningful and is reported as counts.

Known limitation, checked separately: after median imputation, a few raw vectors that differed only in NaN/Inf cells become identical. 322 test rows (0.098%) have an identical processed row in train; the labels agree in all 322 cases.

## Part B results (Tasks 3 and 5)

Baselines are tuned on validation PR-AUC (tuning subsample of 200,000 training rows, final models trained on the full training set). Every model gets one threshold, maximum F1 on validation, applied unchanged to the test set, which is scored once in `05_evaluation`.

| model | chosen hyperparameters | validation PR-AUC | test PR-AUC | test F1 | test FPR | missed attacks / false alarms (test) |
|---|---|---|---|---|---|---|
| Logistic regression | `class_weight=balanced`, C = 100 (alpha = 0.01) | 0.97737 | 0.97589 | 0.93584 | 1.234% | 3,048 / 3,448 |
| HistGradientBoosting | learning rate 0.05, 63 leaves, 200 trees, `l2_regularization=1` | 0.99992 | **0.99994** | **0.99715** | **0.056%** | **132 / 156** |
| MLP (Task 4, mean of 3 seeds) | see `04_mlp` | 0.99961 | 0.99961 ± 0.00002 | 0.99407 ± 0.00019 | 0.075% | 387 / 210 |

- Best model: **HistGradientBoosting**; it is also the cheapest to train (0.8 min, against about 7 min per MLP seed). Inference: 1.5 / 25 / 30 ms per 10,000 flows (LogReg / HGB / MLP, same CPU).
- `l2_regularization=1` is required: with the default 0 the boosting diverges on the full training set (validation PR-AUC falls to 0.945; notebook `03`, section 4b).
- Hardest family: Bot (HGB 160 / 219 detected). The missed flows are tiny connection fragments (median 2 forward packets, no payload) that all three models miss.
- The test set has 50,427 attacks among 329,874 flows; a detector that never alarms already scores 84.71% accuracy.

## Repository layout

| path | content |
|---|---|
| `common.py` | shared helpers: loading, label repair, row hashing, seeds, split loading, metrics, pipeline functions |
| `01_data_audit.ipynb`, `02_cleaning_splits.ipynb` | Part A notebooks, committed with outputs |
| `03_baselines.ipynb` ... `06_leakage.ipynb` | Parts B and C, added in their own commits |
| `report/tables/` | result tables written by the notebooks (`task3_*_search.csv`, `task5_test_metrics.csv`, `task5_recall_per_label.csv`) |
| `artifacts/` | small result files (committed): `split_manifest.csv.gz`, `audit_table.csv`, `audit_per_day_label.csv`, `preprocess_meta.json`. Large files such as `data_splits.npz` and the fitted pipeline are generated locally and not committed |
| `report/` | LaTeX sections of the report, figures, Appendix A screenshots |
| `docs/` | contribution statement, git workflow, GitHub setup guide |
| `run_partA.ps1` | Windows script that unpacks the dataset, installs requirements and runs notebooks 01 and 02 |
| `data/` | the dataset (**never committed**) |

## Setup

1. Python 3.10 or newer, then `pip install -r requirements.txt` (PyTorch is only needed for Tasks 4-6).
2. Download `MachineLearningCSV.zip` and `MachineLearningCSV.md5` from the official CIC-IDS2017 page (folder `CIC-IDS-2017/CSVs`). Do not use `GeneratedLabelledFlows.zip` or the PCAP files.
3. Check the archive: `md5sum MachineLearningCSV.zip` (Windows: `certutil -hashfile MachineLearningCSV.zip MD5`) and compare with the `.md5` file. Expected: `4f83860afbf29cac8163854095bf6cf7`.
4. Unzip the 8 CSV files into `data/MachineLearningCSV/`. If the archive unpacks into a folder called `MachineLearningCVE`, set the environment variable `CICIDS_DIR` to that path.
5. The dataset is never uploaded to Moodle or to this repository.

## How to run

On Windows, `.\run_partA.ps1` does steps 2-4 above and runs both Part A notebooks with timing. Otherwise restart the kernel and run top to bottom:

`01_data_audit` -> `02_cleaning_splits` -> `03_baselines` -> `04_mlp` -> `05_evaluation` -> `06_leakage`

Notebook `02` writes `artifacts/`, which every later notebook reads. `05` and `06` read the MLP code from `04_mlp.ipynb`, so keep it in the same folder. Do not run the heavy notebooks in parallel.

`05_evaluation` needs the outputs of `03` (`artifacts/baseline_LogReg.joblib`, `baseline_HGB.joblib`, `baselines_meta.json`) and of `04` (`artifacts/mlp_seed42.pt`, `mlp_seed43.pt`, `mlp_seed44.pt`; MLP training times come from `artifacts/mlp_cost.json` or, if it is missing, from the saved output of `04_mlp.ipynb`). These files are not committed (`*.joblib`, `*.pt`): run `03` and `04` first, or copy them from the teammate who ran them.

## Reproducibility

- Seed 42 for NumPy, Python and scikit-learn (and PyTorch in later notebooks); MLP seeds 42, 43, 44.
- `artifacts/split_manifest.csv.gz` (row id, feature hash, split, day, label) rebuilds the splits exactly; notebook `02` verifies it against the raw data.
- `artifacts/data_splits.npz` also stores `rid_train/val/test` (raw row ids in the same order as `X_*`); load with `np.load(..., allow_pickle=True)`.
- `artifacts/preprocess_pipeline.joblib` needs `common.py` importable to load.
- Hardware (Participant A): 13th Gen Intel Core i7-13700H, 16 GB RAM, Windows 11 Pro; the GPU is not used in Part A. Run time measured with `run_partA.ps1` (Python 3.12.10): `01` 0.6 min, `02` 1.3 min.
- Hardware (Participant B): AMD Ryzen 7 4800H (8 cores), 16 GB RAM, Windows 11 Pro, CPU only, Python 3.14.7. Run times: `02` 1.8 min, `03` 5.2 min, `05` 0.5 min. The rebuilt split manifest is identical to Participant A's.
- Reference run (Linux container, 2 CPU cores, 7 GB RAM, no GPU): `01` about 0.5 min, `02` about 1.2 min, peak RAM about 4 GB.

## Decisions made in Part A

- **Order:** columns, then duplicates, then split. The 14 duplicate columns (for example `Fwd Header Length.1`) and `Destination Port` are removed before deduplication.
- **Conflicting duplicates** (same features, different labels): all such rows are dropped, because no label is trustworthy.
- **Labels:** the damaged characters in the three web-attack labels are repaired.
- **Negative values:** clipped at 0, with a `<column>_neg` flag column for each of the 12 columns used.
- **Preprocessing** (infinite to NaN, median imputation, signed log1p, constant-column removal, standard scaling) is a scikit-learn `Pipeline` fitted on the training set only.
- **float32:** numeric columns are read as float32, so "exact duplicate" means identical in float32 (331,200 rows; 308,381 if read as float64). The model only ever sees float32, so removing them is the safe choice.
- **`Destination Port`** is dropped: for 12 of 15 labels, one destination port carries 100% of the flows at the printed precision (table in `02`, step 1), so the model could learn the port instead of the behaviour.
- **Independence proof:** hashes of feature vectors do not overlap between train, validation and test.

## Team and contributions

| member | role | parts |
|---|---|---|
| A: Baimbet Aidar | data | Tasks 1-2, Data and Method sections, README |
| B: Daurenov Adilzhan | baselines and evaluation | Tasks 3 and 5 |
| C: Torekhan Zhasulan | MLP and leakage | Tasks 4 and 6 |

Names and commit hashes per member are in [`docs/CONTRIBUTIONS.md`](docs/CONTRIBUTIONS.md).

## References

- Sharafaldin, Lashkari, Ghorbani. *Toward generating a new intrusion detection dataset and intrusion traffic characterization.* ICISSP 2018.
- Engelen, Rimmer, Joosen. *Troubleshooting an intrusion detection dataset: the CICIDS2017 case study.* 2021.
- Arp et al. *Dos and don'ts of machine learning in computer security.* USENIX Security 2022.
