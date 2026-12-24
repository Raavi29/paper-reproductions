"""Get the Mirai capture that comes with the authors' code, and check it.

The capture is a pcap file: 764,137 network packets, two hours in a room with
9 smart devices and 3 computers. After about 74 minutes one device is infected
with the Mirai botnet and starts looking for others.

    python -m paper6_kitsune.data
"""
import hashlib
import io
import urllib.request
import zipfile
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
SOURCE = "https://raw.githubusercontent.com/ymirsky/Kitsune-py/master/mirai.zip"
SHA256 = "da69165a7b47353de854e82b3e8c88741383bf94099db2aeaac35d27c7c921fe"
FIRST_ATTACK = 121_621  # every packet from this one on counts as attack in the labels
INFECTED = "192.168.2.110"


def fetch():
    path = DATA_DIR / "mirai.pcap"
    if not path.exists():
        DATA_DIR.mkdir(exist_ok=True)
        with urllib.request.urlopen(SOURCE) as reply:
            archive = zipfile.ZipFile(io.BytesIO(reply.read()))
        path.write_bytes(archive.read("mirai.pcap"))
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise SystemExit(f"{path} is not the file we used.")
    return path


if __name__ == "__main__":
    print(fetch())
