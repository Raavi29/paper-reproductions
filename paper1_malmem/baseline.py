"""Random Forest baseline, scored under three ways of splitting the data.

1. random split:  the usual 80/20 split of rows. The paper does not say how it
                  split the data, so this is our assumption.
2. sample split:  all ~10 dumps of one malware file stay on the same side.
3. measured rows: the sample split again, but every benign row that fails the
                  averages check (see data.intact_rows) is dropped first.

It also scores one single yes/no question about the number of Windows
services, to show how much of the task needs no malware knowledge at all.
"""
from pathlib import Path

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GroupShuffleSplit, train_test_split
from sklearn.tree import DecisionTreeClassifier

from common import SEED, save_json, score
from paper1_malmem.data import features, load

OUT = Path(__file__).parent / "results" / "baseline.json"


def random_split(df):
    return train_test_split(df, test_size=0.2, stratify=df["label"], random_state=SEED)


def sample_split(df):
    """Split by malware file, so no file has dumps on both sides."""
    splitter = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=SEED)
    train, test = next(splitter.split(df, groups=df["sample_id"]))
    return df.iloc[train], df.iloc[test]


def false_alarm_rate(test, pred):
    benign = (test["label"] == "Benign").to_numpy()
    return round(float((pred[benign] == "Malware").mean()), 4)


def missed_malware_rate(test, pred):
    malware = (test["label"] == "Malware").to_numpy()
    return round(float((pred[malware] == "Benign").mean()), 4)


def evaluate(model, train, test, cols):
    model.fit(train[cols], train["label"])
    pred = model.predict(test[cols])
    return {
        **score(test["label"], pred),
        "false_alarm_rate": false_alarm_rate(test, pred),
        "missed_malware_rate": missed_malware_rate(test, pred),
        "train_rows": len(train),
        "test_rows": len(test),
    }


def forest():
    return RandomForestClassifier(n_estimators=100, random_state=SEED, n_jobs=-1)


def one_question():
    return DecisionTreeClassifier(max_depth=1, random_state=SEED)


def run():
    df = load()
    cols = features(df)
    measured = df[(df["label"] == "Malware") | df["intact"]]
    service_cols = [c for c in cols if c.startswith("svcscan.")]
    no_services = [c for c in cols if c not in service_cols]

    results = {
        "rf_random_split": evaluate(forest(), *random_split(df), cols),
        "rf_sample_split": evaluate(forest(), *sample_split(df), cols),
        "rf_measured_rows_sample_split": evaluate(forest(), *sample_split(measured), cols),
        "rf_sample_split_without_service_counts": evaluate(
            forest(), *sample_split(df), no_services
        ),
    }

    stump = one_question()
    train, test = sample_split(df)
    results["one_question_service_count"] = evaluate(stump, train, test, ["svcscan.nservices"])
    results["one_question_service_count"]["threshold"] = float(stump.tree_.threshold[0])
    return results


if __name__ == "__main__":
    result = run()
    save_json(OUT, result)
    for name, row in result.items():
        print(name, row)
