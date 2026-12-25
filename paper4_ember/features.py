"""Turn the raw facts about each program into 2,351 numbers.

The groups, their order and their sizes follow the authors' code (feature
version 1). Names, such as imported functions, go through the hashing trick:
a hash decides which of N columns a name counts in, so any number of names
fits into N columns. The authors handle one file at a time, which took them 20
hours. We hash 500 files at once and leave out the 300,000 files without a
label, because the baseline does not use them.

    python -m paper4_ember.features     # a few minutes with 4 cores
"""
import json
from multiprocessing import Pool

import numpy as np
from sklearn.feature_extraction import FeatureHasher

from paper4_ember.data import DATA_DIR, TEST, TRAIN

GROUPS = {
    "byte histogram": 256,
    "byte entropy": 256,
    "strings": 104,
    "general": 10,
    "header": 62,
    "sections": 255,
    "imports": 1280,
    "exports": 128,
}
WIDTH = sum(GROUPS.values())  # 2,351
BATCH = 500
VERSIONS = ("image", "linker", "operating_system", "subsystem")


def words(size, lists):
    """Hash one list of words per file into `size` columns."""
    return FeatureHasher(size, input_type="string").transform(lists).toarray()


def pairs(size, lists):
    """The same for (word, number) pairs: the number is added instead of 1."""
    return FeatureHasher(size, input_type="pair").transform(lists).toarray()


def share(counts):
    counts = np.array(counts, np.float32)
    return counts / counts.sum(axis=1, keepdims=True)


def strings(s):
    letters = np.asarray(s["printabledist"]) / (s["printables"] or 1)
    return [s["numstrings"], s["avlength"], s["printables"], *letters, s["entropy"],
            s["paths"], s["urls"], s["registry"], s["MZ"]]


def general(g):
    return [g[k] for k in ("size", "vsize", "has_debug", "exports", "imports", "has_relocations",
                           "has_resources", "has_signature", "has_tls", "symbols")]


def header(files):
    coff = [f["header"]["coff"] for f in files]
    optional = [f["header"]["optional"] for f in files]
    numbers = [[o[f"{part}_{v}_version"] for v in VERSIONS for part in ("major", "minor")]
               + [o["sizeof_code"], o["sizeof_headers"], o["sizeof_heap_commit"]] for o in optional]
    return np.hstack([
        [[c["timestamp"]] for c in coff],
        words(10, [[c["machine"]] for c in coff]),
        words(10, [c["characteristics"] for c in coff]),
        words(10, [[o["subsystem"]] for o in optional]),
        words(10, [o["dll_characteristics"] for o in optional]),
        words(10, [[o["magic"]] for o in optional]),
        numbers,
    ])


def sections(files):
    info = [f["section"] for f in files]
    parts = [i["sections"] for i in info]
    counts = [[
        len(ps),
        sum(p["size"] == 0 for p in ps),
        sum(p["name"] == "" for p in ps),
        sum("MEM_READ" in p["props"] and "MEM_EXECUTE" in p["props"] for p in ps),
        sum("MEM_WRITE" in p["props"] for p in ps),
    ] for ps in parts]
    return np.hstack([
        counts,
        *(pairs(50, [[(p["name"], p[k]) for p in ps] for ps in parts]) for k in ("size", "entropy", "vsize")),
        words(50, [list(i["entry"]) for i in info]),  # letter by letter, as in the authors' code
        words(50, [[x for p in i["sections"] if p["name"] == i["entry"] for x in p["props"]] for i in info]),
    ])


def imports(files):
    libraries = [{name.lower() for name in f["imports"]} for f in files]
    functions = [[f"{lib.lower()}:{name}" for lib, names in f["imports"].items() for name in names] for f in files]
    return np.hstack([words(256, libraries), words(1024, functions)])


def vectors(files):
    """One row of 2,351 numbers per file."""
    return np.hstack([
        share([f["histogram"] for f in files]),
        share([f["byteentropy"] for f in files]),
        [strings(f["strings"]) for f in files],
        [general(f["general"]) for f in files],
        header(files),
        sections(files),
        imports(files),
        words(128, [f["exports"] for f in files]),
    ]).astype(np.float32)


def find_batches(paths):
    """Where each batch of labelled lines starts in the files."""
    batches, row = [], 0
    for path in paths:
        offsets, position = [], 0
        with path.open("rb") as f:
            for line in f:
                if b'"label": -1' not in line[:200]:
                    offsets.append(position)
                position += len(line)
        for i in range(0, len(offsets), BATCH):
            batches.append((path, offsets[i:i + BATCH], row))
            row += len(offsets[i:i + BATCH])
    return batches, row


def fill(job):
    name, path, offsets, row = job
    files = []
    with path.open("rb") as f:
        for offset in offsets:
            f.seek(offset)
            files.append(json.loads(f.readline()))
    X = np.load(DATA_DIR / f"X_{name}.npy", mmap_mode="r+")
    X[row:row + len(files)] = vectors(files)
    return row, [f["label"] for f in files], [f["appeared"] for f in files]


def build(name, paths):
    batches, rows = find_batches(paths)
    np.lib.format.open_memmap(DATA_DIR / f"X_{name}.npy", "w+", np.float32, (rows, WIDTH)).flush()
    label, month = np.empty(rows, np.int8), np.empty(rows, "U7")
    with Pool() as pool:
        for row, labels, months in pool.imap_unordered(fill, [(name, *b) for b in batches]):
            label[row:row + len(labels)] = labels
            month[row:row + len(months)] = months
    np.save(DATA_DIR / f"y_{name}.npy", label)
    np.save(DATA_DIR / f"month_{name}.npy", month)
    print(name, rows, "files,", int(label.sum()), "malicious")


def load(name):
    """Features, labels (1 = malicious) and the month each file first appeared."""
    return (np.load(DATA_DIR / f"X_{name}.npy", mmap_mode="r"),
            np.load(DATA_DIR / f"y_{name}.npy"), np.load(DATA_DIR / f"month_{name}.npy"))


if __name__ == "__main__":
    build("train", TRAIN)
    build("test", TEST)
