"""Task Scheduler (CS314 - Heap Sort mini project).

Simulates an OS scheduler that keeps ready tasks in a MAX-HEAP ordered by
priority. Supports INSERT and EXTRACT-MAX on a hand-written binary heap
(stored in an array, children of i at 2i+1 and 2i+2).

Run the demo:
    python task_scheduler.py
"""

from dataclasses import dataclass, field


@dataclass
class Task:
    name: str
    priority: int          # bigger number = more important
    burst: int             # total CPU time needed
    arrival: int = 0       # time the task shows up
    remaining: int = field(init=False)

    def __post_init__(self):
        self.remaining = self.burst


class MaxHeap:
    """Binary max-heap of (priority, -seq, task).

    -seq makes equal priorities come out in FIFO order (earlier insert first).
    """

    def __init__(self):
        self._a = []
        self._seq = 0

    def __len__(self):
        return len(self._a)

    def is_empty(self):
        return not self._a

    @staticmethod
    def _parent(i):
        return (i - 1) // 2

    @staticmethod
    def _left(i):
        return 2 * i + 1

    @staticmethod
    def _right(i):
        return 2 * i + 2

    def insert(self, task):
        """INSERT: append at the end, then sift up. O(log n)."""
        self._a.append((task.priority, -self._seq, task))
        self._seq += 1
        self._sift_up(len(self._a) - 1)

    def peek_max(self):
        if not self._a:
            raise IndexError("peek from empty heap")
        return self._a[0][2]

    def extract_max(self):
        """EXTRACT-MAX: take the root, move last item to root, sift down. O(log n)."""
        if not self._a:
            raise IndexError("extract from empty heap")
        top = self._a[0][2]
        last = self._a.pop()
        if self._a:
            self._a[0] = last
            self._sift_down(0)
        return top

    def _sift_up(self, i):
        a = self._a
        while i > 0:
            p = self._parent(i)
            if a[i][:2] > a[p][:2]:
                a[i], a[p] = a[p], a[i]
                i = p
            else:
                break

    def _sift_down(self, i):
        a = self._a
        n = len(a)
        while True:
            l, r, largest = self._left(i), self._right(i), i
            if l < n and a[l][:2] > a[largest][:2]:
                largest = l
            if r < n and a[r][:2] > a[largest][:2]:
                largest = r
            if largest == i:
                break
            a[i], a[largest] = a[largest], a[i]
            i = largest

    def is_valid(self):
        """Check the max-heap property (used by the tests)."""
        return all(
            self._a[self._parent(i)][:2] >= self._a[i][:2]
            for i in range(1, len(self._a))
        )

    def snapshot(self):
        """Array view of the heap as 'name(priority)' strings."""
        return [f"{t.name}({p})" for p, _, t in self._a]


def simulate(tasks, quantum=2, verbose=True):
    """Run the scheduler.

    Every step: add tasks that have arrived, EXTRACT-MAX the highest priority
    task, run it for up to `quantum` time units, and INSERT it back if it still
    has work left. Returns the list of (start, end, task_name) slices and
    the finish time of each task.
    """
    pending = sorted(tasks, key=lambda t: t.arrival)
    heap = MaxHeap()
    time = 0
    i = 0
    timeline = []
    finish = {}

    while i < len(pending) or not heap.is_empty():
        while i < len(pending) and pending[i].arrival <= time:
            heap.insert(pending[i])
            if verbose:
                print(f"t={time:>2}  INSERT   {pending[i].name:<8} "
                      f"prio={pending[i].priority}")
            i += 1

        if heap.is_empty():            # CPU idle until next arrival
            time = pending[i].arrival
            continue

        task = heap.extract_max()
        run = min(quantum, task.remaining)
        timeline.append((time, time + run, task.name))
        if verbose:
            print(f"t={time:>2}  RUN      {task.name:<8} for {run} "
                  f"(remaining {task.remaining - run})")
        time += run
        task.remaining -= run

        # tasks that arrived while we were running go in before the re-insert
        while i < len(pending) and pending[i].arrival <= time:
            heap.insert(pending[i])
            if verbose:
                print(f"t={time:>2}  INSERT   {pending[i].name:<8} "
                      f"prio={pending[i].priority}")
            i += 1

        if task.remaining > 0:
            heap.insert(task)
        else:
            finish[task.name] = time
            if verbose:
                print(f"t={time:>2}  DONE     {task.name}")

    return timeline, finish


def demo():
    tasks = [
        Task("backup", priority=1, burst=4, arrival=0),
        Task("editor", priority=5, burst=3, arrival=0),
        Task("browser", priority=3, burst=5, arrival=1),
        Task("antivirus", priority=2, burst=2, arrival=2),
        Task("kernel", priority=9, burst=2, arrival=3),
    ]
    print("=== Heap demo: INSERT then EXTRACT-MAX ===")
    h = MaxHeap()
    for t in tasks:
        h.insert(t)
        print(f"insert {t.name:<9} heap array: {h.snapshot()}")
    print("extract order:", end=" ")
    while not h.is_empty():
        print(h.extract_max().name, end=" ")
    print("\n")

    print("=== Scheduler simulation (quantum = 2) ===")
    # fresh task objects, since remaining time was untouched above
    timeline, finish = simulate(tasks, quantum=2)
    print("\nTimeline:", " | ".join(f"{s}-{e}:{n}" for s, e, n in timeline))
    print("Finish times:", finish)


if __name__ == "__main__":
    demo()
