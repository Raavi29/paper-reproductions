# Log

Newest first. One entry per working day: what was done, what surprised us, what is next.

## 2026-12-24

**Paper 1**
- Ran the extension for all 15 families. 13 are caught completely, Transponder 97.5%, Reconyc 99.6%.
- Checked the 60 Transponder dumps the forest misses: they are exactly the 60 with 392 Windows services.
- Wrote the claims table and the report.

**Paper 2**
- Downloaded the main RanSAP part (Windows 7, 250 GB SSD, 261 runs, 11 GB) and computed the five features.
- Random Forest gets 0.959 mean F1 on 12 classes when single windows are split into folds, which is the paper's figure. Splitting whole runs drops it to 0.930.

## 2026-12-23

- Set up the repo.
- Paper 1: the official download needs a web form, so used two public copies. Their SHA-256 is the same.
- Feature count: 55 numeric columns in the CSV, 58 in the paper. The three API hook features are missing.
- Class balance: 29,298 benign and 29,298 malware.
- Random Forest baseline: 99.99%. Too good, so looked for a leak and found the service count.
