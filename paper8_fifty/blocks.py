"""Cut real files into 4 KB blocks, like the pieces left on a disk after deletion.

    govdocs1    ordinary files from US government sites, the paper's outside test
    NapierOne   compressed files, and files encrypted by real ransomware

Only blocks that lie fully inside a file are used, at multiples of 4,096 bytes.
No malware is downloaded, only files that malware has already encrypted.

    python -m paper8_fifty.blocks      # downloads about 5 GB
"""
import urllib.request
import zipfile

import numpy as np

from common import SEED
from paper8_fifty.model import BLOCK, DATA_DIR

GOVDOCS = "https://digitalcorpora.s3.amazonaws.com/corpora/files/govdocs1/zipfiles/{:03d}.zip"
NAPIER = "https://s3.eu-north-1.amazonaws.com/napierone.com/NapierOne/Data/{}-tiny.zip"
ARCHIVES = 8  # of the 1,000 in govdocs1
COMPRESSED = {
    "zip": "ZIP/ZIP-DEFLATE", "7z": "7ZIP/7ZIP-LZMA2", "rar": "RAR/RAR", "gz": "GZIP/GZIP", "docx": "DOCX/DOCX",
    "jpg": "JPG/JPG-from-web", "png": "PNG/PNG-FROM-WEB", "mp4": "MP4/MP4-FROM-WEB",
}
FAMILIES = ["RYUK", "SODINOKIBI", "WANNACRY", "MAZE"]  # these encrypt files from start to end


def fetch(url, name):
    path = DATA_DIR / name
    if not path.exists():
        DATA_DIR.mkdir(exist_ok=True)
        part = path.with_suffix(".part")
        urllib.request.urlretrieve(url, part)
        part.rename(path)
    return zipfile.ZipFile(path)


def napier(folder):
    return [fetch(NAPIER.format(folder), folder.rsplit("/")[-1] + ".zip")]


def govdocs():
    return [fetch(GOVDOCS.format(i), f"govdocs_{i:03d}.zip") for i in range(ARCHIVES)]


def sample(archives, want, wanted_file=lambda name: True, skip_first=0):
    """Pick `want` random blocks out of all blocks in the files that fit.

    Returns the blocks, the number of the file each one is from, and how many
    blocks there were to choose from.
    """
    files = [
        (a, i, i.file_size // BLOCK - skip_first)
        for a in archives for i in a.infolist() if not i.is_dir() and wanted_file(i.filename.lower())
    ]
    files = [f for f in files if f[2] > 0]
    ends = np.cumsum([n for _, _, n in files])
    rng = np.random.default_rng(SEED)
    picks = np.sort(rng.choice(ends[-1], min(want, ends[-1]), replace=False))
    out, owner, last, content = [], [], None, b""
    for pick in picks:
        f = int(np.searchsorted(ends, pick, side="right"))
        if f != last:
            archive, info, _ = files[f]
            last, content = f, archive.read(info)
        at = (pick - (ends[f - 1] if f else 0) + skip_first) * BLOCK
        out.append(np.frombuffer(content, np.uint8, BLOCK, at))
        owner.append(f)
    return np.array(out), np.array(owner), int(ends[-1])


if __name__ == "__main__":
    govdocs()
    for folder in list(COMPRESSED.values()) + [f"EXTRA/{f}" for f in FAMILIES]:
        napier(folder)
