# Steps 1-2
**Question:** how much performance does a URL-only phishing detector lose when evaluation is time-ordered and domain-disjoint and formatting shortcuts are removed?
**Hypothesis:** compared with a random split, PR-AUC drops and FPR rises noticeably. **Main metric:** PR-AUC.

- Rows: 666,315 raw, 654,340 after cleaning
- Train / validation / test: 201,690 / 35,665 / 166,541
- Duplicate URLs and shared domains between train and test: 0
