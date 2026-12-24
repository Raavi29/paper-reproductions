"""AfterImage: turn every network packet into 100 numbers about its recent past.

For each packet Kitsune looks up four kinds of traffic stream and updates a
few running totals that fade with time, at five speeds:

    MI    everything from this network card and IP address     3 numbers
    HH    this sender to this receiver                          7 numbers
    jit   the gaps between packets, sender to receiver          3 numbers
    HpHp  the same as HH, but with ports, so one connection     7 numbers

The totals give a weight (how many packets lately), a mean and a variance of
the packet size. HH and HpHp add four numbers that compare both directions:
radius, magnitude, covariance and correlation. 5 speeds x 20 numbers = 100.
The paper counts 115. Its other 15 describe the sender alone, and the authors'
public code drops them, because HH already holds the same numbers.

This is a rewrite of the authors' AfterImage.py that gives the same numbers
(tests/test_paper6.py checks it), compiled with numba because their pure
Python version takes hours on this file.
"""
import socket
import struct
from pathlib import Path

import numpy as np
from numba import njit

HERE = Path(__file__).parent
SPEEDS = np.array([5, 3, 1, 0.1, 0.01])  # fade by 2^(-speed * seconds)
TINY = 1e-20


def read_pcap(path, limit=None):
    """Yield (time, length, first bytes) for every packet in a pcap file."""
    data = Path(path).read_bytes()
    at, count = 24, 0
    while at < len(data) and (limit is None or count < limit):
        sec, micro, kept, length = struct.unpack_from("<IIII", data, at)
        yield sec + micro / 1e6, length, data[at + 16 : at + 16 + kept]
        at += 16 + kept
        count += 1


def address(packet):
    """Sender card, receiver card, sender IP and port, receiver IP and port."""
    to_mac, from_mac, kind = packet[:6].hex(":"), packet[6:12].hex(":"), packet[12:14]
    src = dst = src_port = dst_port = ""
    protocol, body = None, b""
    if kind == b"\x08\x00":  # IPv4
        src, dst = socket.inet_ntoa(packet[26:30]), socket.inet_ntoa(packet[30:34])
        protocol, body = packet[23], packet[14 + (packet[14] & 15) * 4 :]
    elif kind == b"\x86\xdd":  # IPv6
        src, dst = (socket.inet_ntop(socket.AF_INET6, packet[i : i + 16]) for i in (22, 38))
        protocol, body = packet[20], packet[54:]
    elif kind == b"\x08\x06":  # ARP, which asks "who has this IP address?"
        src, dst = socket.inet_ntoa(packet[28:32]), socket.inet_ntoa(packet[38:42])
        src_port = dst_port = "arp"
    if protocol in (6, 17) and len(body) >= 4:  # TCP or UDP
        src_port, dst_port = map(str, struct.unpack(">HH", body[:4]))
    elif protocol == 1 and kind == b"\x08\x00":
        src_port = dst_port = "icmp"
    if not (src or dst or src_port or dst_port):
        src, dst = from_mac, to_mac
    return from_mac, to_mac, src, src_port, dst, dst_port


class Numbering(dict):
    """Give every new name the next free number."""

    def __missing__(self, key):
        self[key] = len(self)
        return self[key]


def streams(packets):
    """Replace the addresses by stream numbers, so the counting can be compiled."""
    mi, hh, jit, hphp = Numbering(), Numbering(), Numbering(), Numbering()
    times, sizes, ids = [], [], []
    for time, length, packet in packets:
        from_mac, to_mac, src, src_port, dst, dst_port = address(packet)
        ends = (from_mac, to_mac) if src_port == "arp" else (src + src_port, dst + dst_port)
        times.append(time)
        sizes.append(length)
        ids.append((mi[from_mac + src], hh[src], hh[dst], jit[src + dst], hphp[ends[0]], hphp[ends[1]]))
    return np.array(times), np.array(sizes, float), np.array(ids, np.int64)


@njit(cache=True)
def one_way(times, values, stream, gaps):
    """Fading weight, mean and variance per stream. gaps=True counts time gaps instead."""
    count = stream.max() + 1
    w = np.full((count, 5), TINY)
    total, squares, last = np.zeros((count, 5)), np.zeros((count, 5)), np.zeros(count)
    seen = np.zeros(count, np.bool_)
    out = np.empty((len(times), 15))
    for i in range(len(times)):
        s, t = stream[i], times[i]
        if not seen[s]:
            seen[s], last[s] = True, t
        wait = max(t - last[s], 0.0)
        v = wait if gaps else values[i]
        for k in range(5):
            fade = 2.0 ** (-SPEEDS[k] * wait)
            w[s, k] = w[s, k] * fade + 1
            total[s, k] = total[s, k] * fade + v
            squares[s, k] = squares[s, k] * fade + v * v
            mean = total[s, k] / w[s, k]
            out[i, 3 * k] = w[s, k]
            out[i, 3 * k + 1] = mean
            out[i, 3 * k + 2] = abs(squares[s, k] / w[s, k] - mean * mean)
        last[s] = max(last[s], t)
    return out


@njit(cache=True)
def two_way(times, values, src, dst):
    """one_way for the sender, plus how sender and receiver move together."""
    n = len(times)
    count = max(src.max(), dst.max()) + 1
    w = np.full((count, 5), TINY)
    total, squares = np.zeros((count, 5)), np.zeros((count, 5))
    mean, var = np.zeros((count, 5)), np.zeros((count, 5))
    last = np.zeros(count)
    seen = np.zeros(count, np.bool_)
    # A link joins two streams. Each stream keeps its links as a chained list.
    link_ends = np.zeros((n, 2), np.int64)
    link_sum, link_w = np.zeros((n, 5)), np.full((n, 5), TINY)
    link_last = np.zeros(n)
    leftover = np.zeros((n, 2, 5))
    first, tail = np.full(count, -1), np.full(count, -1)
    chain_link, chain_next = np.zeros(2 * n, np.int64), np.full(2 * n, -1)
    links = chained = 0
    out = np.empty((n, 35))

    def touch(j, a, v, t):
        side = 0 if link_ends[j, 0] == a else 1
        wait = max(t - link_last[j], 0.0)
        for k in range(5):
            fade = 2.0 ** (-SPEEDS[k] * wait)
            off = v - mean[a, k]
            link_sum[j, k] = link_sum[j, k] * fade + off * leftover[j, 1 - side, k]
            link_w[j, k] = link_w[j, k] * fade + 1
            leftover[j, side, k] = off
        link_last[j] = max(link_last[j], t)

    for i in range(n):
        a, b, t, v = src[i], dst[i], times[i], values[i]
        if not seen[a]:
            seen[a], last[a] = True, t
        wait = max(t - last[a], 0.0)
        for k in range(5):
            fade = 2.0 ** (-SPEEDS[k] * wait)
            w[a, k] = w[a, k] * fade + 1
            total[a, k] = total[a, k] * fade + v
            squares[a, k] = squares[a, k] * fade + v * v
            mean[a, k] = total[a, k] / w[a, k]
            var[a, k] = abs(squares[a, k] / w[a, k] - mean[a, k] ** 2)
        last[a] = max(last[a], t)

        found, c = -1, first[a]
        while c != -1:
            j = chain_link[c]
            touch(j, a, v, t)
            if found == -1 and (link_ends[j, 0] == b or link_ends[j, 1] == b):
                found = j
            c = chain_next[c]
        if found == -1:
            if not seen[b]:
                seen[b], last[b] = True, t
            found, links = links, links + 1
            link_ends[found, 0], link_ends[found, 1], link_last[found] = a, b, t
            for s in (a, b):
                chain_link[chained] = found
                if first[s] == -1:
                    first[s] = chained
                else:
                    chain_next[tail[s]] = chained
                tail[s] = chained
                chained += 1
        touch(found, a, v, t)  # the authors' code counts this link twice, so we do too

        e, f = link_ends[found]
        for k in range(5):
            cov = link_sum[found, k] / link_w[found, k]
            spread = np.sqrt(var[e, k]) * np.sqrt(var[f, k])
            out[i, 7 * k] = w[a, k]
            out[i, 7 * k + 1] = mean[a, k]
            out[i, 7 * k + 2] = var[a, k]
            out[i, 7 * k + 3] = np.sqrt(var[e, k] ** 2 + var[f, k] ** 2)
            out[i, 7 * k + 4] = np.sqrt(mean[e, k] ** 2 + mean[f, k] ** 2)
            out[i, 7 * k + 5] = cov
            out[i, 7 * k + 6] = cov / spread if spread != 0 else 0.0
    return out


def extract(packets):
    times, sizes, ids = streams(packets)
    return times, np.hstack([
        one_way(times, sizes, ids[:, 0], False),
        two_way(times, sizes, ids[:, 1], ids[:, 2]),
        one_way(times, sizes, ids[:, 3], True),
        two_way(times, sizes, ids[:, 4], ids[:, 5]),
    ])
