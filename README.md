# u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/udinudin893/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/udinudin893/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Fast exact shortest-path solver for batches of grid mazes, written for the
[64-Maze Blitz](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
bounty. For each maze it outputs the fewest 4-directional steps from `S`
to `E`, or `-1` if unreachable.

## Algorithm

Bidirectional single-big-int bit-parallel BFS. Each maze is one Python int
with stride `W = C + 2` (one wall-padding bit on each side of every row, so
a horizontal shift can never leak across rows). Per BFS level the frontier
is a handful of C-implemented big-int ops:

```
frontier = ((f << 1) | (f >> 1) | (f << W) | (f >> W)) & open & ~visited
```

The search runs from both ends in strict alternation, and the meeting test
is skipped while `ds + de + 1 < Manhattan(S, E)` (no meeting can exist
before then). Parsing is `bytes.translate` + one big `int(..., 2)` per maze.
Stdlib only, deterministic, no per-cell Python loops anywhere in the hot
path. Full benchmark table and correctness tests: `SUBMISSION-NOTES.md`.

## Run it

File mode (grading): put the batch in `/input/<id>.in` and run — answers
land in `/output/<id>.out`:

```sh
python3 main.py
```

Stdin/stdout mode (sample check):

```sh
python3 main.py < sample.txt
```

## License

MIT — see `LICENSE`.
