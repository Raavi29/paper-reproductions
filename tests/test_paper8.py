import io
import zipfile

import numpy as np

from paper8_fifty.blocks import sample
from paper8_fifty.extension import chi_square
from paper8_fifty.model import BLOCK, rebuild


def make_zip(files):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as z:
        for name, data in files.items():
            z.writestr(name, data)
    return zipfile.ZipFile(buffer)


def test_sample_cuts_whole_blocks_from_the_right_files():
    archive = make_zip({
        "a.txt": b"A" * BLOCK + b"B" * BLOCK + b"rest",
        "b.txt": b"C" * BLOCK,
        "c.pdf": b"D" * BLOCK * 5,
        "small.txt": b"E" * 10,
    })
    blocks, owner, total = sample([archive], 100, lambda n: n.endswith(".txt"))
    assert total == 3
    assert [chr(b[0]) for b in blocks] == ["A", "B", "C"]
    assert owner.tolist() == [0, 0, 1]
    blocks, _, total = sample([archive], 100, lambda n: n.endswith(".txt"), skip_first=1)
    assert (total, chr(blocks[0][0])) == (1, "B")


def test_chi_square():
    even = np.tile(np.arange(256, dtype=np.uint8), BLOCK // 256)
    random = np.random.default_rng(0).integers(0, 256, BLOCK, dtype=np.uint8)
    same = np.zeros(BLOCK, np.uint8)
    a, b, c = chi_square(np.array([even, random, same]))
    assert a == 0
    assert 170 < b < 340
    assert c > 100_000


def test_rebuild_makes_the_layers_it_is_told_to():
    model = rebuild([
        {"class_name": "Embedding", "config": {"input_dim": 256, "output_dim": 4}},
        {"class_name": "Conv1D", "config": {"filters": 8, "kernel_size": [5], "activation": "linear"}},
        {"class_name": "LeakyReLU", "config": {"alpha": 0.3}},
        {"class_name": "MaxPooling1D", "config": {"pool_size": [4]}},
        {"class_name": "GlobalAveragePooling1D", "config": {}},
        {"class_name": "Dropout", "config": {"rate": 0.1}},
        {"class_name": "Dense", "config": {"units": 3, "activation": "softmax"}},
    ])
    assert model.count_params() == 256 * 4 + (5 * 4 * 8 + 8) + (8 * 3 + 3)
    assert model.output_shape == (None, 3)
