"""Read RanSAP and turn each run into the paper's five features.

RanSAP is large (the four parts used here are 32 GB), so nothing is copied into this repo. Get the
part you need with a partial clone and point RANSAP_DIR at it:

    git clone --depth 1 --filter=blob:none --no-checkout \\
        https://github.com/manabu-hirano/RanSAP ransap
    cd ransap
    git sparse-checkout set dataset/original/win7-250gb-ssd
    git checkout main
    export RANSAP_DIR=$PWD/dataset

Licence: CC BY-ND 4.0. Do not publish changed copies of the data, and that
includes the feature table this script caches in data/ (git ignores it).
"""
import os
import sys
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

RANSAP_DIR = Path(os.environ.get("RANSAP_DIR", "ransap/dataset"))
CACHE = Path(__file__).parent / "data"

READ_COLS = ["sec", "ns", "lba", "size"]
WRITE_COLS = READ_COLS + ["entropy", "entropy_256"]
FEATURES = ["write_speed", "read_speed", "write_lba_var", "read_lba_var", "write_entropy"]
BENIGN = {"AESCrypt", "Zip", "SDelete", "Excel", "Firefox"}

MAX_SECONDS = 90  # the longest detection time in the paper
WINDOW = 10       # T_window in the paper


def read_start(folder, name, columns, seconds):
    """Read one log, but stop once we are `seconds` past its first line."""
    folder = Path(folder)
    plain = folder / f"{name}.csv"
    if plain.exists():
        handle, archive = plain.open("rb"), None
    else:
        archive = zipfile.ZipFile(folder / f"{name}.zip")
        handle = archive.open(next(m for m in archive.namelist() if m.endswith(f"{name}.csv")))
    parts = []
    try:
        # An empty log comes back as one empty part.
        for part in pd.read_csv(handle, header=None, names=columns, chunksize=100_000):
            part["time"] = part["sec"] + part["ns"] / 1e9
            parts.append(part)
            if part.empty or part["time"].iloc[-1] > parts[0]["time"].iloc[0] + seconds:
                break
    finally:
        handle.close()
        if archive:
            archive.close()
    return pd.concat(parts, ignore_index=True)


def window_features(reads, writes, start, window=WINDOW):
    """The five numbers for accesses in [start, start + window) seconds."""
    r = reads[(reads["time"] >= start) & (reads["time"] < start + window)]
    w = writes[(writes["time"] >= start) & (writes["time"] < start + window)]
    return {
        "write_speed": w["size"].sum() / window,
        "read_speed": r["size"].sum() / window,
        "write_lba_var": w["lba"].var(ddof=1) if len(w) > 1 else 0.0,
        "read_lba_var": r["lba"].var(ddof=1) if len(r) > 1 else 0.0,
        "write_entropy": w["entropy"].mean() if len(w) else 0.0,
    }


def run_features(folder, seconds=MAX_SECONDS, window=WINDOW):
    """All windows of one run: 0-10 s, 1-11 s, 2-12 s and so on.

    The logs do not say when the sample was started, so second 0 here is the
    first disk access in either log.
    """
    folder = Path(folder)
    # A log can start later than its partner, so read some extra seconds.
    reads = read_start(folder, "ata_read", READ_COLS, seconds * 2)
    writes = read_start(folder, "ata_write", WRITE_COLS, seconds * 2)
    zero = min(t["time"].min() for t in (reads, writes) if len(t))
    for t in (reads, writes):
        t["time"] -= zero
    rows = pd.DataFrame(
        [window_features(reads, writes, s, window) for s in range(seconds - window + 1)]
    )
    rows.insert(0, "start", np.arange(len(rows)))
    rows.insert(0, "condition", folder.parent.name)
    rows.insert(0, "run", folder.name)
    return rows


def build(part):
    """Features for every run in one part, e.g. 'original/win7-250gb-ssd'."""
    root = RANSAP_DIR / part
    folders = sorted(p for p in root.glob("*/*") if p.is_dir())
    if not folders:
        raise SystemExit(f"No runs found in {root}. See the top of data.py.")
    with ProcessPoolExecutor() as pool:
        table = pd.concat(pool.map(run_features, folders), ignore_index=True)
    table["part"] = part
    return table


def load(part):
    """Cached version of build(), with the class names added."""
    path = CACHE / f"{part.replace('/', '_')}.csv.gz"
    if not path.exists():
        CACHE.mkdir(exist_ok=True)
        build(part).to_csv(path, index=False)
    return add_labels(pd.read_csv(path))


def add_labels(table):
    """class26 = program + test folder, class12 = program, class2 = good or bad."""
    table["class26"] = table["condition"]
    table["class12"] = table["condition"].str.split("-").str[0]
    table["class2"] = np.where(table["class12"].isin(BENIGN), "benign", "ransomware")
    return table


if __name__ == "__main__":
    for part in sys.argv[1:] or ["original/win7-250gb-ssd"]:
        t = load(part)
        print(part, "runs:", t["run"].nunique(), "windows:", len(t))
        print(t.groupby("class2")["run"].nunique().to_dict())
