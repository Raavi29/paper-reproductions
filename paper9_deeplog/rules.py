"""Extension: how far do simple rules get on the same sessions?

Every rule learns from the same 4,855 normal sessions and has no neural
network, no settings to tune and no idea of what an attack looks like. A
session is abnormal when:

    new key       it contains a log key never seen in training
    length        it is shorter or longer than every training session
    new pair      two keys follow each other that never did in training
    new counts    how often each key occurs is a combination never seen
    count range   some key occurs more or less often than it ever did

    python -m paper9_deeplog.rules     # about 20 seconds
"""
from collections import Counter

from common import save_json
from paper9_deeplog.data import load
from paper9_deeplog.deeplog import RESULTS, score


def count_key(session):
    return tuple(sorted(Counter(session).items()))


def learn(train):
    keys = {k for s in train for k in s}
    shortest, longest = min(map(len, train)), max(map(len, train))
    pairs = {p for s in train for p in zip(s, s[1:])}
    counts = {count_key(s) for s in train}
    low = {k: min(s.count(k) for s in train) for k in keys}
    high = {k: max(s.count(k) for s in train) for k in keys}

    def outside_range(s):
        c = Counter(s)
        return any(k not in keys for k in c) or any(not low[k] <= c[k] <= high[k] for k in keys)

    return {
        "new key": lambda s: not keys.issuperset(s),
        "length": lambda s: not shortest <= len(s) <= longest,
        "new pair": lambda s: not pairs.issuperset(zip(s, s[1:])),
        "new counts": lambda s: count_key(s) not in counts,
        "count range": outside_range,
    }


def run():
    normal, abnormal = load("hdfs_test_normal"), load("hdfs_test_abnormal")
    results = {}
    for name, is_abnormal in learn(load("hdfs_train")).items():
        false_alarms = sum(map(is_abnormal, normal))
        missed = len(abnormal) - sum(map(is_abnormal, abnormal))
        results[name] = score(false_alarms, missed, len(abnormal))
        print(name, results[name])
    return results


if __name__ == "__main__":
    save_json(RESULTS / "rules.json", run())
