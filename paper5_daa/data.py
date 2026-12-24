"""Get the first bytes of about 175,000 real files, without downloading them all.

The paper looks only at the first 256 bytes of a file. Both collections are
zip files on open web storage, so we ask the server for the start of each file
inside them: a few hundred MB instead of about 100 GB.

    govdocs1    ordinary files from US government sites. The paper used the
                first 100 archives, and so do we.
    NapierOne   newer file types, and files encrypted by 30 real ransomware
                families, made by the same authors as the paper.

No malware is downloaded, only files that malware has already encrypted.

    python -m paper5_daa.data        # about 20 minutes, resumes if stopped
"""
from pathlib import Path

import numpy as np

from remote_zip import all_first_bytes

DATA_DIR = Path(__file__).parent / "data"
GOVDOCS = "https://digitalcorpora.s3.amazonaws.com/corpora/files/govdocs1/zipfiles/{:03d}.zip"
NAPIER = "https://s3.eu-north-1.amazonaws.com/napierone.com/NapierOne/Data/{}-small.zip"
HEAD = 256

PAPER_FAMILIES = [
    "BADRABBIT", "NETWALKER", "NOTPETYA", "PHOBOS", "RYUK", "SODINOKIBI", "WANNACRY", "WASTEDLOCKER",
]
NEW_FAMILIES = [
    "AVOSLOCKER", "BLACKBASTA", "BLACKCAT", "BLACKMATTER", "CERBER", "CHIMERA", "CLOP", "CONTI",
    "CRYPTOLOCKER", "CUBA", "DARKSIDE", "DHARMA", "GANDCRAB", "HELLOKITTY", "JIGSAW", "LOCKBIT",
    "LORENZ", "MAZE", "MEDUZALOCKER", "RANSOMEXX", "SUNCRYPT", "TESLACRYPT",
]
PAPER_TYPES = {  # besides govdocs1: new Office files and archives
    "docx": "DOCX/DOCX", "xlsx": "XLSX/XLSX", "7z": "7ZIP/7ZIP", "7z encrypted": "7ZIP/7ZIP-ENCRYPTED",
    "rar": "RAR/RAR", "zip": "ZIP/ZIP-DEFLATE", "zip encrypted": "ZIP/ZIP-ENCRYPTED", "tar": "TAR/TAR",
}
NEW_TYPES = {  # ordinary files the paper left out or did not have
    "gzip": "GZIP/GZIP", "zlib": "ZLIB/ZLIB", "pptx": "PPTX/PPTX", "epub": "EPUB/EPUB", "apk": "APK/APK",
    "exe": "EXE/exe", "dll": "DLL/DLL", "elf": "ELF/ELF", "jpg": "JPG/JPG-from-web", "png": "PNG/PNG-FROM-WEB",
    "webp": "WEBP/webp-FROM-WEB", "gif": "GIF/GIF-FROM-WEB", "mp3": "MP3/MP3", "mp4": "MP4/MP4-FROM-WEB",
    "mkv": "MKV/MKV", "javascript": "JAVASCRIPT/JAVASCRIPT", "powershell": "POWERSHELL/PS1", "svg": "SVG/SVG-FROM-WEB",
    "docx with password": "DOCX/DOCX-PASSWORD", "xlsx with password": "XLSX/XLSX-PASSWORD",
    "pdf with password": "PDF/PDF-PASSWORD",
}


def pack(files):
    """Two views of each file: its first 256 bytes, and the same after leading zeros."""
    keep = []
    for name, _, start in files:
        rest = start.lstrip(b"\0")
        if len(start) >= HEAD and len(rest) >= HEAD:
            keep.append((name, start[:HEAD], rest[:HEAD]))
    names, plain, skipped = zip(*keep)
    as_array = lambda rows: np.frombuffer(b"".join(rows), np.uint8).reshape(-1, HEAD)
    return {"name": np.array(names), "plain": as_array(plain), "skipped": as_array(skipped)}


def cached(key, url):
    path = DATA_DIR / f"{key}.npz"
    if not path.exists():
        DATA_DIR.mkdir(exist_ok=True)
        files = all_first_bytes(url)
        packed = pack(files)
        np.savez_compressed(path, found=len(files), **packed)
        print(f"{key}: {len(packed['name'])} of {len(files)} files kept", flush=True)
    return dict(np.load(path))


def govdocs(archives=100):
    parts = [cached(f"govdocs_{i:03d}", GOVDOCS.format(i)) for i in range(archives)]
    return {k: np.concatenate([p[k] for p in parts]) for k in ("name", "plain", "skipped")}


def napier(folder):
    part = cached(folder.replace("/", "_"), NAPIER.format(folder))
    # every zip also holds one PDF about the set, the only one without a number
    names = np.char.lower(part["name"])
    readme = np.char.endswith(names, ".pdf") & ~np.char.isdigit(names.astype("U4"))
    return {k: part[k][~readme] for k in ("name", "plain", "skipped")}


def family(name):
    return napier(f"EXTRA/{name}")


if __name__ == "__main__":
    for name in PAPER_FAMILIES + NEW_FAMILIES:
        family(name)
    for folder in {**PAPER_TYPES, **NEW_TYPES}.values():
        napier(folder)
    govdocs()
