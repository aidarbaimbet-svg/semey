# Appendix B: contributions and AI disclosure

| member | parts | files | commits (hash) |
|---|---|---|---|
| A: Baimbet Aidar | 1.1-1.3: shortcut, domain split, TF-IDF baseline, format check, char-CNN, test evaluation; report Section 2.1-2.3 | `a2_common.py`, `url_model.py`, `part1_phishing.ipynb` (1.1-1.3), `models/url_*`, `report/part1.html` | `6cb2d74` |
| B: Daurenov Adilzhan | 2.1-2.4: sample, block split, seen/unseen, count baseline, LSTM, order test, explained blocks; report Section 3 | `log_model.py`, `part2_logs.ipynb`, `models/log_*`, `report/part2.html` | `34b4361`, `ee4c597`, `dc779b2` |
| C: Torekhan Zhasulan | 1.4 red team; 3.1-3.2: `predict.py`, forecast, CISO brief; README, abstract, introduction, discussion, appendices, PDF | `redteam_urls.csv`, `predict.py`, `part3_handover.ipynb`, `README.md`, `report/main_front.html`, `report/part1_redteam.html`, `report/part3.html`, `report/build_report.py`, `report/make_screenshots.py` | `bbba44e`, `090b893`, `277730b`, `860ec72` |

Every member ran all three notebooks on their own laptop and can explain and change every part of the code.

Reused code, data and models: PyTorch, scikit-learn, pandas, matplotlib; PhiUSIIL Phishing URL Dataset (Prasad and Chandra, 2024); Loghub HDFS_v1 (Xu et al., 2009; Zhu et al., 2023). No pretrained model was used.

Generative AI use (allowed only if announced by the instructor for this assignment):

- Tool: Claude (Anthropic), used through Claude Code.
- Purpose: drafting and debugging the code of the notebooks, `predict.py` and the helper modules, drafting the report text, and rendering the Appendix A screenshots from the executed notebooks.
- What we verified ourselves: all three notebooks were re-run top to bottom; every number in the report was compared with the notebook outputs and the files in `outputs/`; the red-team URLs were checked to use made-up domains that were never opened. Each member also checked their own part by hand.
