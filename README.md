# TSP: Optimality and Time Complexity

Design & Analysis of Algorithms assignment.
**Group:** Asylbek Zhunusov, Aidar Nasirov, Emir Sakiev

We solve the Travelling Salesman Problem with four algorithms and compare
how good their tours are and how long they take:

| Algorithm | Idea | Time | Optimal? |
|---|---|---|---|
| Nearest Neighbour | always go to the closest unvisited city | O(n²) | no |
| Genetic Algorithm | evolve a population of tours (crossover + mutation) | O(generations · population · n) | no |
| Brute Force | try every possible tour | O(n!) | yes |
| Branch and Bound | search all tours, but skip branches that cannot win | exponential (worst case) | yes |

## Results

Tour lengths from one run each (Intel Core i5-1235U, Python 3.14).

- **Nearest Neighbour:** under 1 ms per instance, but tours are on average **15.0%**
  longer than optimal (on the 10 proven instances).
- **Genetic Algorithm:** about 13 s per instance, tours on average **2.8%** longer than optimal.
- **Brute Force:** not run. 100 cities would take about **10¹⁴³ years**.
- **Branch and Bound:** proved the optimum for **10 of 17** instances (0.5–43 s).
  The other 7 hit the 300 s limit. For those we show the best tour found and the gap
  to the proven lower bound.

| Instance | n | Nearest Neighbour | GA | Branch and Bound | B&B time | B&B result |
|---|---:|---:|---:|---:|---:|---|
| ali535 | 100 | 1302.76 | 1115.79 | 1076.44 | 300.0 s | not proven, gap 1.92% |
| att48 | 48 | 40526.40 | 34301.19 | 33523.67 | 0.8 s | optimal |
| att532 | 100 | 18681.78 | 16036.70 | 15356.44 | 43.4 s | optimal |
| d198 | 100 | 22.22 | 22.22 | 22.22 | 300.0 s | not proven, gap 3.60% |
| d493 | 100 | 9.88 | 9.77 | 9.42 | 0.5 s | optimal |
| d657 | 100 | 21.95 | 21.77 | 21.77 | 1.0 s | optimal |
| d1291 | 100 | 22.21 | 22.22 | 22.21 | 300.0 s | not proven, gap 26.47% |
| d1655 | 100 | 6.76 | 6.76 | 6.76 | 300.0 s | not proven, gap 1.33% |
| fl1400 | 100 | 18.31 | 18.27 | 18.19 | 300.0 s | not proven, gap 0.27% |
| fl3795 | 100 | 15.21 | 15.16 | 15.15 | 29.8 s | optimal |
| fnl4461 | 100 | 5063.57 | 4252.07 | 3950.06 | 22.2 s | optimal |
| gr431 | 100 | 368.90 | 348.77 | 331.33 | 19.0 s | optimal |
| pa561 | 100 | 221.59 | 160.43 | 158.74 | 0.6 s | optimal |
| pcb3038 | 100 | 0.26 | 0.25 | 0.25 | 300.1 s | not proven, gap 36.00% |
| pla7397 | 100 | 1734510.55 | 1495004.79 | 1459054.25 | 3.2 s | optimal |
| rat575 | 100 | 1492.21 | 1307.65 | 1214.81 | 300.0 s | not proven, gap 1.53% |
| rl11849 | 100 | 19.04 | 18.66 | 18.44 | 4.2 s | optimal |

Full table, charts and screenshots: [report/report.pdf](report/report.pdf).
The filled Excel sheet: [results/TSP_results.xlsx](results/TSP_results.xlsx).

## How to run

```bash
pip install -r requirements.txt   # numpy, openpyxl
python3 benchmark.py              # all algorithms on all instances (~45 min)
python3 benchmark.py att48 d493   # only some instances (printed, not saved)
python3 verify.py                 # correctness checks
python3 brute_force.py            # shows how fast brute force blows up
```

`benchmark.py` writes `results/results.json`, `results/results.csv` and the
filled Excel sheet `results/TSP_results.xlsx`.

To rebuild the report: `python3 report/make_tables.py`, then run
`pdflatex report.tex` inside `report/`.

## Files

| File | What it does |
|---|---|
| `nearest_neighbor.py` | Nearest Neighbour |
| `genetic_algorithm.py` | Genetic Algorithm |
| `brute_force.py` | Brute Force + run-time estimate |
| `branch_and_bound.py` | Branch and Bound |
| `tsp_common.py` | reads an instance, measures a tour |
| `benchmark.py` | runs everything, saves results |
| `verify.py` | checks that the results are correct |
| `instances/` | the 17 instances (from `Small Benchmark Instances.zip`) |
| `results/` | benchmark output and the filled Excel sheet |
| `report/` | LaTeX report and terminal screenshots |

## Good to know

- **The instances are small versions.** Each file has 100 cities (att48 has 48),
  not the size in its name. The "Optimal Distance" column in the Excel sheet is for
  the *full* TSPLIB instances, so it does not apply here. We use Branch and Bound
  to find the real optimum of each file instead.
- **Brute Force was not run on the instances.** 100 cities means 99!/2 ≈ 4.7·10¹⁵⁵
  tours. We measure it on small sizes and estimate the time instead.
- **Branch and Bound has a 300 s limit per instance.** If it finishes, the tour is
  proven optimal. If not, we report the best tour and a proven lower bound.
- Times are from one run on an Intel Core i5-1235U with Python 3.14.
