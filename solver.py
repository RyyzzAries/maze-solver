#!/usr/bin/env python3
"""Fastest maze shortest-path length solver (Python 3.13 compatible).

Reads one grid maze from stdin (or a file named on the command line) and
writes the length, in moves/edges, of the shortest path from S to E,
or -1 when no path exists.

Accepted input (flexible, since the bounty brief does not pin a format):
  * plain grid rows, e.g.
        #####
        #S..#
        #.###
        #..E#
        #####
  * an optional leading dimension line such as "5 5" or "5x5"
  * cells optionally separated by spaces: "# S . . #"
  * walls: # 1 X x ; free cells: . 0 space ; start S ; goal E
    (lowercase s/e also accepted)

Algorithm: bidirectional BFS over a flat, border-padded grid.
  * walls in a bytearray, distances in array('i')
  * the smaller frontier is expanded one level at a time
  * no parent tracking: only the length is required
"""
import sys
from array import array

_TABLE = bytes(1 if i in b"#1Xx" else 0 for i in range(256))


def solve(data: bytes) -> int:
    rows = []
    for line in data.splitlines():
        line = line.rstrip(b"\r")
        if not line.strip():
            continue
        if b" " in line or b"\t" in line:
            toks = line.split()
            if toks and all(len(t) == 1 for t in toks):
                line = b"".join(toks)
        # Skip a leading dimension line like "5 5" / "5x5" / "5,5".
        if not rows:
            probe = line.replace(b"x", b" ").replace(b",", b" ").split()
            if probe and all(t.isdigit() for t in probe) and len(probe) <= 2:
                continue
        rows.append(line)
    if not rows:
        return -1

    h = len(rows)
    w = max(len(r) for r in rows)
    W = w + 2
    N = W * (h + 2)
    walls = bytearray(b"\x01") * N
    start = goal = -1
    for y, row in enumerate(rows):
        base = (y + 1) * W + 1
        # Mark free cells; anything not a wall char is traversable.
        walls[base:base + len(row)] = row.translate(_TABLE)
        i = row.find(b"S")
        if i < 0:
            i = row.find(b"s")
        if i >= 0:
            start = base + i
        i = row.find(b"E")
        if i < 0:
            i = row.find(b"e")
        if i >= 0:
            goal = base + i
    if start < 0 or goal < 0:
        return -1
    if start == goal:
        return 0

    dist_a = array("i", [-1]) * N
    dist_b = array("i", [-1]) * N
    dist_a[start] = 0
    dist_b[goal] = 0
    front_a = [start]
    front_b = [goal]
    da = db = 0
    best = -1
    offsets = (-W, W, -1, 1)

    while front_a and front_b:
        if best >= 0 and da + db + 1 >= best:
            break
        if len(front_a) <= len(front_b):
            front, dist, other = front_a, dist_a, dist_b
            nd = da + 1
            da = nd
            is_a = True
        else:
            front, dist, other = front_b, dist_b, dist_a
            nd = db + 1
            db = nd
            is_a = False
        nxt = []
        append = nxt.append
        for u in front:
            for off in offsets:
                v = u + off
                if walls[v]:
                    continue
                od = other[v]
                if od >= 0:
                    cand = nd + od
                    if best < 0 or cand < best:
                        best = cand
                elif dist[v] < 0:
                    dist[v] = nd
                    append(v)
        if is_a:
            front_a = nxt
        else:
            front_b = nxt
    return best


def main() -> None:
    if len(sys.argv) > 1:
        with open(sys.argv[1], "rb") as fh:
            data = fh.read()
    else:
        data = sys.stdin.buffer.read()
    sys.stdout.write(str(solve(data)) + "\n")


if __name__ == "__main__":
    main()
