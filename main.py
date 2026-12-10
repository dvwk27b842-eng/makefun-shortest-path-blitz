#!/usr/bin/env python3
"""Shortest Path Blitz: fastest single-source shortest path solver.

Reads one case from a file and writes one exact shortest-path distance
per query. File-based I/O, as the grader runs it: reads /input/<id>.in,
writes /output/<id>.out (MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR override).
Falls back to stdin/stdout only when no /input directory exists, so the
listing's sample check (piped stdin/stdout) works too.

Algorithm: Dijkstra's algorithm with a binary heap (heapq), run once per
distinct query source, stopping as soon as every target asked from that
source is settled (a node popped from the heap holds its final distance).
Queries sharing a source share the run; duplicate (source, target) pairs
share one answer. All arithmetic is exact integers: path totals can pass
2**53, so no floats anywhere. Zero-weight edges and cycles are handled by
plain Dijkstra (weights are non-negative); s == t answers 0 because the
source is settled first with distance 0; unreachable targets stay -1.

Speed notes: the whole input is parsed in one split/map pass; adjacency
is a list of (neighbour, weight) lists; per-source distance arrays are
plain int lists; heap push/pop are bound locally. Nothing is allocated
per query, only per distinct source.
"""

import heapq
import os
import sys

INF = 1 << 62


def solve(data):
    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]
    q = nums[2]
    adj = [[] for _ in range(n)]
    p = 3
    for _ in range(m):
        u = nums[p]
        v = nums[p + 1]
        w = nums[p + 2]
        p += 3
        adj[u].append((v, w))
    # Group queries by source; within a source, by target (duplicates share).
    by_src = {}
    for qi in range(q):
        s = nums[p]
        t = nums[p + 1]
        p += 2
        d = by_src.get(s)
        if d is None:
            by_src[s] = {t: [qi]}
        else:
            lst = d.get(t)
            if lst is None:
                d[t] = [qi]
            else:
                lst.append(qi)
    ans = [""] * q
    heappush = heapq.heappush
    heappop = heapq.heappop
    for src, targets in by_src.items():
        dist = [INF] * n
        dist[src] = 0
        heap = [(0, src)]
        remaining = len(targets)
        while heap and remaining:
            du, u = heappop(heap)
            if du != dist[u]:
                continue
            lst = targets.get(u)
            if lst is not None:
                for qi in lst:
                    ans[qi] = du
                remaining -= 1
                if not remaining:
                    break
            for v, w in adj[u]:
                nd = du + w
                if nd < dist[v]:
                    dist[v] = nd
                    heappush(heap, (nd, v))
        if remaining:
            for t, lst in targets.items():
                if ans[lst[0]] == "":
                    for qi in lst:
                        ans[qi] = -1
    return "\n".join(str(a) for a in ans) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if os.path.isdir(in_dir):
        names = [nm for nm in os.listdir(in_dir) if nm.endswith(".in")]
        if not names:
            return
        name = names[0]
        cid = name[:-3]
        with open(os.path.join(in_dir, name), "rb") as f:
            data = f.read()
        result = solve(data)
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, cid + ".out")
        with open(out_path, "w") as f:
            f.write(result)
        # The grader reads outputs as another user: make the file
        # readable by everyone regardless of this process's umask.
        os.chmod(out_path, 0o644)
    else:
        sys.stdout.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
