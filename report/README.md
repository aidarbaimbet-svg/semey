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

## Team report: `main.tex`
`main.tex` assembles the whole report in the order required by the assignment (Abstract, Introduction, Data, Method, Results, Leakage experiment, Discussion and limitations, Conclusion, References, Appendix A, Appendix B). Upload the `report/` folder to Overleaf and compile `main.tex` (pdflatex, twice).
- Part A: `partA_main.tex` (Data, Method: cleaning and splits) and `partA_appendix.tex` (Fig. A1-A9). `partA_sections.tex` still compiles both alone (`partA_preview.tex`).
- Part B: `partB_method.tex`, `partB_results.tex`, `partB_discussion.tex`, `partB_appendix_task3.tex`, `partB_appendix_task5.tex`; `partB_sections.tex` inputs all of them (`partB_preview.tex`).
- Part C: add `partC_method.tex` (Method subsection on the MLP), `partC_leakage.tex` (body of the Leakage experiment section; the `\section` heading is already in `main.tex`, label `sec:leakage`), `partC_appendix_task4.tex` and `partC_appendix_task6.tex` (Appendix A figures, same style as `partB_appendix_task3.tex`). `main.tex` includes them automatically; until they exist a framed placeholder is shown.
- Shared, DRAFT for the whole team: Abstract, Introduction and Conclusion in `main.tex`; Appendix B in `appendixB.tex`.
- Page limit: 4-6 pages without references and appendices. Check the page count after Part C is added and shorten if needed.
