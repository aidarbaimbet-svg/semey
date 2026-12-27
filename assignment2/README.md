# DLC Assignment 2: Operation Night Shift

**Course:** Deep Learning in Cybersecurity (DLC), Weeks 3-4.
**Team:** semey (Baimbet Aidar, Daurenov Adilzhan, Torekhan Zhasulan).

We built two detectors for a SOC:

- a **character-level CNN** that flags phishing URLs (PhiUSIIL);
- an **LSTM** that flags anomalous HDFS blocks from their log-event sequence (Loghub HDFS_v1).

We then attacked the URL model with our own red-team URLs and packaged both models in `predict.py`.

Labels everywhere: **1 = phishing / anomaly, 0 = legitimate / normal**. Seed 42. Every setting, epoch and threshold is chosen on validation, and each test split is scored once.

## 1. Datasets (not included)

Download both datasets yourself and place them like this (or set the environment variables `PHIUSIIL_CSV` and `HDFS_DIR`):

```
assignment2/
  data/
    PhiUSIIL_Phishing_URL_Dataset.csv        # UCI id 967; the file's label 1 = legitimate (inverted in the code)
    HDFS_v1/                                 # from HDFS_v1.zip -> preprocessed/
      Event_traces.csv
      anomaly_label.csv
      HDFS.log_templates.csv
```

URLs are treated as strings only. Nothing from the data or the red-team list is opened, visited or resolved.

## 2. Setup and run order

```bash
pip install -r requirements.txt        # Python 3.10+, CPU only
# run from the assignment2 folder, in this order (each notebook top to bottom):
jupyter nbconvert --to notebook --execute --inplace part1_phishing.ipynb   # ~5 min: split, TF-IDF, CNN, red team
jupyter nbconvert --to notebook --execute --inplace part2_logs.ipynb       # ~7 min: sample, split, counts, LSTM, order test
jupyter nbconvert --to notebook --execute --inplace part3_handover.ipynb   # <1 min: predict.py, forecast, CISO brief
python report/make_screenshots.py      # Appendix A images (needs Google Chrome)
python report/build_report.py          # report/DLC_A2_semey_report.pdf
```

`part3_handover` needs the models and outputs of parts 1 and 2. Times are measured on a Ryzen 7 4800H laptop CPU.

## 3. Prediction tool

```bash
python predict.py redteam_urls.csv outputs/redteam_urls_scored.csv
python predict.py outputs/test_blocks_20.csv outputs/test_blocks_20_scored.csv
```

- **Input:** a CSV with a column `url` (CNN) or `events` (LSTM; `E5 E22 E5 ...` or `[E5,E22,E5]`).
- **Output:** the same rows plus `score` (0-1) and `alert` (1 if the score is at least the validation threshold stored in `models/*_meta.json`).

## 4. Files

| path | content | author |
|---|---|---|
| `a2_common.py` | paths, seeds, metrics, threshold rule (max F1 on validation), training loop with early stopping | A |
| `url_model.py` | URL normalisation, character vocabulary and encoding, `CharCNN` | A |
| `log_model.py` | event parsing, vocabulary and encoding, `LogRNN` (LSTM/GRU with `pack_padded_sequence`) | B |
| `part1_phishing.ipynb` | 1.1 shortcut, 1.2 domain split + TF-IDF + format check, 1.3 CNN, 1.4 red team | A (1.1-1.3), C (1.4) |
| `part2_logs.ipynb` | 2.1 sample/split/seen-unseen, 2.2 count baseline, 2.3 LSTM + order test, 2.4 three blocks | B |
| `part3_handover.ipynb` | 3.1 `predict.py` on both files, 3.2 forecast and CISO brief | C |
| `predict.py` | the prediction tool | C |
| `redteam_urls.csv` | 10 hand-written URLs (`url, intent, technique`), made-up domains | C |
| `models/` | `url_cnn.pt`, `url_cnn_meta.json`, `url_tfidf_lr.joblib`, `log_rnn.pt`, `log_rnn_meta.json`, `log_counts_lr.joblib` (thresholds inside the meta/joblib files) | A, B |
| `outputs/` | split manifests (`url_split_manifest.csv.gz`: row → split, `hdfs_split_manifest.csv.gz`: BlockId → split), test tables, scored files | A, B, C |
| `report/` | report sections (HTML, one file per author), figures, screenshots, build scripts, final PDF | all |
| `docs/CONTRIBUTIONS.md` | Appendix B: contributions with commit hashes, AI disclosure | all |

## 5. Main results (test splits, thresholds from validation)

| detector | PR-AUC | F1 | FPR | note |
|---|---|---|---|---|
| URL: TF-IDF char 3-5 + LogReg | 0.9995 | 0.9979 | 0.045% | unseen domains |
| URL: char-CNN | 0.9993 | 0.9982 | 0.040% | fooled by 9 of 10 red-team URLs |
| HDFS: event counts + LogReg | 0.9860 (unseen 0.9389) | 0.9827 | 0.082% | |
| HDFS: LSTM | 0.9979 (unseen 0.9837) | 0.9819 | 0.064% | shuffled order: PR-AUC 0.053 |

The URL scores rest on a dataset shortcut: every legitimate URL is a bare `https://www.` home page. Normalising the format costs the baseline 0.052 validation PR-AUC. See the report for details.
