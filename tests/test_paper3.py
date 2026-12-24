import numpy as np

from paper3_ascad.align import crop, find_positions
from paper3_ascad.attack import mean_rank, traces_needed
from paper3_ascad.data import BYTE, SBOX


def fake_part(n=3000, key=0xE0):
    rng = np.random.default_rng(0)
    plaintext = rng.integers(0, 256, (n, 16), dtype=np.uint8)
    keys = np.full((n, 16), key, dtype=np.uint8)
    return {"plaintext": plaintext, "key": keys, "y": SBOX[plaintext[:, BYTE] ^ key]}


def test_sbox_matches_the_aes_standard():
    assert [SBOX[i] for i in (0x00, 0x01, 0x53, 0xFF)] == [0x63, 0x7C, 0xED, 0x16]
    assert len(set(SBOX.tolist())) == 256


def test_a_model_that_leaks_a_little_finds_the_key():
    part = fake_part()
    log_probs = np.random.default_rng(1).normal(0, 1, (3000, 256))
    log_probs[np.arange(3000), part["y"]] += 0.5
    ranks = mean_rank(log_probs, part, traces=1000, repeats=20)
    assert ranks[-1] == 0
    assert 1 < traces_needed(ranks) < 1000


def test_a_model_that_knows_nothing_does_not():
    part = fake_part()
    ranks = np.mean([
        mean_rank(np.random.default_rng(s).normal(0, 1, (3000, 256)), part, 500, 5)[-1]
        for s in range(20)
    ])
    assert 90 < ranks < 165


def test_traces_needed():
    assert traces_needed(np.array([9, 0.5, 2, 0.4, 0])) == 4
    assert traces_needed(np.array([9, 5, 2])) is None
    assert traces_needed(np.array([0, 0])) == 1


def test_alignment_undoes_random_shifts():
    rng = np.random.default_rng(2)
    long = np.convolve(rng.normal(size=820), np.ones(5), "valid")
    shifts = rng.integers(0, 50, 300)
    x = np.array([long[s : s + 700] for s in shifts]) + rng.normal(0, 0.3, (300, 700))
    p, a = find_positions(x[:200].astype(np.float32), x[200:].astype(np.float32))
    assert len(set(p + shifts[:200])) == 1
    assert len(set(a + shifts[200:])) == 1
    lined_up = crop(x[:200], p, p.min(), p.max())
    assert lined_up.std(axis=0).max() < 0.5
