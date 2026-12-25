"""Get the EMBER 2017 data set and check it.

EMBER holds no programs, only facts about them: 1.1 million Windows programs,
one line of JSON each, with sizes, counts, imported functions and so on. The
2018 paper used the first release (feature version 1), and so do we. The
later release for 2018 files is a different data set and is not used here.

    python -m paper4_ember.data     # 1.7 GB download, 9 GB unpacked
"""
import hashlib
import tarfile
import urllib.request
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
RAW = DATA_DIR / "raw" / "ember"
SOURCE = "https://ember.elastic.co/ember_dataset.tar.bz2"
SHA256 = "a5603de2f34f02ab6e21df7a0f97ec4ac84ddc65caee33fb610093dd6f9e1df9"
TRAIN = [RAW / f"train_features_{i}.jsonl" for i in range(6)]
TEST = [RAW / "test_features.jsonl"]


def fetch():
    archive = DATA_DIR / "ember_dataset.tar.bz2"
    if not archive.exists():
        DATA_DIR.mkdir(exist_ok=True)
        urllib.request.urlretrieve(SOURCE, archive)
    with archive.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SHA256:
            raise SystemExit(f"{archive} is not the file we used.")
    if not all(path.exists() for path in TRAIN + TEST):
        with tarfile.open(archive) as tar:
            tar.extractall(DATA_DIR / "raw", filter="data")


if __name__ == "__main__":
    fetch()
    print(*TRAIN, *TEST, sep="\n")
