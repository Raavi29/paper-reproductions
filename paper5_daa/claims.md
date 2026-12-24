# Claims table: Davies et al., 2021 (Differential Area Analysis)

"Differential Area Analysis for Ransomware Attack Detection within Mixed File Datasets", S. R. Davies, R. Macfarlane, W. J. Buchanan, Computers & Security 108, 102377. DOI [10.1016/j.cose.2021.102377](https://doi.org/10.1016/j.cose.2021.102377), free copy at [arXiv 2106.14418](https://arxiv.org/abs/2106.14418).

Locations are sections and tables of the arXiv version. UNKNOWN means the paper does not say, or we could not find it. An "area" of 56 or less counts as encrypted unless a row says otherwise.

| # | What the paper says | Where | What we found | Status |
|---|---|---|---|---|
| 1 | Best accuracy 99.96%, reading 256 bytes with threshold 56 | Table 7 | 99.87% at the same setting | Holds, a little lower |
| 2 | Precision 99.69%, recall 99.94%, F1 99.82% at that setting | Tables 8, 9 and 10 | 99.69%, 99.15%, 99.42% | Precision is the same. Recall is lower, see row 4 |
| 3 | 27 false alarms: 14 PS, 12 SWF, 1 PDF | Table 11 | 25 false alarms: 12 PS, 12 SWF, 1 PDF | Holds, down to the file types |
| 4 | 5 encrypted files are missed | Table 11 | 68 missed: 34 Phobos, 32 NotPetya, 2 WannaCry | Does not hold on our files. We used 1,000 other files per family |
| 5 | "More than 99.96%" with only the first 192 bytes | Abstract | The paper's own Table 7 gives at most 99.957% there. We get 99.86% | The abstract rounds up its own table |
| 6 | Random data has 5.171 bits of entropy in its first 40 bytes | Table 2, Section 3.3.3 | 5.172 | Holds |
| 7 | 7z archives have 3.903 bits there | Table 6 | 3.935 | Holds |
| 8 | Types below 4.0 bits at 40 bytes are easy, so they are left out | Table 4 | We applied the same rule to our files | Followed. It drops JPG, GIF, PNG, DOC, XLS and TXT |
| 9 | Gzip files are left out because they look too random | Section 5 | 41.8% of gzip files are called encrypted | Holds, and shows a real weak spot |
| 10 | Phobos sometimes starts files with large blocks of zeros, so DAA ignores them | Section 5 | We jump over leading zeros when the first 64 bytes are all zero | Followed. The exact rule is UNKNOWN |
| 11 | DAA is "ransomware agnostic": it needs no knowledge of the strain | Section 6 | 17 of 22 other families are caught, 5 are mostly or fully missed | Only partly, see the extension |

The paper uses 84,308 files, 8,685 of them encrypted. We have 69,491 and 8,000. The ordinary files come from the same 100 govdocs1 archives. The difference is mostly that the authors converted old Office files to the new format, and we took 1,000 new Word and 1,000 new Excel files instead.
