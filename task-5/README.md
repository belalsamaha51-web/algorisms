# Maze Solver

CS314 – Graph Algorithms mini project (Beginner).

Solves a grid maze with **BFS** (always the shortest path) and **DFS** (any path),
compares them, and can animate both in the terminal.

## Run

No dependencies, just Python 3.8+.

```bash
python maze_solver.py                         # random 21x41 maze, static result
python maze_solver.py --animate               # animate BFS, then DFS
python maze_solver.py --maze examples/small.txt
python maze_solver.py --size 31x61 --seed 7   # reproducible bigger maze
python maze_solver.py --loops 0               # perfect maze (only one path)
python -m unittest -v                         # run the tests
```

Maze file format: `#` wall, space = open, `S` start, `E` end.

Legend in the output: `.` explored cell, `*` final path.

## How it works

The maze is a graph: every open cell is a node, and neighbouring open cells
(up/down/left/right) are connected by an edge.

| | BFS | DFS |
|---|---|---|
| Data structure | queue (`deque`) | stack (list, iterative) |
| Path found | **shortest** (fewest steps) | any path, often much longer |
| Cells explored | often more | often fewer |
| Time | O(V + E) | O(V + E) |

BFS explores level by level, so the first time it reaches `E` is guaranteed to be
via the fewest steps. DFS dives down one corridor as far as it can before backing up,
so it can get lucky and explore few cells, but its path is not guaranteed to be short.

Example (seed 3, 21x41, with loops):

```
 BFS: path length =   72 steps | cells explored =   438
 DFS: path length =  112 steps | cells explored =   125
```

In a *perfect* maze (no loops) there is exactly one path, so both give the same
length. The generator adds loops by default (`--loops 0.15`) so the difference shows.

Random mazes are built with an iterative DFS "recursive backtracker".

## Files

- `maze_solver.py` – maze generator/parser, BFS, DFS, rendering, terminal animation
- `test_maze_solver.py` – unit tests (valid paths, BFS shortest, no-path case, parsing)
- `examples/small.txt` – a small hand-made maze
