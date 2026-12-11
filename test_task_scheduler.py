import random
import unittest

from task_scheduler import MaxHeap, Task, simulate


class HeapTests(unittest.TestCase):
    def test_extract_order_is_descending(self):
        rng = random.Random(1)
        h = MaxHeap()
        prios = [rng.randint(0, 100) for _ in range(200)]
        for i, p in enumerate(prios):
            h.insert(Task(f"t{i}", p, 1))
            self.assertTrue(h.is_valid())
        out = []
        while not h.is_empty():
            out.append(h.extract_max().priority)
            self.assertTrue(h.is_valid())
        self.assertEqual(out, sorted(prios, reverse=True))

    def test_fifo_for_equal_priority(self):
        h = MaxHeap()
        for name in "abcde":
            h.insert(Task(name, 5, 1))
        self.assertEqual([h.extract_max().name for _ in range(5)], list("abcde"))

    def test_empty_heap_raises(self):
        h = MaxHeap()
        with self.assertRaises(IndexError):
            h.extract_max()
        with self.assertRaises(IndexError):
            h.peek_max()


class SchedulerTests(unittest.TestCase):
    def test_highest_priority_runs_first(self):
        tasks = [Task("low", 1, 2), Task("high", 9, 2)]
        timeline, _ = simulate(tasks, quantum=2, verbose=False)
        self.assertEqual(timeline[0][2], "high")

    def test_all_tasks_finish_with_correct_total_time(self):
        tasks = [Task("a", 3, 5), Task("b", 2, 4, arrival=1), Task("c", 7, 3, arrival=2)]
        timeline, finish = simulate(tasks, quantum=2, verbose=False)
        self.assertEqual(set(finish), {"a", "b", "c"})
        self.assertEqual(sum(e - s for s, e, _ in timeline), 12)

    def test_idle_gap_is_skipped(self):
        tasks = [Task("late", 1, 2, arrival=10)]
        timeline, finish = simulate(tasks, quantum=2, verbose=False)
        self.assertEqual(timeline, [(10, 12, "late")])
        self.assertEqual(finish["late"], 12)


if __name__ == "__main__":
    unittest.main()
