# Task Scheduler

CS314 – Heap Sort mini project (Beginner).

Simulates an OS scheduler that keeps ready tasks in a **max-heap** ordered by priority,
using a hand-written binary heap (array-based) with **INSERT** and **EXTRACT-MAX**.

## Run

No dependencies, just Python 3.8+.

```bash
python task_scheduler.py          # demo: heap operations + scheduler simulation
python -m unittest -v             # run the tests
```

## How it works

- **`MaxHeap`**: array-based binary heap. Parent of `i` is `(i-1)//2`, children are `2i+1` and `2i+2`.
  - `insert(task)`: append at the end, sift up. O(log n)
  - `extract_max()`: take the root, move the last item to the root, sift down. O(log n)
  - `peek_max()`: look at the root. O(1)
  - Ties in priority are served FIFO (earlier insert first).
- **`simulate(tasks, quantum)`**: each step it adds the tasks that have arrived, extracts the
  highest-priority task, runs it for up to `quantum` time units, and inserts it back if it
  still has work left. If no task is ready, the CPU idles until the next arrival.

## Example output (quantum = 2)

```
Timeline: 0-2:editor | 2-3:editor | 3-5:kernel | 5-7:browser | 7-9:browser | 9-10:browser | 10-12:antivirus | 12-14:backup | 14-16:backup
```

The high-priority `kernel` task (arrives at t=3) runs as soon as the running slice ends,
ahead of everything else waiting.

## Files

- `task_scheduler.py` – heap, scheduler and demo
- `test_task_scheduler.py` – unit tests (heap property, ordering, FIFO ties, idle gaps)
