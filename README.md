# Paper reproductions

Rebuilding published results in security and forensics machine learning, on public data only. Each paper gets its own folder.

| # | Paper | Folder | Status |
|---|---|---|---|
| 1 | Carrier et al. 2022, malware detection from memory dumps | [paper1_malmem](paper1_malmem/README.md) | Done. 99.99% against the paper's 99.00%, but one yes/no question gets 99.62% |
| 2 | Hirano et al. 2022, RanSAP ransomware disk access patterns | [paper2_ransap](paper2_ransap/README.md) | Done on one of the four disks. Matches the paper closely (0.942 against 0.941 on new ransomware builds) |
| 3 | Prouff et al. 2018, ASCAD side-channel analysis | [paper3_ascad](paper3_ascad/README.md) | Done. Lining the traces up first lets the classic attack find the key in about 300 traces, where the authors' own CNN fails after 5,000 |
| 4 | Anderson and Roth 2018, EMBER malware data | [paper4_ember](paper4_ember/README.md) | Done. Same result as the paper (AUC 0.9991). With the alarm limit picked before the test, as in real use, false alarms swing between 0.03% and 0.31% instead of staying at 0.1% |
| 5 | Davies et al. 2021, Differential Area Analysis for ransomware | [paper5_daa](paper5_daa/README.md) | Done. 99.87% against the paper's 99.96%, but 5 of 22 ransomware families it never saw get through |
| 6 | Mirsky et al. 2018, Kitsune network intrusion detection | [paper6_kitsune](paper6_kitsune/README.md) | Done. Matches a published re-test (88.2% caught), and shows that the official attack labels also cover 63,257 normal packets |
| 7 | Zaid et al. 2020, small CNNs for side-channel attacks | [paper7_small_cnn](paper7_small_cnn/README.md) | Done. A network 3,900 times smaller than the one in Paper 3 finds the key in 94 traces. With traces lined up first, it also handles shifts it never trained on |
| 8 | Mittal et al. 2020, FiFTy for pieces of deleted files | [paper8_fifty](paper8_fifty/README.md) | Done with the authors' trained networks. Two of six scores match on outside data, the rest are lower. Files encrypted by ransomware come out as 7z archives and iPhone pictures |
| 9 | Du et al. 2017, DeepLog for system logs | [paper9_deeplog](paper9_deeplog/README.md) | Done. F1 between 0.83 and 0.96 depending on the random start (paper: 0.96). One counting rule gets 0.987 |

## Method for every paper

1. Read it three times: first for the idea, then for the method, then for what it leaves out.
2. Write a claims table (`claims.md`): each claim, where it is in the paper, what we found.
3. Get the data and check it before training anything.
4. Run a simple baseline.
5. Rebuild the paper's main result.
6. Add one extension the paper did not do.
7. Write a one-page report (`README.md` in the folder).

Rules: public datasets only, `SEED = 42` everywhere, exact package versions, and UNKNOWN when a paper does not say something.

## Setup

```
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest
```

Run every script from this folder, for example `.venv/bin/python -m paper1_malmem.baseline`. Data is downloaded, not stored here. What was done and when is in [LOG.md](LOG.md).
