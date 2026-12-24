from pathlib import Path

import numpy as np

from paper6_kitsune.evaluate import addresses_contacted, boxplot_limits, packet_kinds, traffic_volume
from paper6_kitsune.features import extract
from paper6_kitsune.kitnet import feature_groups, fit, score

SAMPLE = Path(__file__).parent / "kitsune_first_packets.npz"  # 300 packets and the authors' own output


def test_features_are_the_same_as_the_authors_code():
    s = np.load(SAMPLE)
    packets = [(t, int(n), h[:k].tobytes()) for t, n, h, k in zip(s["time"], s["length"], s["head"], s["kept"])]
    _, x = extract(packets)
    assert x.shape == (300, 100)
    assert np.allclose(x, s["authors"], rtol=1e-6, atol=1e-6)


def test_strange_rows_get_a_higher_score():
    rng = np.random.default_rng(0)
    base = rng.random((3000, 3))
    x = np.hstack([base, base + rng.normal(0, 0.01, (3000, 3))])  # column 3 follows column 0, and so on
    model = fit(x[:500], x[500:], group_size=2)
    strange = x[:200].copy()
    strange[:, 3:] = 1 - strange[:, 3:]  # breaks the link
    assert np.median(score(model, strange)) > 2 * np.median(score(model, x[:200]))


def test_groups_hold_every_feature_once():
    x = np.random.default_rng(1).random((500, 23))
    groups = feature_groups(x, 5)
    assert sorted(np.concatenate(groups)) == list(range(23))
    assert max(map(len, groups)) <= 5


def test_simple_rules():
    times = np.array([0.0, 1, 2, 11.5, 30])
    assert traffic_volume(times).tolist() == [1, 2, 3, 2, 1]
    ends = [("card", "", "a", "1", to, "2") for to in ("b", "c", "b", "d", "b")]
    assert addresses_contacted(times, ends).tolist() == [1, 2, 2, 2, 1]
    assert boxplot_limits(np.array([1, 2, 3, 4, 5])) == (-1, 7)


def test_only_new_conversations_of_the_infected_device_are_attacks(monkeypatch):
    monkeypatch.setattr("paper6_kitsune.evaluate.FIRST_ATTACK", 2)
    sick, router, phone = "192.168.2.110", "192.168.2.1", "192.168.2.101"
    dns = ("", "", sick, "5000", router, "53")
    chat = ("", "", phone, "6000", router, "443")
    scan = ("", "", sick, "arp", "192.168.2.77", "arp")
    telnet = ("", "", sick, "21897", phone, "23")
    assert packet_kinds([dns, chat, dns, chat, scan, telnet]).tolist() == [0, 0, 2, 1, 3, 4]
