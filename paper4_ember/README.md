# Paper 4: spotting malicious Windows programs without running them

Anderson and Roth, "EMBER: An Open Dataset for Training Static PE Malware Machine Learning Models", [arXiv 1804.04637](https://arxiv.org/abs/1804.04637), 2018. Full claims table: [claims.md](claims.md).

## The idea

EMBER describes 1.1 million Windows programs from 2017 and earlier. It has no programs in it, only facts about them: sizes, sections, imported functions, how often each byte occurs. Every file becomes a row of 2,351 numbers.

The paper trains **LightGBM** on them, a method that adds up 100 small decision trees. It learns from files up to October 2017 and is tested on files from November and December.

## What we got

| | AUC | Caught at 0.1% false alarms | Caught at 1% |
|---|---|---|---|
| Paper | 0.99911 | 92.99% | 98.2% |
| The model file the authors published | 0.99911 | 93.00% | 98.17% |
| Our own training | 0.99914 | 92.64% | 98.25% |
| Baseline: LightGBM on 10 general facts, such as the file size | 0.978 | 58.6% | 76.4% |

The paper holds up. The data does too: only 6 of the 200,000 test files have the same numbers as a training file.

An even simpler baseline is one yes/no question, "is it a library (DLL)?". It is right for 78.5% of the test files, because 77% of the good files are libraries and 80% of the malicious ones are not.

That matters for the headline number. At the 0.1% limit our model raises a false alarm on 0.01% of the good libraries, but on **0.39% of the good programs**. The authors' model does the same. On the files a user would double-click, false alarms are about four times as common as the average says.

## Extension: pick the limit before the test

A detector needs a limit: above this score, raise the alarm. The paper's limit, 0.871, is exactly where the authors' model reaches 0.1% false alarms on the test files. In real use nobody has those files yet.

So we did it in the order of real life. The model learns up to one month, gets its limit from the good files of the next month, and is then used on the months after that. We tried two plans: train once and keep the model, or retrain every month.

![Share of malicious files caught and share of false alarms, month by month](results/ageing.png)

- **The limit does not stay put.** We asked for 0.1% false alarms. With monthly retraining we got between 0.03% and 0.31%, and the model caught between 78% and 95%.
- **Closest to the paper's own test:** trained up to September, limit from October, used on November and December. It catches 93.8%, but with 0.18% false alarms, almost twice the target.
- **Retraining helps, but not at once.** From September on, the retrained model catches 2 to 9 points more than the one from March. From June to August it caught less than the old one, partly because its limits were stricter.

## What to take from it

- A false alarm rate from a paper is a best case if the limit came from the test files. Pick it on older files and report what happens next.
- Check the false alarm rate per kind of file. An average over many easy files hides the hard ones.
- One month of good files is not enough to fix a 0.1% limit for the next month.

Pendlebury et al. ([TESSERACT, USENIX Security 2019](https://www.usenix.org/conference/usenixsecurity19/presentation/pendlebury)) made the general point about time for Android malware. Here it is for the EMBER baseline, with the limit as the weak spot.

## Limits of this reproduction

- A 0.1% rate in one month means only 20 to 60 files, so small differences between months are noise. The swing from 0.03% to 0.31% is not.
- The mix of files changes from month to month in this data set, for example the share of libraries. Part of the swing comes from how the data was collected.
- We did not test the paper's neural network, MalConv. It needs the programs themselves, and those are not public.
- We did not use the 300,000 files without a label. The paper's model does not use them either.

## Run it

```
python -m paper4_ember.data         # 1.7 GB download, 9 GB unpacked, checks the SHA-256
python -m paper4_ember.features     # about 1 minute, writes 7.5 GB
python -m paper4_ember.train        # about 2 minutes
python -m paper4_ember.evaluate     # about 1 minute
python -m paper4_ember.ageing       # about 12 minutes
python -m paper4_ember.plot
```

`features.py` follows the [authors' code](https://github.com/elastic/ember) and gives the same numbers, so it is under the same licence, AGPL-3.0 ([text](LICENSE-AGPL-3.0.txt)). The data is under the MIT licence.
