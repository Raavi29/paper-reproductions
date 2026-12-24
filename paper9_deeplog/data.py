"""The HDFS log data DeepLog was tested on, already split into sessions.

HDFS is the file system of Hadoop. Every line it logs about one block of data
belongs to one session. Log lines that differ only in names and numbers share
one "log key", so a session is just a list of small numbers. An engineer
labelled each block normal or abnormal.

These files come from the public copy at github.com/wuyifan18/DeepLog. Their
session counts are the ones in Table 3 of the paper.
"""
import hashlib
import urllib.request
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
SOURCE = "https://raw.githubusercontent.com/wuyifan18/DeepLog/master/data/"
FILES = {
    "hdfs_train": "55cb65a39728b0d21ab95d0bb44a586e79e27993d7a799e2f42e8a5d7fb20d49",
    "hdfs_test_normal": "1756d1dbc1614ec7863aef03378e871fec049774d40af62984c358ca3b78d42d",
    "hdfs_test_abnormal": "a1e6c2706bd4df4b068f4b5a06dc1425bfd8d90e68905998d51825dedc563dd0",
}


def load(name):
    """All sessions in a file, each one a tuple of log keys."""
    path = DATA_DIR / name
    if not path.exists():
        DATA_DIR.mkdir(exist_ok=True)
        urllib.request.urlretrieve(SOURCE + name, path)
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != FILES[name]:
        raise SystemExit(f"{path} is not the file we used.")
    return [tuple(map(int, line.split())) for line in raw.decode().splitlines()]
