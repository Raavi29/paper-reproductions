"""Download, verify and load CIC-MalMem-2022.

The official download page (cicresearch.ca) sits behind a web form, so this
script uses two public GitHub copies instead. Both give the same SHA-256.
If you download the official CSV yourself, run:

    python -m paper1_malmem.data path/to/Obfuscated-MalMem2022.csv

and it tells you whether your file matches the one used here.
"""
import hashlib
import sys
import urllib.request
from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).parent / "data"
CSV = DATA_DIR / "Obfuscated-MalMem2022.csv"
SHA256 = "624ecb6c9229cf62bd3b8f65d23a2b132760e6bada458aa46eee134a313840c4"
MIRRORS = [
    "https://raw.githubusercontent.com/Coldwave96/MemoryAnalyzer/main/Datasets/Obfuscated-MalMem2022.csv",
    "https://raw.githubusercontent.com/rsingh0616/Malware-Memory-Analysis/main/data.csv",
]


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fetch():
    """Download the CSV if it is missing, and refuse a file with the wrong hash."""
    if CSV.exists() and sha256(CSV) == SHA256:
        return CSV
    DATA_DIR.mkdir(exist_ok=True)
    for url in MIRRORS:
        try:
            urllib.request.urlretrieve(url, CSV)
        except OSError as err:
            print(f"could not download {url}: {err}")
            continue
        if sha256(CSV) == SHA256:
            return CSV
        print(f"wrong SHA-256 from {url}")
        CSV.unlink()
    raise SystemExit("No copy with the expected SHA-256 could be downloaded.")


def load():
    """Return the raw table with three helper columns added.

    sample_id: which malware file a memory dump came from. Each file was run
               and dumped about 10 times, and the name ends in the dump number.
               Benign rows have no file name, so each one is its own group.
    family:    for example "Ransomware-Conti", or "Benign".
    intact:    True if the averages in the row agree with its totals (see below).
    """
    df = pd.read_csv(fetch())
    df = df.rename(columns={"Class": "label"})
    is_mal = df["label"] == "Malware"
    df["sample_id"] = df["Category"].str.replace(r"-\d+\.raw$", "", regex=True)
    df.loc[~is_mal, "sample_id"] = [f"benign-row-{i}" for i in df.index[~is_mal]]
    df["family"] = df["Category"].str.split("-").str[:2].str.join("-")
    df["intact"] = intact_rows(df)
    return df


def features(df):
    """The numeric columns the model sees."""
    helpers = {"Category", "label", "sample_id", "family", "intact"}
    return [c for c in df.columns if c not in helpers]


def intact_rows(df, tol=1e-4):
    """Find rows whose averages still match their totals.

    The extractor computes an average as total / number of processes. So
    total / average must be a whole number in any row that came straight from
    a memory dump. SMOTE invents new rows by blending two real ones, and a
    blend usually breaks that rule. A row that fails was not measured.
    """
    ok = pd.Series(True, index=df.index)
    for total, avg in [
        ("dlllist.ndlls", "dlllist.avg_dlls_per_proc"),
        ("handles.nhandles", "handles.avg_handles_per_proc"),
    ]:
        n = df[total] / df[avg].where(df[avg] != 0)
        ok &= (n - n.round()).abs() < tol
    return ok


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else fetch()
    same = sha256(path) == SHA256
    print(f"{path}\nSHA-256 {sha256(path)}\n{'matches' if same else 'DOES NOT match'} the copy used here")
