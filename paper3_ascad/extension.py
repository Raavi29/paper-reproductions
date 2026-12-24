"""Extension: is a CNN needed for shifted traces, or is lining them up enough?

Runs the plain template attack (10 PCA numbers) before and after align.py.
The MLP version of the same question is `networks mlp 100 --realign`.
"""
from pathlib import Path

from common import save_json
from paper3_ascad.align import realign
from paper3_ascad.attack import summary
from paper3_ascad.data import load
from paper3_ascad.template import template

OUT = Path(__file__).parent / "results" / "realigned_template.json"


def attack_with_template(prof, attack):
    model = template(10).fit(prof["x"], prof["y"])
    return summary(model.predict_log_proba(attack["x"]), attack)


def run():
    results = {}
    for desync in (0, 50, 100):
        prof, attack = load(desync)
        results[f"desync{desync}"] = {"as_is": attack_with_template(prof, attack)}
        if desync:
            prof, attack, grade = realign(prof, attack)
            results[f"desync{desync}"]["alignment"] = grade
            results[f"desync{desync}"]["realigned"] = attack_with_template(prof, attack)
        print(desync, results[f"desync{desync}"], flush=True)
    return results


if __name__ == "__main__":
    save_json(OUT, run())
