# Sorting Benchmark Lab

CS314 – Divide and Conquer mini project (Beginner).

Compares **insertion sort**, **merge sort**, **quick sort** and Python's built-in **`sorted()`**
on three kinds of input (**sorted**, **reversed**, **random**) for n = 10³, 10⁴, 10⁵.

## Run

```bash
pip install -r requirements.txt
python sorting_benchmark.py          # full run (~20 seconds)
python sorting_benchmark.py --quick  # tiny run for testing
```

Outputs:
- `results.csv` – best / mean time for every (input, n, algorithm)
- `benchmark.png` – log-log plot, one panel per input type

## Implementation notes

- Timing: `time.perf_counter()`, best of several repeats (3 for n ≤ 10⁴, fewer for 10⁵).
- Every result is checked against `sorted()` to make sure the algorithms are correct.
- Quick sort uses a random pivot and 3-way partitioning, so sorted/reversed input
  and duplicates don't cause O(n²) behaviour.
- Insertion sort is O(n²), so it is **skipped for n = 10⁵** (it would take minutes).

## Results (summary)

| Input    | Observation |
|----------|-------------|
| sorted   | Insertion sort is O(n) here (no shifts) and beats merge/quick for n ≤ 10⁴. `sorted()` (Timsort) detects the existing run and is fastest by far. |
| reversed | Insertion sort is the worst case O(n²): ~3 s at n = 10⁴ vs ~0.01 s for merge/quick. |
| random   | Insertion ~1.5 s at n = 10⁴ (average O(n²)). Merge and quick are both O(n log n) and very close to each other. |

Overall: `sorted()` is 10–100× faster than the pure-Python divide-and-conquer
implementations, because it is written in C. Among our own implementations,
merge sort and quick sort scale as O(n log n), while insertion sort scales as O(n²)
except on already-sorted data.

![benchmark](benchmark.png)

## Files

- `sorting_benchmark.py` – algorithms, benchmark and plotting
- `requirements.txt` – dependencies
- `results.csv`, `benchmark.png` – generated output
