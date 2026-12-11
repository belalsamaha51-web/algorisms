import unittest

from maze_solver import bfs, dfs, generate_maze, parse_maze

SMALL = """\
#######
#S    #
# ### #
#     #
# ### #
#    E#
#######
"""

NO_PATH = """\
#######
#S # E#
#######
"""


def valid_path(grid, path, start, end):
    if path[0] != start or path[-1] != end:
        return False
    for (r1, c1), (r2, c2) in zip(path, path[1:]):
        if abs(r1 - r2) + abs(c1 - c2) != 1:
            return False
    return all(grid[r][c] != "#" for r, c in path)


class SolverTests(unittest.TestCase):
    def test_bfs_finds_shortest(self):
        grid, s, e = parse_maze(SMALL)
        path, _ = bfs(grid, s, e)
        self.assertTrue(valid_path(grid, path, s, e))
        self.assertEqual(len(path) - 1, 8)  # Manhattan distance, open maze

    def test_dfs_finds_valid_path(self):
        grid, s, e = parse_maze(SMALL)
        path, _ = dfs(grid, s, e)
        self.assertTrue(valid_path(grid, path, s, e))

    def test_no_path(self):
        grid, s, e = parse_maze(NO_PATH)
        self.assertIsNone(bfs(grid, s, e)[0])
        self.assertIsNone(dfs(grid, s, e)[0])

    def test_bfs_never_longer_than_dfs_on_random_mazes(self):
        for seed in range(30):
            grid, s, e = generate_maze(21, 41, seed=seed, loops=0.2)
            b, _ = bfs(grid, s, e)
            d, _ = dfs(grid, s, e)
            self.assertTrue(valid_path(grid, b, s, e))
            self.assertTrue(valid_path(grid, d, s, e))
            self.assertLessEqual(len(b), len(d))

    def test_perfect_maze_has_single_path(self):
        for seed in range(10):
            grid, s, e = generate_maze(21, 21, seed=seed, loops=0)
            b, _ = bfs(grid, s, e)
            d, _ = dfs(grid, s, e)
            self.assertEqual(len(b), len(d))

    def test_missing_start_raises(self):
        with self.assertRaises(ValueError):
            parse_maze("###\n# #\n###\n")


if __name__ == "__main__":
    unittest.main()
