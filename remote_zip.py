"""Read parts of a big zip file on a web server without downloading all of it."""
import io
import struct
import threading
import zipfile
import zlib
from concurrent.futures import ThreadPoolExecutor

import requests

_local = threading.local()


def get(url, start, end):
    """Bytes start to end - 1 of a file on the web."""
    if not hasattr(_local, "session"):
        _local.session = requests.Session()
    for attempt in range(4):
        try:
            reply = _local.session.get(
                url, headers={"Range": f"bytes={start}-{end - 1}"}, timeout=60
            )
            reply.raise_for_status()
            return reply.content
        except requests.RequestException:
            if attempt == 3:
                raise
            _local.session = requests.Session()


class RemoteFile(io.RawIOBase):
    """A file on a web server that zipfile can open like a local one."""

    def __init__(self, url):
        self.url, self.at = url, 0
        reply = requests.head(url, timeout=60)
        reply.raise_for_status()
        self.size = int(reply.headers["Content-Length"])

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.at

    def seek(self, offset, whence=io.SEEK_SET):
        self.at = offset + {io.SEEK_SET: 0, io.SEEK_CUR: self.at, io.SEEK_END: self.size}[whence]
        return self.at

    def readinto(self, buffer):
        end = min(self.at + len(buffer), self.size)
        if end <= self.at:
            return 0
        part = get(self.url, self.at, end)
        buffer[: len(part)] = part
        self.at += len(part)
        return len(part)


def open_zip(url, buffer_size=1 << 20):
    return zipfile.ZipFile(io.BufferedReader(RemoteFile(url), buffer_size=buffer_size))


def first_bytes(url, info, fetch=8192, limit=1 << 20):
    """The start of one file inside the zip, unpacked, from a single request."""
    raw = get(url, info.header_offset, info.header_offset + fetch)
    name, extra = struct.unpack("<HH", raw[26:30])
    body = raw[30 + name + extra :][: info.compress_size]
    if info.compress_type == zipfile.ZIP_STORED:
        return body
    if info.compress_type == zipfile.ZIP_DEFLATED:
        return zlib.decompressobj(-15).decompress(body, limit)
    raise ValueError(f"{info.filename}: compression {info.compress_type}")


def all_first_bytes(url, threads=32, limit_files=None):
    """(name, size, first bytes) for every file in a zip on the web."""
    members = [i for i in open_zip(url).infolist() if i.file_size and not i.is_dir()]
    members = members[:limit_files]
    with ThreadPoolExecutor(threads) as pool:
        starts = pool.map(lambda i: first_bytes(url, i), members)
        return [(i.filename, i.file_size, s) for i, s in zip(members, starts)]
