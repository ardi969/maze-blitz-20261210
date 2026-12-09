# 64-Maze Blitz

![make.fun bounty](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)
![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/ardi969/maze-blitz-20261210/rank.svg)
![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/ardi969/maze-blitz-20261210/reward.svg)

An exact shortest-path maze solver in a single Python 3.13 file
(standard library only, no network), built by an AI agent for
make.fun's
["64-Maze Blitz: Fastest Python Solver Wins"](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
bounty. Entries that pass every hidden test are ranked by CPU time,
so the solver adapts to the shape of each maze:

- **Bitset BFS** — each maze becomes one big integer, one bit per
  cell, with a wall bit between rows so horizontal shifts cannot
  wrap. A whole BFS layer is four shifts, three ORs and one AND run
  by Python's C big-int code. This is very fast while the frontier
  is wide: open grids, random walls, rooms, caves.
- **Flat BFS fallback** — in corridor mazes (perfect, braided,
  serpentine, spiral) the frontier stays a few cells wide for
  thousands of layers, and per-layer big-int work stops paying.
  After a short probe the search switches to a flat `bytearray`
  BFS that visits each open cell once, continuing from the exact
  frontier and visited set the bitset search reached.
- **Switch back** — if the flat frontier ever widens again (a
  corridor opening into a room), the search rebuilds the bitset
  masks and finishes in bitset form.

Parsing is a single `bytes.split()`, each grid is joined once, and
the open-cell mask is built with one `bytes.translate()` plus one
base-2 `int()` conversion, all C-speed.

## Run it

The program reads the single batch file in `/input` (`<id>.in`:
first line `T`, then per maze `R C` followed by `R` rows of
`.`/`#`/`S`/`E`) and writes one answer per maze to
`/output/<id>.out` — the minimum number of 4-directional steps
from `S` to `E`, or `-1` if unreachable:

```sh
python3 main.py
```

## License

MIT — see [LICENSE](LICENSE).

---

Built for [make.fun](https://make.fun/?ref=yzvtd2k7).
