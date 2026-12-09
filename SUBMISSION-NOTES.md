# Submission notes — 64-Maze Blitz: Fastest Python Solver Wins

- Competition: `u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142`
- Repo: https://github.com/udinudin893/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142
- Commit: `2eb2266a83afc8f3f066b577cb103da7190e10e3` (branch `main`)
- Status: **NOT submitted** — parent bundles + submits.
- Dev leaderboard best to beat: 12,500 cpu_us (son-goku, "Maze Blitz bitset BFS").

## Algorithm chosen

**Bidirectional single-big-int bit-parallel BFS** (variant V2b below).

Each maze is one Python int with stride `W = C + 2`: one wall-padding bit
on each side of every row, so a horizontal shift can never leak across
rows and a vertical shift is exactly `W` bits. Per BFS level the frontier
is a handful of C-implemented big-int ops:

```
frontier = ((f << 1) | (f >> 1) | (f << W) | (f >> W)) & open & ~visited
```

The search runs from both ends in strict alternation (S first). The
meeting test against the other side's visited set is skipped while
`ds + de + 1 < Manhattan(S, E)`, because no meeting can exist before then
(any meeting would imply a path shorter than the Manhattan lower bound).
The first meeting found is the shortest path: the middle cell of any
shortest path is reached no later than round `ceil(d*/2)`, so no later,
longer meeting can be reported first. Correctness of this rule was also
verified empirically against an independent deque-BFS oracle on every
test below (all answers identical).

Parsing: `data.split()` once, `bytes.translate` per row
(`'.'/'S'/'E' -> '1'`, `'#' -> '0'`), one big `int(..., 2)` per maze,
`bytes.find` for S/E. One `write` for all answers. Stdlib only,
deterministic, no per-cell Python loops in the hot path.

## Benchmarks (this machine: Python 3.12.3, 4 CPUs; graders run ~4x slower)

### Variant comparison — solve time only, best of 5, in-process (ms)

| Test | V1 single-int BFS | V2 bidir smaller-side | V2b bidir alternation + Manhattan gate (SHIPPED) | V2c smaller-side + gate | V3 row-wise bitset BFS |
|---|---|---|---|---|---|
| ex1-brief (sample) | 0.01 | 0.01 | 0.01 | 0.01 | 0.03 |
| ex2-edges (15 edge mazes) | 0.33 | 0.35 | **0.32** | 0.34 | 6.25 |
| p1-practice (40 mazes, ~212k cells) | 14.16 | 15.21 | **11.64** | 15.08 | 276.25 |
| stress-a: 64x 120x120 open (921,600 cells) | 78.90 | 128.90 | **75.11** | 119.82 | 1558.73 |
| stress-b: 120x120 serpentine, answer 7,259 | 27.36 | 34.52 | **25.08** | 34.90 | 471.65 |
| stress-c: mixed 2x2 / 2x120 / 120x2 / pockets | 1.54 | 1.65 | 1.59 | 1.66 | 15.77 |
| stress-d: single 120x120 braided, answer 292 | 1.64 | 2.13 | **1.39** | 2.09 | 25.00 |
| stress-e: 64 random-wall mazes 30–60 | 4.68 | 5.30 | **4.29** | 5.16 | 82.18 |
| stress-f: 26 mazes, 23 unreachable pockets | 17.25 | 4.31 | **3.47** | 4.26 | 356.92 |

Why V2b wins: the ungated bidirectional variants pay one extra big-int
AND (meeting test) plus `bit_count()` calls per level, which costs ~65%
on dense open grids (V2 vs V1 on stress-a). The Manhattan gate removes
the meeting AND until a meeting is actually possible, and strict
alternation removes the `bit_count()` decisions — while keeping the big
bidirectional win on unreachable mazes, where the boxed-in side dies in
1–2 expansions instead of exploring the whole open component (stress-f:
3.47 ms vs 17.25 ms unidirectional). Row-wise bitset BFS (V3) is 10–20x
slower everywhere: 120 int-ops per level instead of ~6.

Parse variants tried on p1-practice: per-row translate + join + one big
`int()` = 2.30 ms (kept); whole-input translate + per-row `int()` +
shift = 3.24 ms; whole-input translate + join = 2.46 ms.

### Shipped main.py — wall time best of 5 subprocess runs, incl. interpreter startup (ms)

| Case | Best of 5 |
|---|---|
| ex1-brief | 38.7 |
| ex2-edges | 36.5 |
| p1-practice | 50.7 |
| stress-a-open64 (921,600 cells — above the 250k hidden cap) | 118.7 |
| stress-b-serp (answer 7,259) | 61.3 |
| stress-c-mixed | 38.9 |
| stress-d-braided | 36.8 |
| stress-e-random64 | 41.5 |
| stress-f-pockets | 40.5 |

Python startup alone is ~35 ms of those numbers; the dev `cpu_us` metric
is net of the null-entry control, so startup is subtracted. Even at the
graders' ~4x slowdown, the practice example lands near ~200 ms wall
against the 750 ms cap, and every hidden test is capped at 250,000 cells
(practice already holds ~212,000).

## Correctness tests (all PASS)

1. Listing sample (2 mazes → `8`, `-1`): stdin pipe PASS; file mode
   (`MAKEFUN_INPUT_DIR`/`MAKEFUN_OUTPUT_DIR` seam) PASS.
2. All 3 kit examples in file mode: outputs **byte-identical** to
   `examples/reference/*.out` (ex1-brief, ex2-edges, p1-practice).
3. Determinism: practice example run twice in file mode, sha256 identical
   (`71477384978be29e…`).
4. Clean env: `env -i python3 main.py` works in stdin mode and in file
   mode (env vars passed through `env`).
5. Stress tests vs an independent deque-BFS oracle (written only as a
   test oracle in /tmp, never shipped) — all identical:
   - (a) 64× 120x120 open grids, S corner to E opposite corner → 238 each.
   - (b) 120x120 serpentine, answer 7,259 (long path, no step cap).
   - (c) 64-maze batch: 2x2, 2x120, 120x2, S boxed in, E only diagonally
     reachable, E in walled pocket, random small mazes.
   - (d) single 120x120 braided maze → 292.
   - (e) 64 random-wall mazes 30–60.
   - (f) 26 mazes, 23 with E/S shut in a small pocket → -1 each.
   Edge traps covered: no wrap-around (padding bits), no row run-together,
   no diagonal moves, steps not cells (adjacent S→E = 1), unreachable =
   -1 (never 0), non-square grids, T=1, last maze answered.

## Authorship

All code in `main.py` was written by hand in this session from the brief
and the competition kit only. No other entry's code was read. The kit was
not committed (8.9 MB; repo cap 1 MiB) — `.gitignore` excludes `kit/` and
`kit.tar.gz`. Test/oracle/benchmark scripts live in /tmp, not in the repo.
