# Log

Newest first. One entry per working day: what was done, what surprised us, what is next.

## 2026-12-25

**Paper 6**
- We had worked out from the published scores how the labels must look. Compared that with the official file from UCI: all 764,137 labels are identical.

**Paper 4**
- Downloaded the 2017 release and checked its SHA-256. The model the authors trained is in the archive.
- Rewrote the feature code to handle 500 files at once. Checked it against the authors' code on 500 files: identical. All 800,000 labelled files take about a minute.
- The authors' model gives the numbers in the paper. So does our own training.
- The best single question is "is it a library?". It is right for 78.5% of the test files, so looked at false alarms per kind of file: 0.01% for libraries, 0.39% for programs.
- The limit in the paper is exactly the 0.1% point on the test files. Extension: pick it on the month before, with 8 trainings. False alarms then swing between 0.03% and 0.31%.

**Next**
- Compare the MalMem CSV with the official download, which needs a web form.

## 2026-12-24

**Paper 1**
- Ran the extension for all 15 families. 13 are caught completely, Transponder 97.5%, Reconyc 99.6%.
- Checked the 60 Transponder dumps the forest misses: they are exactly the 60 with 392 Windows services.
- Wrote the claims table and the report.

**Paper 2**
- Downloaded the main RanSAP part (Windows 7, 250 GB SSD, 261 runs, 11 GB) and computed the five features.
- Random Forest gets 0.959 mean F1 on 12 classes when single windows are split into folds, which is the paper's figure. Splitting whole runs drops it to 0.930.
- Ran the harder tests: new ransomware builds, Windows Server 2008 R2 and BitLocker. All three land close to the paper.
- One Random Forest of 10 trees moves a lot with its seed on BitLocker (0.239 to 0.398), so scores there are averages over 10 seeds.
- Extension: read the RansomGuard sensor code and dropped the features it cannot see. Disk position turned out not to matter for a new Windows version.
- Wrote the claims table and the report.

**Paper 3**
- The official ASCAD zip is 4.2 GB on a host we could not reach. Took the three small files from a public GitHub repository instead. Their SHA-256 values are the ones ANSSI prints.
- Checked the data first: labels are right, there is only one key in the whole database, and the shifted files are exact moved copies.
- Template attack: 314 traces with no shift, 4,772 with shift 50, fails with shift 100. Same pattern as the paper.
- MLP with 3 seeds and no shift: 3,901 traces, 3,328 traces, and not found. It fails with shifts.
- The paper's CNN takes about 5 hours per run without a GPU. A copy 4 times narrower never learned anything, even with no shift.
- So tested the networks the authors trained and published. Their CNN needs 441 traces with no shift and gets close but not there with shifts (rank 4.8 and 15 after 5,000 traces).
- Extension: lined the traces up by sliding an average trace along each one. The template attack then needs 309 and 299 traces at shifts 50 and 100.
- Wrote the claims table and the report.

**Paper 5**
- Picked more papers: DAA for ransomware (5), Kitsune (6), small side-channel CNNs (7), FiFTy (8) and DeepLog (9).
- Only the first 256 bytes of a file matter here, so wrote `remote_zip.py` calls that read just those bytes from zip files on the web. 100 govdocs1 archives and 59 NapierOne sets.
- Accuracy 99.87%. False alarms are almost the same files as in the paper (12 PS, 12 SWF, 1 PDF). More misses: 68 against 5.
- Checked the misses. Jigsaw left 9 of its 10 missed files untouched (same CRC as the originals). Phobos leaves readable content after its zeros.
- Extension: 22 newer families. Cerber, Cuba, TeslaCrypt, Black Basta and RansomEXX get past it.

**Paper 6**
- The authors' Python code would need hours for 764,137 packets. Rewrote the feature part with numba (13 seconds) and checked it against their output on the first 15,000 packets.
- Their code gives 100 features, the paper says 115.
- Got the numbers of the 2022 re-test (Arp et al.) for Kitsune and for the simple packet count.
- Looked at what Kitsune misses. It is mostly normal traffic from other devices, which goes on at the same rate after the infection. With better labels Kitsune beats the packet count, and a rule that counts addresses per sender does as well as Kitsune.

**Paper 7**
- The full paper is behind a bot check, so worked from the abstract, the authors' code and papers that quote it.
- The authors' three trained networks load and work: 94, 147 and 139 traces.
- Our own training of the smallest one failed 4 times out of 4 with their learning rate, and worked 3 times out of 5 with a lower one.
- Extension: lined up the shifted traces and gave them to the smallest network. 107 and 115 traces, better than the networks made for those shifts. The first try failed because the gaps were filled with a repeated value. The average trace works.

**Paper 8**
- The trained networks are inside the authors' PyPI package. Took the weights out and checked the outputs against the old Keras code: identical.
- Six scenarios on 6,468 blocks from govdocs1. "JPG or not" and "11 groups" match the paper, the others are lower. The mix of file types decides the score, and the paper does not give its mix.
- Extension: 1,600 blocks from ransomware-encrypted files. FiFTy calls them 7z or HEIC. A small classifier on its probabilities tells encrypted from compressed blocks in 90% of cases, chi-square in 78%.

**Paper 9**
- Used the session files from a public re-implementation. The normal session counts are the paper's.
- Six training runs (10 and 100 rounds, three seeds each): F1 0.83 to 0.96. The paper reports 0.96, and its own counts give 0.953.
- Extension: five counting rules. "Some key occurs more or less often than ever before" gets F1 0.987 and ignores the order of the lines.
- Found out that Landauer et al. (2023) already showed the same kind of thing, so the report says so.

## 2026-12-23

- Set up the repo.
- Paper 1: the official download needs a web form, so used two public copies. Their SHA-256 is the same.
- Feature count: 55 numeric columns in the CSV, 58 in the paper. The three API hook features are missing.
- Class balance: 29,298 benign and 29,298 malware.
- Random Forest baseline: 99.99%. Too good, so looked for a leak and found the service count.
