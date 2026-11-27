# Mini-Courier Planner

**Course:** Design & Analysis of Algorithms (ETCCDA302) – Capstone Assignment
**Language:** Python 3.10+

A prototype courier-planning system. Given a list of parcels and a road network it
**sorts** parcels by urgency, **picks the best parcels** for one trip (dynamic programming),
finds **shortest roads** (Dijkstra) and builds an **ordered delivery route** (nearest-neighbour
TSP approximation). It also benchmarks every step on growing input sizes.

## Project structure
```
.
├── algorithms/          # the four core algorithms (written from scratch)
│   ├── merge_sort.py
│   ├── knapsack.py              # 2D DP + 1D space-optimised version
│   ├── dijkstra.py
│   └── tsp_nearest_neighbor.py
├── modules/             # glue code
│   ├── data_loader.py   # read JSON datasets
│   ├── generator.py     # seeded random dataset generator
│   ├── graph_utils.py   # distance matrix + route expansion
│   ├── planner.py       # full pipeline with per-step timing
│   ├── benchmark.py     # Phase 4 runtime tests + charts
│   ├── visualize.py     # route map image
│   └── report.py        # console logger / output trace
├── data/                # small / medium / large parcel + graph datasets
├── results/             # output traces, route maps, runtime CSV + charts, test log
├── screenshots/         # terminal / chart screenshots
├── tests/               # unit tests
├── DESIGN.md            # Phase 1 – problem design and algorithm choices
├── main.py              # entry point
└── requirements.txt
```

## How to run
```bash
pip install -r requirements.txt            # only matplotlib is needed

python -m modules.generator                # (optional) regenerate datasets
python main.py                             # small dataset - full trace with DP table
python main.py --dataset medium
python main.py --dataset large --capacity 1500
python main.py --benchmark                 # Phase 4: runtimes + charts (~30 s)
python -m unittest discover -s tests -t . -v   # run all tests
```
Any dataset works: put `parcels_<name>.json` and `graph_<name>.json` in `data/` and run `python main.py --dataset <name>` (format: see `DESIGN.md`).
`--capacity` is the vehicle limit in kg (default = one third of the total parcel weight).

## Pipeline
1. **Merge Sort** – earliest deadline first, ties → higher priority first.
2. **0/1 Knapsack DP** – weight = parcel kg, value = priority; backtracking gives the chosen parcels.
3. **Dijkstra** – shortest road distance from the depot and from every stop.
4. **Nearest-Neighbour TSP** – visiting order using those distances, returning to the depot.

## Sample output (`python main.py`, small dataset)
```
Parcels: 8 | Graph nodes: 7 (depot = node 0) | Vehicle capacity: 15 kg
...
  Best total priority value : 19
  Total weight loaded       : 15 / 15 kg
  Parcels selected (4): P0003, P0001, P0002, P0007
...
  Route sequence : 0 -> 6 -> 1 -> 5 -> 0
  Total route length : 266
```
Full traces: `results/output_small.txt`, `output_medium.txt`, `output_large.txt`.
Route maps: `results/route_small.png`, `route_medium.png`, `route_large.png`.

## Performance results (Phase 4)
Measured on my own laptop with `python main.py --benchmark` (best of 3 runs, seconds) – see
`screenshots/07_benchmark_run.png`, `results/runtime_results.csv` and `results/runtime_chart.png`.

| Parcels | Merge Sort | Knapsack DP | Dijkstra (all stops) | NN-TSP | Checks |
|---:|---:|---:|---:|---:|:---:|
| 10 | 0.00001 | 0.00004 | 0.00003 | 0.00000 | PASS |
| 50 | 0.00012 | 0.00099 | 0.00052 | 0.00003 | PASS |
| 100 | 0.00035 | 0.00348 | 0.00131 | 0.00010 | PASS |
| 250 | 0.00104 | 0.04143 | 0.00744 | 0.00082 | PASS |
| 500 | 0.00187 | 0.15321 | 0.03910 | 0.00147 | PASS |
| 1000 | 0.00355 | 0.60439 | 0.19366 | 0.00659 | PASS |

The CSV also holds the 1D-knapsack and Python `sorted()` timings used in
`results/optimization_comparison.png`.

**Observations**
* **Knapsack is the slowest step** – it grows with n × W, and W itself grows with n here, so runtime rises roughly quadratically (n 500 → 1000 ≈ 4×).
* **Dijkstra (all stops)** is next – one Dijkstra run per stop, so cost grows with the number of stops × graph size.
* **Merge Sort** scales almost linearly (n log n) and stays in the low milliseconds.
* **Nearest-Neighbour TSP** is cheap because the heavy lifting (distances) was already done by Dijkstra.
* Correctness checks (sorted order, weight ≤ capacity, route visits every stop once) passed at every size.

## Optimisation ideas
* **Knapsack:** the 1D array version needs O(W) memory instead of O(n·W) and ran ~2× faster here; keep the 2D table only when the chosen parcels must be recovered, or store a bit-table for backtracking.
* **Dijkstra:** stop the search early once all required stops are settled; or run one Dijkstra per stop only for the selected stops (already done) and cache distances between trips.
* **TSP:** improve the nearest-neighbour route with a **2-opt** pass, or compare against Christofides / brute force on small inputs.
* **Pre-sort:** skip re-sorting when parcels arrive already ordered; use Python's built-in `sorted()` (Timsort, C-speed) in production – see the right-hand chart.
* **Scaling:** multiple vehicles → repeat knapsack on the leftover parcels (a simple vehicle-routing extension).

## Complexity summary
| Step | Time | Space |
|---|---|---|
| Merge Sort | O(n log n) | O(n) |
| 0/1 Knapsack DP | O(n·W) | O(n·W) / O(W) optimised |
| Dijkstra (heap) | O((V+E) log V) per source | O(V) |
| Nearest-Neighbour TSP | O(k²) for k stops | O(k) |

## Tests
14 unit tests (`results/test_output.txt`) compare each algorithm with a trusted reference:
Python `sorted()`, brute-force knapsack, Floyd–Warshall (for Dijkstra), and validity checks for
the TSP route and for the whole pipeline.

## Screenshots (evidence)
| File | What it shows |
|---|---|
| `00_flowchart.png` | Pipeline flowchart (Phase 1) |
| `01_small_run_sorting.png` | Small dataset: parcels before and after Merge Sort |
| `02_small_run_knapsack_dp_route.png` | DP table, selected parcels, Dijkstra paths, TSP route and length |
| `03_small_run_runtimes.png` | Runtime of each step for the small run |
| `04_medium_run_sorting.png` | Medium dataset (100 parcels): sorting |
| `05_medium_run_knapsack_dijkstra.png` | Medium: knapsack result and Dijkstra paths |
| `06_medium_run_route_runtimes.png` | Medium: final route, length and runtimes |
| `07_benchmark_run.png` | Benchmark for 10 to 1000 parcels, all checks PASS |
| `08_runtime_chart.png` | Runtime chart of the major steps |
| `09_route_map_small.png` | Route map of the small dataset |
| `10_unit_tests_passing.png` | All 14 unit tests passing |

## Author
`<Aditya>` · `<2501010062>` · B.Tech CSE · K.R. Mangalam University
