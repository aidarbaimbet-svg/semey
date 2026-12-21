# report/

Part A (Participant A) of the report:
- `partA_sections.tex`: sections **Data** and **Method** plus **Appendix A** (Tasks 1-2). Paste into the team's IEEEtran file (`\documentclass[conference]{IEEEtran}`; needs `graphicx`, `booktabs`, `array`). It uses `\cite{sharafaldin2018, engelen2021}`; the entries are in `partA_refs.tex`. `arp2022` is for the Introduction.
- `partA_preview.tex`: tiny wrapper that compiles the sections alone (use it in Overleaf to check the layout).
- `figures/`: `fig_label_distribution.*` (main-text figure) and `A1...A9_*.png` (Appendix A screenshots: code cell + output + execution counter).
- `partA_preview_standin_layout.pdf`: layout preview built with a stand-in class, NOT the IEEE template. Page counts here do not apply.

Before submission: re-take the screenshots on your own machine if your run differs (numbers must match the report), keep the report to 4-6 pages without references and appendices, and fill in Appendix B.
Part B (Participant B), Tasks 3 and 5:
- `partB_sections.tex`: subsection **Classical baselines** (paste into Method), sections **Results** and **Discussion and Limitations**, and the Appendix A figures for Tasks 3 and 5. Figures are referenced with `\label`/`\ref`, so the appendix numbering follows wherever the team places them (Task 4 screenshots of Part C belong between Task 3 and Task 5).
- `partB_preview.tex`: wrapper that compiles the Part B sections alone.
- `figures/task5_confusion_matrix.png`, `figures/task5_recall_per_label.png` (main text), `figures/task3_hyperparameter_search.png`, `figures/task3_hgb_l2_stability.png` (optional), `A10...A14_*.png` (Appendix A screenshots of notebooks 03 and 05).
- `tables/`: CSV tables written by notebooks 03 and 05; every number in `partB_sections.tex` comes from them.
Part C (Participant C), Tasks 4 and 6:
- `partC_sections.tex`: subsection **MLP: model and training** (paste into Method, before Part B's "Classical baselines") and section **Leakage experiment** (paste after Results). Same IEEEtran setup; cites `arp2022`, `engelen2021` from `partA_refs.tex`.
- `partC_appendix_task4.tex` (6 figures, Task 4: `\input` after the Task 3 figures) and `partC_appendix_task6.tex` (5 figures, Task 6: `\input` after the Task 5 figures), inside the same Appendix A group. Figures are referenced with `\label`/`\ref`, so the numbering follows automatically.
- `partC_preview.tex`: wrapper that compiles the Part C sections alone.
- `figures/fig_mlp_learning_curves.png` (main text) and `A_task4_*.png`, `A_task6_*.png` (Appendix A screenshots of notebooks 04 and 06: code cell + output + execution counter).
- Every number in `partC_sections.tex` is printed by `04_mlp.ipynb` or `06_leakage.ipynb`.
