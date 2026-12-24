# Paper 9: finding trouble in system logs

Du et al., "DeepLog: Anomaly Detection and Diagnosis from System Logs through Deep Learning", ACM CCS 2017. Full claims table: [claims.md](claims.md).

## The idea

A program writes log lines in a fairly fixed order. DeepLog treats that order like a language. Every kind of log line gets a number, its **log key**, and a network (an LSTM) reads the last 10 keys and guesses the next one. If the real next key is not among its 9 best guesses, something is wrong.

It trains on normal logs only, so it needs no examples of attacks or failures. The test data is the log of HDFS, a file system for large clusters. All lines about one block of data form one **session**, and engineers labelled each session normal or abnormal.

## What we got

The paper gives all its settings except how long to train, so we trained for 10 and for 100 rounds, each with three random starts.

| | False alarms | Missed | F1 |
|---|---|---|---|
| DeepLog in the paper | 833 | 619 | 0.96 |
| Ours, 10 rounds | 1,289 to 2,236 | 140 to 3,297 | 0.83, 0.95, 0.96 |
| Ours, 100 rounds | 478 to 574 | 1,508 to 4,067 | 0.85, 0.86, 0.94 |
| **Extension:** one counting rule, no training | 429 | 31 | **0.987** |

There are 553,366 normal and 16,838 abnormal test sessions.

We can reach the paper's number, but not reliably. The random start alone moves F1 by up to 0.13. Longer training gave fewer false alarms and mostly more misses. We did not find out why. Le and Zhang ([ICSE 2022](https://arxiv.org/abs/2202.04301)) also found that results on this data depend a lot on how the test is set up.

## Extension: is a network needed?

We wrote five rules. Each one learns from the same 4,855 normal sessions and has nothing to tune. A session is abnormal when:

| Rule | False alarms | Missed | F1 |
|---|---|---|---|
| It contains a log key never seen in training | 234 | 8,930 | 0.633 |
| It is shorter or longer than every training session | 74 | 10,563 | 0.541 |
| Two keys follow each other that never did before | 795 | 7,018 | 0.715 |
| How often each key occurs is a combination never seen | 2,255 | 0 | 0.937 |
| **Some key occurs more or less often than it ever did** | **429** | **31** | **0.987** |

The last rule beats every method in the paper's own table, DeepLog included, and beats all six of our DeepLog runs. It ignores the order of the lines completely, and order is the one thing DeepLog is built to learn.

The abnormal sessions here are not subtle. 7,908 of them contain a key that training never saw, in 6,177 more a key is missing or too rare, and in 2,722 a key comes too often. Only 31 look normal by count.

We are not the first to notice. Landauer, Skopik and Wurzenberger ([2023](https://arxiv.org/abs/2309.02854)) show that simple detectors do about as well as deep learning on this data and others like it. Our rule is another example, with the numbers next to our own DeepLog runs.

## What to take from it

- Before training a network on sequences, check whether counting is enough. Here it was.
- Run a network several times and report all the runs. Our best run alone would have read as "reproduced".
- A good score on HDFS says little about finding a careful attacker. These are system failures, and most of them are missing or repeated steps.

## Limits of this reproduction

- We tried five rules and one of them won. We show all five, because picking the best of five on the test data is a small advantage.
- We used sessions that someone else had already cut out of the raw log. The normal session counts match the paper exactly.
- We tested the log key part of DeepLog. It also has a part that checks the values inside log lines, and a part that builds workflows. We did not test those.

## Run it

```
python -m paper9_deeplog.deeplog                          # 100 rounds, about 10 minutes
python -m paper9_deeplog.deeplog --seed 43 --epochs 10    # about 1 minute
python -m paper9_deeplog.rules                            # about 20 seconds
```
