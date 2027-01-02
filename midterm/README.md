# URL-only phishing detection under time and domain shift

Deep Learning in Cybersecurity, research project. Data: PhreshPhish URLs (CC BY 4.0).

## Run (from this folder)
```
pip install -r requirements.txt
python get_phreshphish_urls.py
python src/step3_audit_errors.py
```
The last command runs all steps. For the notebook, copy `phreshphish_urls.csv.gz` into `notebooks/`.

## Team
| Member | Responsible for |
| --- | --- |
| Baimbet Aidar | Steps 1-2: research question, data, cleaning, split |
| Torekhan Zhasulan | Step 3: baselines |
| Daurenov Adilzhan | Steps 4-6: notebook, slides, leakage audit, error analysis |

AI use: Claude (Anthropic) was used for code, experiments, error grouping and drafting. See the report.

## Data file
SHA-256 `8ba85be1a28ddb18a12e9d82305d9913cabf694200c528c8e88da25369aeccfc`. The split files in `splits/` stay fixed for the Endterm.
