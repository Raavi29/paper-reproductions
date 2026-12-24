# Claims table: Carrier et al., ICISSP 2022

"Detecting Obfuscated Malware using Memory Feature Engineering", T. Carrier, P. Victor, A. Tekeoglu, A. H. Lashkari. DOI [10.5220/0010908200003120](https://doi.org/10.5220/0010908200003120), [free PDF](https://www.scitepress.org/Papers/2022/109082/109082.pdf).

Page numbers are the printed ones and came from an automated read of the PDF, so they may be off by one. UNKNOWN means the paper does not say.

| # | What the paper says | Where | What we found | Status |
|---|---|---|---|---|
| 1 | The stacked model reaches 99.00% accuracy and 99.02% F1 | Abstract, p. 177; Table 4, p. 185 | 99.99% accuracy and F1 | Reached, and higher than printed |
| 2 | Best stack is Naive Bayes + Random Forest + Decision Tree, joined by Logistic Regression | Table 4, p. 185 | It is our best stack too. The other three finish in a different order | Winner holds |
| 3 | Random Forest alone gets 0.97, Decision Tree 0.97, KNN 0.95, Naive Bayes 0.92, SVM 0.90, linear perceptron 0.60 | Table 3, p. 185 | 0.9999, 0.9998, 0.9989, 0.9917, 0.9853, 0.9889 | Not matched: all ours are higher |
| 4 | The best stack beats every single model | Tables 3 and 4, p. 185 | Random Forest alone ties the best stack | Does not hold on the public file |
| 5 | The extractor produces 58 features, 26 of them new | Section 3.2, p. 182 | The CSV has 55 | 3 are missing: the API hook features in Table 1 (`nhooks`, `nhookInLine`, `nhooksInUsermode`) |
| 6 | 58,596 rows, half benign and half malware | Section 4.1, p. 183 | 58,596 rows, 29,298 each | Holds |
| 7 | 2,916 malware files in 15 families, 10 dumps each | Table 2 and Section 4.2, p. 184 | 2,906 file names in 15 families, 10 dumps in the typical case | Close; some family counts differ |
| 8 | Benign rows were oversampled with SMOTE to balance the classes | Section 4.2, p. 184 | At most 2,422 of the 29,298 benign rows can be direct measurements | Holds, and it matters (see the report) |
| 9 | About 0.008 milliseconds per sample | p. 186 | Table 5 on the same page says 0.4 s for 50 samples, which is 8 ms each. Our stack takes 0.007 ms per row | The two numbers differ by 1,000 times. Ours agrees with the text, not the table |
| 10 | How the data was split into training and test | not stated | We used a random 80/20 split | UNKNOWN |
| 11 | Feature scaling and model settings | not stated | We used no scaling and scikit-learn defaults | UNKNOWN |
| 12 | False alarm rate | not stated | 0.02% on the random split | UNKNOWN |
