"""Train on some runs, test on others the model has never met (Section 5).

halves:    Table 10. Half the runs train, the other half test.
variants:  Table 11. Train on all Windows 7 SSD runs, test on 21 other builds
           of WannaCry, Ryuk and Sodinokibi. Only ransomware, so the number
           that matters is recall (how much of it is caught).
server:    Table 12. Same training data, tested on Windows Server 2008 R2.
bitlocker: Table 13. Same training data, tested on a BitLocker disk.

Settings from the paper: 90 s detection time, 10 s window, Random Forest.
Difference from the paper: it trains "halves" on all four disks. This uses
the 250 GB SSD only.

Extension: each test is repeated with fewer features, to see what a tool like
RansomGuard would lose. It watches system calls, so it never learns where on
the disk (LBA) a write lands.
"""
import sys
from pathlib import Path

from sklearn.metrics import f1_score, precision_score, recall_score
from sklearn.model_selection import GroupShuffleSplit

from common import SEED, save_json
from paper2_ransap.baseline import PART, forest
from paper2_ransap.data import FEATURES, load

OUT = Path(__file__).parent / "results" / "generalize.json"

FEATURE_SETS = {
    "all_five": FEATURES,
    "user_space": ["write_speed", "read_speed", "write_entropy"],
    "ransomguard_today": ["write_speed", "write_entropy"],
}
TESTS = {
    "halves": None,
    "variants": "extra/win7-250gb-ssd",
    "server": "extra/win2008r2-250gb-ssd",
    "bitlocker": "extra/win7ent_bl-250gb-ssd",
}


def half_by_run(table):
    splitter = GroupShuffleSplit(n_splits=1, test_size=0.5, random_state=SEED)
    train, test = next(splitter.split(table, groups=table["run"]))
    return table.iloc[train], table.iloc[test]


def seed_range(train, test, cols, seeds=10):
    """2-class F1 for 10 forests that differ only in their seed.

    With 10 trees the luck of the draw matters, so a gap between two feature
    sets only counts if it is bigger than this range.
    """
    scores = []
    for seed in range(SEED, SEED + seeds):
        model = forest().set_params(random_state=seed).fit(train[cols], train["class2"])
        scores.append(f1_score(test["class2"], model.predict(test[cols]), average="macro"))
    return {
        "min": round(float(min(scores)), 3),
        "mean": round(float(sum(scores) / seeds), 3),
        "max": round(float(max(scores)), 3),
    }


def evaluate(train, test, cols):
    out = {"class2_f1_over_10_seeds": seed_range(train, test, cols)}
    for target in ("class2", "class12"):
        pred = forest().fit(train[cols], train[target]).predict(test[cols])
        truth = test[target]
        out[target] = {"macro_f1": round(float(f1_score(truth, pred, average="macro")), 3)}
        if target == "class2":
            kw = {"pos_label": "ransomware", "zero_division": 0}
            out[target]["ransomware_recall"] = round(float(recall_score(truth, pred, **kw)), 3)
            out[target]["ransomware_precision"] = round(float(precision_score(truth, pred, **kw)), 3)
            benign = (truth == "benign").to_numpy()
            if benign.any():
                rate = (pred[benign] == "ransomware").mean()
                out[target]["false_alarm_rate"] = round(float(rate), 3)
        else:
            hit = truth.to_numpy() == pred
            out[target]["recall_per_class"] = {
                c: round(float(hit[(truth == c).to_numpy()].mean()), 3) for c in sorted(truth.unique())
            }
    return out


def run(names):
    base = load(PART)
    results = {}
    for name in names:
        train, test = half_by_run(base) if TESTS[name] is None else (base, load(TESTS[name]))
        results[name] = {"train_runs": train["run"].nunique(), "test_runs": test["run"].nunique()}
        for set_name, cols in FEATURE_SETS.items():
            results[name][set_name] = evaluate(train, test, cols)
            print(name, set_name, results[name][set_name], flush=True)
    return results


if __name__ == "__main__":
    save_json(OUT, run(sys.argv[1:] or TESTS))
