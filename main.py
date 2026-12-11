#!/usr/bin/env python3
"""Shortest Path Blitz: exact Dijkstra, once per distinct source.

Reads N M Q, M directed edges u v w, Q queries s t; writes the exact
minimum total weight per query, or -1 when unreachable. File I/O:
reads /input/<id>.in (or $MAKEFUN_INPUT_DIR) and writes
/output/<id>.out (or $MAKEFUN_OUTPUT_DIR), falling back to stdin/stdout
only when no input file exists. Weights are exact integers, never float.
"""

import gc

gc.disable()

import os
import sys
from heapq import heappop, heappush

_WS = bytes.maketrans(b" \t\r\n", b",,,,")
OUT_EXT = ".out"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    in_name = None
    try:
        for nm in os.listdir(in_dir):
            if nm.endswith(".in"):
                in_name = nm
                break
    except OSError:
        pass
    if in_name is not None:
        with open(os.path.join(in_dir, in_name), "rb") as f:
            data = f.read()
        to_file = True
    else:
        data = sys.stdin.buffer.read()
        to_file = False

    if len(data) > 20000:
        try:
            import json

            nums = json.loads(b"[" + data.strip().translate(_WS) + b"]")
        except Exception:
            nums = list(map(int, data.split()))
    else:
        nums = list(map(int, data.split()))

    n = nums[0]
    m = nums[1]
    q = nums[2]
    adj = [[] for _ in range(n)]
    i = 3
    for _ in range(m):
        u = nums[i]
        v = nums[i + 1]
        w = nums[i + 2]
        i += 3
        adj[u].append((v, w))
    srcs = {}
    for qi in range(q):
        s = nums[i]
        t = nums[i + 1]
        i += 2
        d = srcs.get(s)
        if d is None:
            srcs[s] = {t: [qi]}
        else:
            lst = d.get(t)
            if lst is None:
                d[t] = [qi]
            else:
                lst.append(qi)

    ans = [-1] * q
    k = (n - 1).bit_length()
    mask = (1 << k) - 1
    dist = [0] * n
    seen = [0] * n
    token = 0
    for s, tmap in srcs.items():
        token += 1
        seen[s] = token
        dist[s] = 0
        tgt = bytearray(n)
        for t in tmap:
            tgt[t] = 1
        rem = len(tmap)
        if tgt[s]:
            tgt[s] = 0
            for qi in tmap[s]:
                ans[qi] = 0
            rem -= 1
        heap = [s]
        while heap and rem:
            key = heappop(heap)
            d = key >> k
            u = key & mask
            if seen[u] != token or d != dist[u]:
                continue
            if tgt[u]:
                tgt[u] = 0
                for qi in tmap[u]:
                    ans[qi] = d
                rem -= 1
                if not rem:
                    break
            for v, w in adj[u]:
                nd = d + w
                if seen[v] != token or nd < dist[v]:
                    seen[v] = token
                    dist[v] = nd
                    heappush(heap, (nd << k) | v)

    out = "\n".join(map(str, ans))
    if to_file:
        os.makedirs(out_dir, exist_ok=True)
        op = os.path.join(out_dir, in_name[:-3] + OUT_EXT)
        with open(op, "w", encoding="ascii") as f:
            f.write(out)
            f.write("\n")
        os.chmod(op, 0o644)
    else:
        sys.stdout.write(out)
        sys.stdout.write("\n")
        sys.stdout.flush()
    os._exit(0)


main()
