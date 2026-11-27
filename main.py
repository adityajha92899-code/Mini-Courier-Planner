"""Mini-Courier Planner - integrated demo.

Usage:
    python main.py                       # small dataset (easy to trace by hand)
    python main.py --dataset medium
    python main.py --dataset large --capacity 1500
    python main.py --benchmark           # Phase 4: runtime tests + charts
"""
import argparse
import os

from algorithms import dijkstra, get_path
from modules.benchmark import run_benchmark, save_csv, save_charts
from modules.data_loader import load_parcels, load_graph
from modules.planner import plan_trip
from modules.report import Logger
from modules.visualize import plot_route

ROOT = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(ROOT, "results")


def short(seq, limit=20):
    """Readable text for a long list (keeps console and saved trace tidy)."""
    seq = list(seq)
    if len(seq) <= limit:
        return " -> ".join(map(str, seq))
    return " -> ".join(map(str, seq[:limit])) + f" -> ... ({len(seq) - limit} more)"


def show_parcels(log, parcels, limit=10):
    log(f"  {'ID':<7}{'Weight':>7}{'Priority':>9}{'Deadline':>9}{'Dest':>6}")
    for p in parcels[:limit]:
        log(f"  {p['id']:<7}{p['weight']:>7}{p['priority']:>9}{p['deadline']:>9}{p['destination']:>6}")
    if len(parcels) > limit:
        log(f"  ... ({len(parcels) - limit} more)")


def show_dp_table(log, parcels, dp, capacity):
    log("  DP table  (rows = parcels considered, columns = capacity 0.." + str(capacity) + ")")
    log("  " + " " * 8 + "".join(f"{w:>4}" for w in range(capacity + 1)))
    for i, row in enumerate(dp):
        label = "none" if i == 0 else parcels[i - 1]["id"]
        log(f"  {label:<8}" + "".join(f"{x:>4}" for x in row))


def run_demo(dataset, capacity):
    log = Logger()
    parcels = load_parcels(dataset)
    graph, coords, depot = load_graph(dataset)
    if capacity is None:
        capacity = sum(p["weight"] for p in parcels) // 3

    log("=" * 64)
    log(f" MINI-COURIER PLANNER   dataset = {dataset}")
    log("=" * 64)
    log(f"Parcels: {len(parcels)} | Graph nodes: {len(graph)} (depot = node {depot}) | "
        f"Vehicle capacity: {capacity} kg")

    result = plan_trip(parcels, graph, depot, capacity)

    log("\n--- STEP 1: Parcels BEFORE sorting (input order) ---")
    show_parcels(log, parcels)
    log("\n--- STEP 2: Parcels AFTER Merge Sort (earliest deadline, then highest priority) ---")
    show_parcels(log, result["sorted_parcels"])

    log("\n--- STEP 3: Box filling with 0/1 Knapsack (Dynamic Programming) ---")
    if len(parcels) <= 12 and capacity <= 45:
        show_dp_table(log, result["sorted_parcels"], result["dp"], capacity)
    log(f"  Best total priority value : {result['best_value']}")
    log(f"  Total weight loaded       : {sum(p['weight'] for p in result['selected'])} / {capacity} kg")
    log(f"  Parcels selected ({len(result['selected'])}):")
    show_parcels(log, result["selected"], limit=15)
    left = [p["id"] for p in result["sorted_parcels"] if p not in result["selected"]]
    log(f"  Left for a later trip     : {len(left)} parcels" + (f" -> {', '.join(left)}" if len(left) <= 10 else ""))

    log("\n--- STEP 4: Shortest paths from the depot (Dijkstra) ---")
    dist_d, parent_d = dijkstra(graph, depot)
    for stop in result["stops"][:10]:
        path = get_path(parent_d, depot, stop)
        log(f"  depot -> {stop:<4} distance {dist_d[stop]:>4}   path: {' -> '.join(map(str, path))}")
    if len(result["stops"]) > 10:
        log(f"  ... ({len(result['stops']) - 10} more stops)")

    log("\n--- STEP 5: Delivery route (Nearest-Neighbour TSP) ---")
    log(f"  Stops to visit : {len(result['stops'])} -> {short(result['stops'], 25).replace(' -> ', ', ')}")
    log(f"  Route sequence : {short(result['route'])}")
    log(f"  Total route length : {result['route_length']}")
    log(f"  Road nodes driven  : {len(result['full_path'])}")

    log("\n--- STEP 6: Runtime of each step in this run ---")
    for name, secs in result["timings"].items():
        log(f"  {name:<24}{secs * 1000:>10.4f} ms")

    img = os.path.join(RESULTS, f"route_{dataset}.png")
    plot_route(coords, graph, result, depot, img, f"Delivery route - {dataset} dataset "
               f"(length {result['route_length']})")
    log(f"\nRoute map saved to results/route_{dataset}.png")
    trace = os.path.join(RESULTS, f"output_{dataset}.txt")
    log.save(trace)
    return log, trace


def run_benchmark_mode():
    log = Logger()
    log.log("Running benchmark (this can take ~30 seconds for the largest size)...")
    rows = run_benchmark(log=log.log)
    csv_path = save_csv(rows)
    c1, c2 = save_charts(rows)
    log.log(f"\nSaved: {os.path.relpath(csv_path, ROOT)}, {os.path.relpath(c1, ROOT)}, "
            f"{os.path.relpath(c2, ROOT)}")
    log.save(os.path.join(RESULTS, "benchmark_output.txt"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Mini-Courier Planner")
    ap.add_argument("--dataset", default="small",
                    help="name of a dataset in data/ (needs parcels_<name>.json and graph_<name>.json)")
    ap.add_argument("--capacity", type=int, default=None, help="vehicle capacity in kg")
    ap.add_argument("--benchmark", action="store_true", help="run Phase 4 runtime tests")
    args = ap.parse_args()
    if args.benchmark:
        run_benchmark_mode()
    else:
        needed = [os.path.join(ROOT, "data", f"{k}_{args.dataset}.json") for k in ("parcels", "graph")]
        missing = [os.path.basename(f) for f in needed if not os.path.exists(f)]
        if missing:
            raise SystemExit(f"Dataset '{args.dataset}' not found. Missing in data/: {', '.join(missing)}")
        run_demo(args.dataset, args.capacity)
