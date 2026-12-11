"""Maze Solver (CS314 - Graph Algorithms mini project).

Solves a grid maze with BFS (shortest path) and DFS (any path) and can animate
both in the terminal.

Maze format (text): '#' wall, ' ' open cell, 'S' start, 'E' end.

Usage:
    python maze_solver.py                       # random 21x41 maze, static result
    python maze_solver.py --animate             # animate BFS then DFS
    python maze_solver.py --maze examples/small.txt
    python maze_solver.py --size 31x61 --seed 7
"""

import argparse
import os
import random
import sys
import time
from collections import deque

DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # up, down, left, right


# ----------------------------------------------------------------------------
# Maze loading / generation
# ----------------------------------------------------------------------------


def parse_maze(text):
    """Return (grid, start, end). grid is a list of lists of characters."""
    grid = [list(line) for line in text.splitlines() if line.strip("\n") != ""]
    width = max(len(r) for r in grid)
    for r in grid:
        r.extend("#" * (width - len(r)))  # pad ragged lines with walls
    start = end = None
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch == "S":
                start = (r, c)
            elif ch == "E":
                end = (r, c)
    if start is None or end is None:
        raise ValueError("maze must contain both 'S' and 'E'")
    return grid, start, end


def generate_maze(rows, cols, seed=None, loops=0.0):
    """Random maze (iterative DFS / recursive backtracker).

    rows and cols are forced to odd numbers. Start is top-left, end bottom-right.
    A perfect maze has exactly one path, so BFS and DFS would always agree;
    `loops` (0..1) knocks down that fraction of the inner walls that separate
    two open cells, creating several routes so BFS and DFS can differ.
    """
    rng = random.Random(seed)
    rows += (rows % 2 == 0)
    cols += (cols % 2 == 0)
    grid = [["#"] * cols for _ in range(rows)]
    grid[1][1] = " "
    stack = [(1, 1)]
    while stack:
        r, c = stack[-1]
        options = []
        for dr, dc in DIRS:
            nr, nc = r + 2 * dr, c + 2 * dc
            if 0 < nr < rows - 1 and 0 < nc < cols - 1 and grid[nr][nc] == "#":
                options.append((nr, nc, dr, dc))
        if options:
            nr, nc, dr, dc = rng.choice(options)
            grid[r + dr][c + dc] = " "
            grid[nr][nc] = " "
            stack.append((nr, nc))
        else:
            stack.pop()
    if loops > 0:
        walls = []
        for r in range(1, rows - 1):
            for c in range(1, cols - 1):
                if grid[r][c] != "#":
                    continue
                horiz = grid[r][c - 1] != "#" and grid[r][c + 1] != "#"
                vert = grid[r - 1][c] != "#" and grid[r + 1][c] != "#"
                if horiz or vert:
                    walls.append((r, c))
        for r, c in rng.sample(walls, int(len(walls) * loops)):
            grid[r][c] = " "
    start, end = (1, 1), (rows - 2, cols - 2)
    grid[start[0]][start[1]] = "S"
    grid[end[0]][end[1]] = "E"
    return grid, start, end


# ----------------------------------------------------------------------------
# Solvers. Both return (path or None, visited_order)
# ----------------------------------------------------------------------------


def neighbors(grid, cell):
    r, c = cell
    for dr, dc in DIRS:
        nr, nc = r + dr, c + dc
        if 0 <= nr < len(grid) and 0 <= nc < len(grid[0]) and grid[nr][nc] != "#":
            yield (nr, nc)


def _rebuild(parent, end):
    path = []
    cur = end
    while cur is not None:
        path.append(cur)
        cur = parent[cur]
    return path[::-1]


def bfs(grid, start, end):
    """Breadth-first search: always finds a SHORTEST path (fewest steps)."""
    parent = {start: None}
    order = []
    queue = deque([start])
    while queue:
        cur = queue.popleft()
        order.append(cur)
        if cur == end:
            return _rebuild(parent, end), order
        for nxt in neighbors(grid, cur):
            if nxt not in parent:
                parent[nxt] = cur
                queue.append(nxt)
    return None, order


def dfs(grid, start, end):
    """Depth-first search (iterative stack): finds A path, not necessarily shortest."""
    parent = {start: None}
    order = []
    stack = [start]
    seen = set()
    while stack:
        cur = stack.pop()
        if cur in seen:
            continue
        seen.add(cur)
        order.append(cur)
        if cur == end:
            return _rebuild(parent, end), order
        for nxt in neighbors(grid, cur):
            if nxt not in seen:
                parent[nxt] = cur  # last discoverer wins; fine for DFS
                stack.append(nxt)
    return None, order


# ----------------------------------------------------------------------------
# Rendering
# ----------------------------------------------------------------------------


def render(grid, visited=(), path=(), start=None, end=None):
    out = [row[:] for row in grid]
    for r, c in visited:
        if out[r][c] == " ":
            out[r][c] = "."
    for r, c in path:
        if out[r][c] in (" ", "."):
            out[r][c] = "*"
    return "\n".join("".join(row) for row in out)


def animate(grid, start, end, name, path, order, delay):
    """Terminal animation: show cells as they are explored, then the path."""
    step = max(1, len(order) // 200)  # keep big mazes watchable
    for i in range(0, len(order), step):
        sys.stdout.write("\033[H\033[J")
        print(f"{name}: exploring... {min(i + step, len(order))}/{len(order)} cells")
        print(render(grid, order[: i + step]))
        sys.stdout.flush()
        time.sleep(delay)
    sys.stdout.write("\033[H\033[J")
    if path:
        print(f"{name}: path found, {len(path) - 1} steps, {len(order)} cells explored")
    else:
        print(f"{name}: no path")
    print(render(grid, order, path or ()))
    time.sleep(1.0)


def summary(name, path, order):
    if path is None:
        return f"{name:>4}: no path (explored {len(order)} cells)"
    return f"{name:>4}: path length = {len(path) - 1:>4} steps | cells explored = {len(order):>5}"


# ----------------------------------------------------------------------------
# CLI
# ----------------------------------------------------------------------------


def main():
    p = argparse.ArgumentParser(description="BFS vs DFS maze solver")
    p.add_argument("--maze", help="path to a text maze file")
    p.add_argument("--size", default="21x41", help="random maze size ROWSxCOLS")
    p.add_argument("--seed", type=int, default=None, help="random maze seed")
    p.add_argument("--loops", type=float, default=0.15,
                   help="fraction of extra walls removed (0 = perfect maze, one path)")
    p.add_argument("--animate", action="store_true", help="animate in the terminal")
    p.add_argument("--delay", type=float, default=0.03, help="seconds per frame")
    args = p.parse_args()

    if args.maze:
        with open(args.maze) as f:
            grid, start, end = parse_maze(f.read())
    else:
        rows, cols = (int(x) for x in args.size.lower().split("x"))
        grid, start, end = generate_maze(rows, cols, args.seed, args.loops)

    results = [("BFS", *bfs(grid, start, end)), ("DFS", *dfs(grid, start, end))]

    if args.animate and os.isatty(1):
        for name, path, order in results:
            animate(grid, start, end, name, path, order, args.delay)
    else:
        for name, path, order in results:
            print(f"--- {name} ---")
            print(render(grid, order, path or ()))
            print()

    print("Legend: S start, E end, '.' explored, '*' final path, '#' wall\n")
    for name, path, order in results:
        print(summary(name, path, order))


if __name__ == "__main__":
    main()
