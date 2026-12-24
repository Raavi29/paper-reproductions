# Claims table: Hirano et al., FSIDI 2022

"RanSAP: An open dataset of ransomware storage access patterns for training machine learning models", M. Hirano, R. Hodota, R. Kobayashi, Forensic Science International: Digital Investigation 40, 301314. DOI [10.1016/j.fsidi.2021.301314](https://doi.org/10.1016/j.fsidi.2021.301314), [free to read](https://www.sciencedirect.com/science/article/pii/S2666281721002390). Data: [github.com/manabu-hirano/RanSAP](https://github.com/manabu-hirano/RanSAP), CC BY-ND 4.0.

The web version has no page numbers, so locations are sections. The cells of Tables 10 to 13 are pictures we could not read, so those rows use the numbers given in the text. UNKNOWN means the paper does not say, or we could not find it.

F1 is the mean over classes. 12 classes = 7 ransomware + 5 normal programs. 2 classes = ransomware or normal. "Ours" is one Random Forest with seed 42 unless it says otherwise.

| # | What the paper says | Where | What we found | Status |
|---|---|---|---|---|
| 1 | Random Forest reaches 0.959 mean F1 on 12 classes (30 s of data, 5 folds) | Fig. 6, Section 4.3 | 0.959 when folds split windows, 0.930 when they split whole runs | Holds with window folds. The paper averages over disk groups, we used one disk |
| 2 | On 26 classes the best Random Forest score is 0.743 (one disk) and the best average is kNN with 0.729 | Fig. 6, Section 4.3 | Random Forest 0.731, kNN 0.773 | Close, and kNN wins here too |
| 3 | Train on half the files, test on the other half: 2-class F1 0.962 | Table 10, Section 5.1 | 0.983 | Close. The paper used four disks, we used one |
| 4 | New builds of known ransomware: 0.941 caught as ransomware | Table 11, Section 5.2 | 0.942 | Holds |
| 5 | Naming the family of those builds is much harder: WannaCry 0.830, Sodinokibi 0.343, Ryuk 0.067 | Table 11, Section 5.2 | 0.891, 0.322, 0.194 | Same pattern |
| 6 | Trained on Windows 7, tested on Windows Server 2008 R2: 2-class F1 0.818 | Table 12, Section 5.3 | 0.839 (0.836 average over 10 seeds) | Holds |
| 7 | On a BitLocker disk detection breaks down: 2-class F1 0.310, 12-class 0.055 | Table 13, Section 5.4 | 0.307 average over 10 seeds (0.239 to 0.398), 12-class 0.046 | Holds |
| 8 | Accuracy is 0.503 when Sodinokibi runs next to office programs | Section 7 | We did not find these runs in the public folders | Not tested |
| 9 | Do the 5 folds split windows or whole runs? | not stated | We scored both | UNKNOWN |
| 10 | Are features scaled for kNN and SVM? | not stated | We scaled them | UNKNOWN |
| 11 | When does second 0 start in a log? | "after a sample was executed", Section 4.1 | We used the first disk access | UNKNOWN |
