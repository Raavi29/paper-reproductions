# Paper 1: malware detection from memory dumps

Carrier et al., "Detecting Obfuscated Malware using Memory Feature Engineering", ICISSP 2022. Full claims table: [claims.md](claims.md).

## The idea

Malware can hide its file on disk, but it has to unpack itself in memory to run. So the authors ran 2,916 malware files in a virtual machine, saved the memory 10 times per file, and turned each memory dump into a row of numbers with a tool called VolMemLyzer (how many processes, how many open handles, how many services, and so on). A model then learns to tell malware rows from normal rows.

## What we got

| Test | Accuracy | False alarms | Missed malware |
|---|---|---|---|
| Paper, stacked model | 99.00% | not reported | not reported |
| Ours, same stacked model, random split | 99.99% | not measured | not measured |
| Ours, Random Forest, random split | 99.99% | 0.02% | 0.00% |
| Ours, Random Forest, all dumps of a file kept on one side | 99.98% | 0.02% | 0.02% |
| Ours, one yes/no question: more than 390 Windows services? | 99.62% | 0.48% | 0.29% |

The headline claim is reached. The last row is the real finding.

## Why the score is too good

**One question beats the paper.** "Does this machine have more than 390 services?" scores 99.62%, above the paper's 99.00%. 93% of malware dumps have exactly 389 services, while 99.6% of normal rows have more than 390. Fifteen unrelated malware families are unlikely to all switch off the same few services. The likelier reason is that the normal dumps and the malware dumps came from machines set up slightly differently, so the model can learn which machine it is looking at. The paper does not say, so this is our reading of the data.

**Most of the normal rows were never measured.** The paper says it used SMOTE, which invents new rows by blending two real ones. There is a way to spot them: average DLLs per process times number of processes must give the total number of DLLs, and the same holds for handles. All 29,298 malware rows pass that check. Only 2,422 of the 29,298 normal rows do.

**Removing one clue does not fix it.** Random Forest still gets 99.97% with every service column removed, so other columns carry the same machine difference.

## Extension: a family the model has never seen

Train on 14 families, test on the 15th, repeat 15 times.

- 13 of 15 families: 100% caught by the stacked model and by Random Forest.
- Transponder: 97.5% caught. Reconyc: 99.6%.

That looks like great generalisation, but the one-question rule gets nearly the same numbers (97.5% on Transponder, 99.4% on Reconyc, at least 99.7% on the rest). On Transponder, the 60 dumps that Random Forest misses are exactly the 60 with 392 services, a count that is common on the normal side. So this test mostly shows that the model recognises the machine.

## What to take from it

- The number can be reproduced. It does not show that the method finds malware on a machine it has not seen.
- To test that, you need normal and malware dumps from the same machine image, no invented rows in the test set, and a second machine to test on.
- For RansomGuard: record benign and attack runs on the same VM snapshot, and always try a one-question rule first. If it wins, the data is leaking.

## Limits of this reproduction

- The official download sits behind a form, so the data came from two public GitHub copies with the same SHA-256. Compare it with the official file when you have it: `python -m paper1_malmem.data path/to/file.csv`.
- The paper does not give its split, scaling or settings. We used a random 80/20 split, no scaling and scikit-learn defaults.
- Our single models score well above the paper's Table 3 (Random Forest 0.9999 against 0.97). We could not explain the gap. The first author's thesis reports a much smaller dataset (8,996 rows), so the published file may not be the one behind the table.
- Normal rows have no file or session name, so we cannot rule out near copies of the same normal session on both sides of a split.

## Run it

```
python -m paper1_malmem.check_data
python -m paper1_malmem.baseline
python -m paper1_malmem.reproduce      # about 2 minutes
python -m paper1_malmem.extension      # about 3 minutes
```
