import json

import numpy as np

from paper4_ember import features
from paper4_ember.evaluate import LIBRARY, general_columns, limit_for, rates


def record(**changes):
    """A made-up program, in the shape EMBER uses."""
    versions = {f"{a}_{v}_version": 1 for a in ("major", "minor") for v in features.VERSIONS}
    file = {
        "label": 1, "appeared": "2017-01",
        "histogram": [4] + [0] * 254 + [12],
        "byteentropy": [1] * 256,
        "strings": {"numstrings": 2, "avlength": 6.0, "printabledist": [6, 6] + [0] * 94, "printables": 12,
                    "entropy": 1.0, "paths": 0, "urls": 3, "registry": 0, "MZ": 1},
        "general": {"size": 777, "vsize": 1, "has_debug": 0, "exports": 0, "imports": 2, "has_relocations": 0,
                    "has_resources": 0, "has_signature": 0, "has_tls": 0, "symbols": 0},
        "header": {"coff": {"timestamp": 5, "machine": "I386", "characteristics": ["DLL"]},
                   "optional": {"subsystem": "WINDOWS_GUI", "dll_characteristics": [], "magic": "PE32", **versions,
                                "sizeof_code": 1, "sizeof_headers": 1, "sizeof_heap_commit": 1}},
        "section": {"entry": ".text", "sections": [
            {"name": ".text", "size": 0, "entropy": 6.0, "vsize": 10, "props": ["MEM_READ", "MEM_EXECUTE"]}]},
        "imports": {"KERNEL32.dll": ["Sleep", "CreateFileA"]},
        "exports": [],
    }
    return {**file, **changes}


def test_vectors_have_the_right_shape_and_places():
    row = features.vectors([record()])[0]
    assert row.shape == (2351,) and row.dtype == np.float32
    assert row[0] == 0.25 and row[255] == 0.75
    assert row[general_columns()].tolist() == [777, 1, 0, 0, 2, 0, 0, 0, 0, 0]
    assert row[LIBRARY] < 0


def test_a_file_gets_the_same_numbers_alone_and_in_a_batch():
    files = [record(), record(exports=["Start"], imports={}), record(section={"entry": "", "sections": []})]
    together = features.vectors(files)
    alone = np.vstack([features.vectors([f]) for f in files])
    np.testing.assert_array_equal(together, alone)


def test_files_without_a_label_are_left_out(tmp_path):
    path = tmp_path / "raw.jsonl"
    lines = [json.dumps({"sha256": "x", "appeared": "2017-01", "label": label}) for label in (0, -1, 1)]
    path.write_text("\n".join(lines) + "\n")
    [(_, offsets, row)], rows = features.find_batches([path])
    assert offsets == [0, len(lines[0]) + len(lines[1]) + 2]
    assert (row, rows) == (0, 2)


def test_limit_keeps_false_alarms_at_or_below_the_target():
    rng = np.random.default_rng(0)
    scores = np.concatenate([rng.random(1000), rng.random(1000) + 0.5])
    malicious = np.arange(2000) >= 1000
    false, caught = rates(scores, malicious, limit_for(scores, malicious, 0.01))
    assert false == 0.01
    assert 0.4 < caught < 0.6
