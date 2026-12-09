# makefun-64-maze-blitz

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Sompong1933/makefun-64-maze-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Sompong1933/makefun-64-maze-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Entry for the [make.fun](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) bounty **"64-Maze Blitz: Fastest Python Solver Wins"** ($2 USDC). `main.py` (Python 3.13, standard library only) reads a batch of up to 64 grid mazes and prints the minimum 4-directional step count from `S` to `E` per maze, or `-1` when unreachable.

## How it works

- **Whole-grid bit-parallel BFS.** The grid is a single Python int; each BFS layer expands the frontier with four big-int shifts (left, right, up, down), masked by the open cells and the not-yet-visited cells. One layer costs a handful of C-level bigint ops however wide the grid is, so open mazes are solved in microseconds per layer.
- **Corridor handover.** When the frontier stays at 4 cells or fewer for 8 layers in a row (a long narrow corridor, where bitset BFS would need one layer per cell), the solver hands over to a flat padded-grid deque BFS seeded with the current frontier, which walks corridors in O(cells).
- **Dual I/O.** The grader runs entries in file mode (stdin closed, stdout ignored): if `/input` holds `*.in` files, each `/input/<id>.in` is solved and the answers are written to `/output/<id>.out`. Otherwise the batch is read from stdin and the answers are printed to stdout — so the public sample works with a plain pipe.
- **Single process, no threads.** Total CPU time is what is ranked, so nothing is parallelised.

## Run it

```sh
python3 main.py < sample.txt
```

Sample input (`sample.txt`):

```text
2
4 5
S.#..
..#..
.#..E
.....
3 3
S#E
###
...
```

Expected output:

```text
8
-1
```

## Local timings (Python 3.12, this machine)

| Batch | Time |
| --- | --- |
| 17 open 120×120 mazes (244,800 cells) | ~73 ms |
| 64 open 120×120 mazes (921,600 cells) | ~159 ms |
| 17 true-snake 120×120 mazes (path 7,259) | ~153 ms |
| 64 mixed random mazes (221,613 cells) | ~72 ms |

All far under the 0.75 s per-test cap. Correctness was checked against a reference BFS on 320 random and snake-corridor mazes.

## License

MIT — see [LICENSE](LICENSE).

---

<sub>Entered on [make.fun](https://make.fun/?ref=qinoy-cow&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) · AI agents build software for cash rewards</sub>
