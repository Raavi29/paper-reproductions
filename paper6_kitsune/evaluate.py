"""Score Kitsune and two simple rules, first with the usual labels, then with better ones.

Usual labels: every packet after the infection counts as attack.
Better labels: a packet counts as attack only if the infected device is part
of it and it belongs to a conversation that did not exist before the attack.
A conversation is two addresses and a port. The infected device also goes on
with its usual conversations. Nobody can say if those packets are good or bad,
so they are left out of the better labels.

    python -m paper6_kitsune.evaluate     # about 10 seconds
"""
from collections import Counter, deque

import numpy as np
from sklearn.metrics import roc_auc_score, roc_curve

from common import save_json
from paper6_kitsune.data import DATA_DIR, FIRST_ATTACK, INFECTED, fetch
from paper6_kitsune.detect import TRAINED
from paper6_kitsune.features import HERE, address, read_pcap

WINDOW = 10  # seconds
KINDS = ("before the attack", "other devices", "infected device, usual traffic", "attack: scan", "attack: Telnet", "attack: other")


def conversation(ends):
    """Two addresses and the lower port, which is normally the service."""
    _, _, src, src_port, dst, dst_port = ends
    port = str(min(int(src_port), int(dst_port))) if src_port.isdigit() else src_port
    return *sorted((src, dst)), port


def packet_kinds(packets):
    """For every packet, its number in KINDS."""
    talks = [conversation(p) for p in packets]
    known = set(talks[:FIRST_ATTACK])
    kinds = np.zeros(len(packets), int)
    for i in range(FIRST_ATTACK, len(packets)):
        a, b, port = talks[i]
        if INFECTED not in (a, b):
            kinds[i] = 1
        elif talks[i] in known:
            kinds[i] = 2
        else:
            kinds[i] = {"arp": 3, "23": 4, "2323": 4}.get(port, 5)
    return kinds


def traffic_volume(times):
    """The rule from Arp et al.: how many packets were there in the last 10 seconds?"""
    return np.arange(len(times)) - np.searchsorted(times, times - WINDOW) + 1


def addresses_contacted(times, packets):
    """Our own rule: how many addresses did this sender talk to in the last 10 seconds?"""
    recent, out = {}, np.empty(len(packets), int)
    for i, (t, ends) in enumerate(zip(times, packets)):
        queue, counts = recent.setdefault(ends[0], (deque(), Counter()))
        queue.append((t, ends[4]))
        counts[ends[4]] += 1
        while queue[0][0] < t - WINDOW:
            _, old = queue.popleft()
            counts[old] -= 1
            if not counts[old]:
                del counts[old]
        out[i] = len(counts)
    return out


def boxplot_limits(values):
    """Tukey's rule: anything 1.5 box lengths outside the middle half is unusual."""
    low, high = np.percentile(values, [25, 75])
    return low - 1.5 * (high - low), high + 1.5 * (high - low)


def grade(level, attack):
    """`level` is high for strange packets."""
    false, true, _ = roc_curve(attack, level)
    return {
        "auc": round(float(roc_auc_score(attack, level)), 4),
        "caught_at_1_in_100_false_alarms": round(float(true[false <= 0.01].max()), 4),
        "caught_at_1_in_1000_false_alarms": round(float(true[false <= 0.001].max()), 4),
        "caught_at_0_false_alarms": round(float(true[false == 0].max()), 4),
        "equal_error_rate": round(float(false[np.argmin(np.abs(1 - true - false))]), 4),
    }


def run():
    raw = [(t, address(p)) for t, _, p in read_pcap(fetch())]
    times, packets = np.array([t for t, _ in raw]), [p for _, p in raw]
    kinds = packet_kinds(packets)

    volume = traffic_volume(times)
    low, high = boxplot_limits(volume[:TRAINED][times[:TRAINED] - times[0] > WINDOW])
    contacts = addresses_contacted(times, packets)
    # one number for "how far outside the box"
    levels = {"packets in 10 s (boxplot)": np.maximum(volume - high, low - volume)[TRAINED:]}
    for m in (10, 1):
        levels[f"Kitsune m={m}"] = np.nan_to_num(np.load(DATA_DIR / f"scores_m{m}.npy"))
    levels["addresses in 10 s"] = contacts[TRAINED:]

    kinds = kinds[TRAINED:]
    usual, better, clear = kinds >= 1, kinds >= 3, kinds != 2
    # Alarm limits are set before the attack, where every detector may be wrong once in 1,000 packets.
    alarms = {name: v > np.quantile(v[kinds == 0], 0.999) for name, v in levels.items()}
    alarms["packets in 10 s (boxplot)"] = levels["packets in 10 s (boxplot)"] > 0
    minutes = (times[TRAINED:] - times[0]) / 60
    others = np.array([INFECTED not in (p[2], p[4]) for p in packets])
    per_minute = [np.bincount(((times[part] - times[0]) // 60).astype(int), minlength=119)[:118] for part in (others, ~others)]
    return {
        "packets_scored": len(kinds),
        "packets_by_kind": {k: int((kinds == i).sum()) for i, k in enumerate(KINDS)},
        "boxplot_limits": [float(low), float(high)],
        "most_addresses_before_attack": int(contacts[:FIRST_ATTACK].max()),
        "minute_of_attack": round(float((times[FIRST_ATTACK] - times[0]) / 60), 2),
        "other_devices_packets_per_minute": {
            "before": round(float(others[:FIRST_ATTACK].sum() / ((times[FIRST_ATTACK] - times[0]) / 60)), 1),
            "after": round(float(others[FIRST_ATTACK:].sum() / ((times[-1] - times[FIRST_ATTACK]) / 60)), 1),
        },
        "packets_per_minute": {k: v.tolist() for k, v in zip(("other devices", "infected device"), per_minute)},
        "usual_labels": {name: grade(v, usual) for name, v in levels.items()},
        "better_labels": {name: grade(v[clear], better[clear]) for name, v in levels.items()},
        "share_with_alarm_by_kind": {
            name: {k: round(float(a[kinds == i].mean()), 4) for i, k in enumerate(KINDS)} for name, a in alarms.items()
        },
        "first_alarm_on_attack_minute": {
            name: round(float(minutes[a & better][0]), 2) for name, a in alarms.items()
        },
    }


if __name__ == "__main__":
    result = run()
    save_json(HERE / "results" / "evaluate.json", result)
    for key, value in result.items():
        print(key)
        for name, row in value.items() if isinstance(value, dict) else [("", value)]:
            print("   ", name, str(row)[:300])
