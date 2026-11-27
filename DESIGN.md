# DESIGN – Mini-Courier Planner (Phase 1)

## 1. Problem definition
A courier starts at a **depot** with many parcels waiting. The vehicle can carry only a limited
weight, and each parcel has a different priority and deadline. The system must:

1. **Prioritise** the parcels (who is most urgent?),
2. **Choose** the best set of parcels for ONE trip without exceeding the vehicle capacity,
3. **Find shortest roads** between the depot and every delivery point, and
4. **Decide the visiting order** so the courier drives a short overall route and returns to the depot.

## 2. Data design

### Parcel (`data/parcels_<name>.json`)
| Field | Type | Meaning |
|---|---|---|
| `id` | string | Unique parcel ID, e.g. `P0003` |
| `weight` | int (kg) | Knapsack **weight** |
| `priority` | int 1–10 | Knapsack **value** (10 = most important) |
| `deadline` | int (hours) | Used for sorting (smaller = more urgent) |
| `destination` | int | Graph node where the parcel is delivered |

### Graph (`data/graph_<name>.json`)
* **Nodes** = depot (node `0`) + customer locations / junctions.
* **Edges** = two-way roads, weight = distance (positive integers).
* Stored as an edge list `[u, v, w]` plus `coords` (x, y) for drawing the map.
* In memory it is an **adjacency list**: `{node: [(neighbour, weight), ...]}`
  (chosen over an adjacency matrix because the road network is sparse: E ≈ 1.5·V).

### Datasets
| Name | Parcels | Graph nodes | Purpose |
|---|---:|---:|---|
| small | 8 | 7 | Hand-tracing, DP table evidence, viva |
| medium | 100 | 51 | Normal run |
| large | 500 | 251 | Stress / performance test |

Generated with a fixed random seed (`python -m modules.generator`) so results are reproducible.

## 3. Algorithm selection and justification
| Task | Algorithm | Why this one | Time | Space |
|---|---|---|---|---|
| Prioritise parcels | **Merge Sort** | Always O(n log n), stable (ties keep input order), easy to trace | O(n log n) | O(n) |
| Fill the vehicle | **0/1 Knapsack – Dynamic Programming** | Parcels cannot be split; greedy by priority is not always optimal, DP is | O(n·W) | O(n·W) (O(W) optimised) |
| Shortest road between points | **Dijkstra + min-heap** | All distances are positive; far faster than Bellman-Ford | O((V+E) log V) | O(V) |
| Visiting order | **Nearest-Neighbour TSP (approximation)** | Exact TSP is NP-hard (O(n!)); NN gives a good route in O(k²) | O(k²) | O(k) |

**Sorting key:** `(deadline ascending, priority descending)` – earliest deadline first; if deadlines tie, the more important parcel first.

## 4. How the algorithms work together
```mermaid
flowchart TD
    A[Load parcels + road graph] --> B[Merge Sort parcels<br/>deadline, then priority]
    B --> C[0/1 Knapsack DP<br/>weight = kg, value = priority]
    C --> D[Selected parcels for this trip]
    D --> E[Collect unique destination nodes = stops]
    E --> F[Dijkstra from depot and every stop<br/>-> shortest-distance matrix]
    F --> G[Nearest-Neighbour TSP<br/>uses the matrix]
    G --> H[Final route: depot -> stops -> depot<br/>+ total length + map]
    H --> I[Benchmark runtimes of each step]
```

![Pipeline flowchart](screenshots/00_flowchart.png)

**Route-planning logic**
1. Dijkstra is run from the depot and from every stop. This produces `dist[a][b]` – the real road distance between any two stops (a "complete graph" of shortest distances).
2. Nearest-Neighbour starts at the depot, repeatedly moves to the closest unvisited stop using `dist`, then returns to the depot.
3. The stop-to-stop route is expanded back into real road nodes with the Dijkstra parent maps (`expand_route`).

## 5. Assumptions and limitations
* One vehicle, one trip. Parcels not selected are left for a later trip.
* Knapsack maximises total **priority** under the weight limit; it does not force every urgent parcel into the van (a very heavy urgent parcel can be left behind). Deadline is used to order parcels before selection.
* Roads are two-way with positive distances; the graph is connected.
* Nearest-Neighbour is a heuristic – its route is usually 15–25 % longer than optimal, not guaranteed shortest.

## 6. Testing plan
* Unit tests compare each algorithm with a trusted reference: Python `sorted()`, brute-force knapsack, Floyd–Warshall for Dijkstra, route validity checks for TSP (`tests/`).
* Benchmark on 10 → 1000 parcels, runtime recorded per step (`results/`).
