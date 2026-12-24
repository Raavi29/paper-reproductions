import numpy as np

from paper5_daa.daa import LENGTHS, areas, entropy_curves, skip_zero_block
from paper5_daa.reproduce import rates


def test_entropy_of_known_bytes():
    same = np.zeros((1, 256), np.uint8)
    all_different = np.arange(256, dtype=np.uint8)[None]
    assert np.allclose(entropy_curves(same), 0)
    assert np.allclose(entropy_curves(all_different)[0], np.log2(LENGTHS))


def test_random_bytes_score_low_and_a_header_scores_high():
    random_files = np.random.default_rng(7).integers(0, 256, (200, 256), dtype=np.uint8)
    with_header = random_files.copy()
    with_header[:, :100] = 0
    assert (areas(random_files)[:, -1] < 56).all()
    assert (areas(with_header)[:, -1] > 56).all()


def test_only_a_full_block_of_zeros_is_skipped():
    plain = np.ones((2, 256), np.uint8)
    plain[0, :64] = 0  # a full block
    plain[1, :63] = 0  # one byte short
    skipped = np.full((2, 256), 9, np.uint8)
    out = skip_zero_block({"plain": plain, "skipped": skipped})
    assert (out[0] == 9).all()
    assert (out[1] == plain[1]).all()


def test_rates_count_both_kinds_of_mistake():
    r = rates(np.array([1, 2, 90]), np.array([10, 80, 85, 99]), 56)
    assert (r["false_alarms"], r["missed"]) == (1, 1)
    assert r["accuracy"] == round(5 / 7, 5)
