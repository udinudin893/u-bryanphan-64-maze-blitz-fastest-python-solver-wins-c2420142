#!/usr/bin/env python3
"""64-Maze Blitz: fastest Python maze solver.

Bidirectional single-big-int bit-parallel BFS.

Each maze is one Python int with stride W = C + 2: one wall-padding bit on
each side of every row, so a horizontal shift can never leak across rows
and a vertical shift is exactly W bits.  Per BFS level the frontier is a
handful of C-implemented big-int ops:

    frontier = ((f << 1) | (f >> 1) | (f << W) | (f >> W)) & open & ~visited

The search runs from both ends in strict alternation (S first).  The
meeting test against the other side's visited set is skipped while
ds + de + 1 < Manhattan(S, E), because no meeting can exist before then
(any meeting would imply a path shorter than the Manhattan lower bound).
The first meeting found is the shortest path: the middle cell of any
shortest path is reached no later than round ceil(d*/2), so no later,
longer meeting can be reported first.

I/O contract: if /input holds a *.in file, read it and write the answers
to /output/<id>.out (same <id>); otherwise read stdin and write stdout.
MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR override the directories (test
seam only; unset in grading, so grading behaviour is exactly /input
and /output).  Stdlib only, deterministic, no per-cell Python loops.
"""

import os
import sys

INPUT_DIR = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
_TABLE = bytes.maketrans(b".#SE", b"1011")


def solve_batch(data):
    toks = data.split()
    t = int(toks[0])
    i = 1
    out = []
    for _ in range(t):
        R = int(toks[i])
        C = int(toks[i + 1])
        i += 2
        rows = toks[i:i + R]
        i += R
        W = C + 2
        parts = []
        sr = sc = er = ec = -1
        for r, row in enumerate(rows):
            j = row.find(b"S")
            if j >= 0:
                sr, sc = r, j
            j = row.find(b"E")
            if j >= 0:
                er, ec = r, j
            parts.append(b"0" + row.translate(_TABLE) + b"0")
        open_mask = int(b"".join(parts), 2)
        # Bit index of (row r, col c): (R-1-r)*W + (W-2-c).  A shift by 1
        # moves one column, a shift by W moves one row; padding bits are 0
        # in open_mask, so shifts can never cross a row boundary or an edge.
        sbit = 1 << ((R - 1 - sr) * W + (W - 2 - sc))
        ebit = 1 << ((R - 1 - er) * W + (W - 2 - ec))
        man = abs(sr - er) + abs(sc - ec)
        fs = vs = sbit
        ds = 0
        fe = ve = ebit
        de = 0
        ans = -1
        while True:
            nf = ((fs << 1) | (fs >> 1) | (fs << W) | (fs >> W)) & open_mask & ~vs
            if not nf:
                break
            if ds + de + 1 >= man and nf & ve:
                ans = ds + de + 1
                break
            vs |= nf
            fs = nf
            ds += 1
            nf = ((fe << 1) | (fe >> 1) | (fe << W) | (fe >> W)) & open_mask & ~ve
            if not nf:
                break
            if ds + de + 1 >= man and nf & vs:
                ans = ds + de + 1
                break
            ve |= nf
            fe = nf
            de += 1
        out.append(str(ans))
    return ("\n".join(out) + "\n").encode()


def main():
    in_name = None
    if os.path.isdir(INPUT_DIR):
        for name in sorted(os.listdir(INPUT_DIR)):
            if name.endswith(".in"):
                in_name = name
                break
    if in_name is not None:
        with open(os.path.join(INPUT_DIR, in_name), "rb") as f:
            data = f.read()
        result = solve_batch(data)
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        out_name = in_name[:-3] + ".out"
        with open(os.path.join(OUTPUT_DIR, out_name), "wb") as f:
            f.write(result)
    else:
        data = sys.stdin.buffer.read()
        sys.stdout.buffer.write(solve_batch(data))


if __name__ == "__main__":
    main()
