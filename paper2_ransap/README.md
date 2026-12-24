# Paper 2: spotting ransomware from disk activity

Hirano et al., "RanSAP: An open dataset of ransomware storage access patterns", FSIDI 2022. Full claims table: [claims.md](claims.md).

## The idea

Ransomware has to read your files and write them back encrypted, and that leaves a pattern on the disk. The authors put a thin layer under Windows (a hypervisor called BitVisor) that logs every disk read and write, then ran 7 ransomware samples and 5 normal programs. Every 10-second window becomes five numbers:

- write speed and read speed
- how spread out the writes and the reads are across the disk (variance of the LBA, the disk block address)
- how random the written data looks (entropy: near 1 means encrypted or compressed)

## What we got

| Test | Paper | Ours |
|---|---|---|
| Name the program, 12 classes, F1 | 0.959 | 0.959 |
| Ransomware or not, unseen runs, F1 | 0.962 | 0.983 |
| New builds of known ransomware, share caught | 0.941 | 0.942 |
| Different Windows version, F1 | 0.818 | 0.839 |
| BitLocker disk, F1 | 0.310 | 0.307 (average of 10 seeds) |

This paper reproduces well, including its bad news. On an encrypted disk everything written looks random, the entropy number stops helping, and the detector becomes useless.

**One thing to watch.** Windows that start one second apart share nine seconds of data. If the 5 folds split windows, near copies land on both sides. Keeping whole runs together lowers 0.959 to 0.930. The paper does not say which one it did. Our match with window folds is a hint, not proof, because the paper's 0.959 is an average over several disks and ours is one disk.

## Extension: what could RansomGuard compute?

RansomGuard has no hypervisor. It watches system calls inside Linux. We checked its sensor code (commit 09ec89d of `raavi29/ransomguard`):

| Feature | Possible without a hypervisor? | In RansomGuard now? |
|---|---|---|
| Write speed | Yes | Yes, it logs the bytes written per open file, with times |
| Read speed | Yes | No, it does not trace reads |
| Write entropy | Yes, by reading the file after the write | Yes |
| Spread of writes on disk | No. System calls give a place in a file, not on the disk | No |
| Spread of reads on disk | No, same reason | No |

So we removed features and ran the tests again. Each cell is the mean F1 for ransomware or not over 10 seeds, with the lowest and highest in brackets.

| Test | All five | Without disk position (3) | RansomGuard now (2) |
|---|---|---|---|
| Unseen runs, same machine | 0.981 (0.975 to 0.985) | 0.973 (0.969 to 0.978) | 0.941 (0.938 to 0.943) |
| Different Windows version | 0.836 (0.813 to 0.862) | 0.892 (0.877 to 0.904) | 0.875 (0.865 to 0.887) |

- Losing disk position costs very little on the same machine, and on a different Windows version the model does **better** without it. A likely reason is that file positions depend on how that one disk was filled.
- Adding read speed to RansomGuard is worth trying. It moves F1 from 0.941 to 0.973 on the same machine, and false alarms drop from 8.3% to 6.1% (seed 42).
- New builds are caught equally well by all three sets (94% to 95%). On BitLocker all three fail.

## What to take from it

- RansomGuard does not need a hypervisor to use this kind of signal.
- Never rely on entropy alone. RansomGuard sees data before disk encryption, so BitLocker-style encryption should not blind it the same way, but that needs its own test.
- Test on a machine the model was not trained on. The same-machine score hides the drop from 0.98 to 0.84.

## Limits of this reproduction

- Training uses one of the paper's four disks (Windows 7, 250 GB SSD, 261 runs). The other three are not done.
- RanSAP is Windows data logged at the disk. RansomGuard sees Linux system calls, where caching changes the timing. This shows which features carry the signal, not what score RansomGuard would get.
- Only 5 normal programs, so the false alarm rates say little about daily use.

## Run it

See the top of `data.py` for the download (about 32 GB unpacked for the parts used here).

```
export RANSAP_DIR=/path/to/ransap/dataset
python -m paper2_ransap.baseline      # about 30 seconds after the first load
python -m paper2_ransap.generalize    # about 30 seconds after the first load
```
