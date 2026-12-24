# Claims table: Du et al., CCS 2017 (DeepLog)

"DeepLog: Anomaly Detection and Diagnosis from System Logs through Deep Learning", M. Du, F. Li, G. Zheng, V. Srikumar, ACM CCS 2017, 1285-1298. DOI [10.1145/3133956.3134015](https://doi.org/10.1145/3133956.3134015).

The data is the HDFS log, already split into sessions, from a public re-implementation: [github.com/wuyifan18/DeepLog](https://github.com/wuyifan18/DeepLog). UNKNOWN means the paper does not say, or we could not find it.

A false alarm is a normal session called abnormal. A miss is an abnormal session called normal.

| # | What the paper says | Where | What we found | Status |
|---|---|---|---|---|
| 1 | 4,855 normal sessions are enough for training | Table 3 | Same 4,855 sessions. Only 839 of them are different from each other | Holds |
| 2 | The test set has 553,366 normal and 15,200 abnormal sessions | Table 3 | 553,366 and 16,838. The extra 1,638 are the abnormal ones the paper puts next to its training part, and DeepLog does not train on them | Close, a slightly bigger test |
| 3 | DeepLog: 833 false alarms, 619 misses, F1 0.96 | Table 4, Section 5.1.3 | Same settings, 6 runs: F1 from 0.83 to 0.96. The paper's own counts give 0.953 | Only in our best run |
| 4 | Settings: last 10 keys, 9 guesses, 2 layers of 64 | Section 5.1.2 | We used the same | Followed |
| 5 | How long and with what batch size to train | not stated | We tried 10 and 100 rounds, with batches of 512 | UNKNOWN |
| 6 | The result "is not very sensitive" to the settings | Section 5.1.4 | With 5 to 12 guesses F1 moves between 0.66 and 0.97. The random start alone moves it by up to 0.13 | Does not hold for us |
| 7 | DeepLog beats PCA, invariant mining and N-grams | Table 4 | We did not run those. One of our five counting rules gets F1 0.987, above every result in that table | See the extension |
