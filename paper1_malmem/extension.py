"""Extension: can the model catch a malware family it has never seen?

For each of the 15 families: train on the other 14 plus 80% of the benign
rows, then test on every dump of the missing family plus the other 20% of the
benign rows. The same is done for the one-question rule, to see how much of
the result comes from malware behaviour and how much from the test machine.
"""
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

from common import SEED, save_json
from paper1_malmem.baseline import (
    false_alarm_rate,
    forest,
    missed_malware_rate,
    one_question,
)
from paper1_malmem.data import features, load
from paper1_malmem.reproduce import build

OUT = Path(__file__).parent / "results" / "leave_one_family_out.json"


def run():
    df = load()
    cols = features(df)
    benign = df[df["label"] == "Benign"]
    malware = df[df["label"] == "Malware"]
    benign_train, benign_test = train_test_split(benign, test_size=0.2, random_state=SEED)

    models = {
        "stack": (lambda: build("NB+RF+DT -> LR"), cols),
        "random_forest": (forest, cols),
        "one_question": (one_question, ["svcscan.nservices"]),
    }
    results = {}
    for family in sorted(malware["family"].unique()):
        unseen = malware["family"] == family
        train = pd.concat([benign_train, malware[~unseen]])
        test = pd.concat([benign_test, malware[unseen]])
        results[family] = {"rows": int(unseen.sum())}
        for name, (make, use) in models.items():
            pred = make().fit(train[use], train["label"]).predict(test[use])
            results[family][name] = {
                "caught": round(1 - missed_malware_rate(test, pred), 4),
                "false_alarm_rate": false_alarm_rate(test, pred),
            }
        print(family, results[family], flush=True)
    return results


if __name__ == "__main__":
    save_json(OUT, run())
