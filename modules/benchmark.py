"""Phase 4 - performance testing.

Times every major step on datasets of growing size, checks correctness,
saves a CSV and two charts into results/.
"""
import csv
import os
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from algorithms import (merge_sort, knapsack_01, knapsack_01_space_optimized,
                        dijkstra, nearest_neighbor_tsp)
from modules.data_loader import build_adjacency
from modules.generator import generate_parcels, generate_graph, nodes_for
from modules.graph_utils import shortest_path_matrix
from modules.planner import priority_key

RESULTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")
DEFAULT_SIZES = [10, 50, 100, 250, 500, 1000]


def time_it(fn, repeats=3):
    """Best-of-N wall-clock time in seconds (reduces noise from other processes)."""
    best = float("inf")
    for _ in range(repeats):
        t = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - t)
    return best


def run_benchmark(sizes=DEFAULT_SIZES, repeats=3, seed=42, log=print):
    rows = []
    for n in sizes:
        num_nodes = nodes_for(n)
        parcels = generate_parcels(n, num_nodes, seed)
        coords, edges = generate_graph(num_nodes, seed)
        graph = build_adjacency(num_nodes, edges)
        weights_all = [p["weight"] for p in parcels]
        capacity = sum(weights_all) // 3

        # --- timings of the major steps -------------------------------------
        t_merge = time_it(lambda: merge_sort(parcels, key=priority_key), repeats)
        t_builtin = time_it(lambda: sorted(parcels, key=priority_key), repeats)

        sorted_p = merge_sort(parcels, key=priority_key)
        w = [p["weight"] for p in sorted_p]
        v = [p["priority"] for p in sorted_p]
        t_knap = time_it(lambda: knapsack_01(w, v, capacity), repeats)
        t_knap1d = time_it(lambda: knapsack_01_space_optimized(w, v, capacity), repeats)
        best, chosen, _ = knapsack_01(w, v, capacity)

        stops = sorted({sorted_p[i]["destination"] for i in chosen})
        t_dij_one = time_it(lambda: dijkstra(graph, 0), repeats)
        t_dij_all = time_it(lambda: shortest_path_matrix(graph, [0] + stops), repeats)
        dist, _ = shortest_path_matrix(graph, [0] + stops)
        t_tsp = time_it(lambda: nearest_neighbor_tsp(dist, 0, stops), repeats)
        route, length = nearest_neighbor_tsp(dist, 0, stops)

        # --- correctness checks ---------------------------------------------
        ok = (
            merge_sort(parcels, key=priority_key) == sorted(parcels, key=priority_key)
            and sum(w[i] for i in chosen) <= capacity
            and sum(v[i] for i in chosen) == best
            and knapsack_01_space_optimized(w, v, capacity) == best
            and route[0] == route[-1] == 0
            and sorted(route[1:-1]) == stops
        )

        row = {
            "parcels": n, "nodes": num_nodes, "capacity": capacity,
            "selected_parcels": len(chosen), "stops": len(stops),
            "merge_sort_s": t_merge, "python_sorted_s": t_builtin,
            "knapsack_2d_s": t_knap, "knapsack_1d_s": t_knap1d,
            "dijkstra_single_s": t_dij_one, "dijkstra_all_stops_s": t_dij_all,
            "nn_tsp_s": t_tsp, "route_length": length, "all_checks_passed": ok,
        }
        rows.append(row)
        log(f"n={n:5d} | merge={t_merge:.5f}s knap={t_knap:.5f}s "
            f"dijkstra(all)={t_dij_all:.5f}s tsp={t_tsp:.5f}s | checks={'PASS' if ok else 'FAIL'}")
    return rows


def save_csv(rows, filename="runtime_results.csv"):
    os.makedirs(RESULTS_DIR, exist_ok=True)
    path = os.path.join(RESULTS_DIR, filename)
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        for r in rows:
            writer.writerow({k: (f"{v:.6f}" if isinstance(v, float) else v) for k, v in r.items()})
    return path


def save_charts(rows):
    os.makedirs(RESULTS_DIR, exist_ok=True)
    n = [r["parcels"] for r in rows]

    # Chart 1: comparison of the four major steps
    fig, ax = plt.subplots(figsize=(8, 5.5))
    for key, label, marker in [("merge_sort_s", "Merge Sort", "o"),
                               ("knapsack_2d_s", "Knapsack DP", "s"),
                               ("dijkstra_all_stops_s", "Dijkstra (depot + all stops)", "^"),
                               ("nn_tsp_s", "Nearest-Neighbour TSP", "d")]:
        ax.plot(n, [r[key] for r in rows], marker=marker, label=label)
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("Number of parcels (log scale)")
    ax.set_ylabel("Runtime in seconds (log scale)")
    ax.set_title("Runtime of major steps vs input size")
    ax.grid(True, which="both", alpha=0.3); ax.legend()
    p1 = os.path.join(RESULTS_DIR, "runtime_chart.png")
    fig.savefig(p1, dpi=130, bbox_inches="tight"); plt.close(fig)

    # Chart 2: optimisation comparisons
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 5))
    a1.plot(n, [r["knapsack_2d_s"] for r in rows], "s-", label="2D table (O(nW) space)")
    a1.plot(n, [r["knapsack_1d_s"] for r in rows], "o-", label="1D array (O(W) space)")
    a1.set_title("Knapsack: 2D table vs 1D optimisation")
    a2.plot(n, [r["merge_sort_s"] for r in rows], "o-", label="Own Merge Sort")
    a2.plot(n, [r["python_sorted_s"] for r in rows], "s-", label="Python sorted() (Timsort)")
    a2.set_title("Sorting: Merge Sort vs built-in")
    for a in (a1, a2):
        a.set_xscale("log"); a.set_yscale("log")
        a.set_xlabel("Number of parcels"); a.set_ylabel("Runtime in seconds")
        a.grid(True, which="both", alpha=0.3); a.legend()
    p2 = os.path.join(RESULTS_DIR, "optimization_comparison.png")
    fig.savefig(p2, dpi=130, bbox_inches="tight"); plt.close(fig)
    return p1, p2
