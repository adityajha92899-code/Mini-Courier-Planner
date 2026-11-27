"""The integrated pipeline:  Sort -> Knapsack -> Dijkstra -> Nearest-Neighbour TSP."""
import time

from algorithms import merge_sort, knapsack_01, nearest_neighbor_tsp
from modules.graph_utils import shortest_path_matrix, expand_route


def priority_key(parcel):
    """Earliest deadline first; if equal, higher priority first."""
    return (parcel["deadline"], -parcel["priority"])


def plan_trip(parcels, graph, depot, capacity):
    """Run the whole courier-planning pipeline and time each step."""
    timings = {}

    # Phase 2a - sort parcels
    t = time.perf_counter()
    sorted_parcels = merge_sort(parcels, key=priority_key)
    timings["Merge Sort"] = time.perf_counter() - t

    # Phase 2b - choose parcels for the trip (0/1 knapsack DP)
    weights = [p["weight"] for p in sorted_parcels]
    values = [p["priority"] for p in sorted_parcels]
    t = time.perf_counter()
    best_value, chosen_idx, dp = knapsack_01(weights, values, capacity)
    timings["Knapsack DP"] = time.perf_counter() - t
    selected = [sorted_parcels[i] for i in chosen_idx]

    # Phase 3a - shortest paths between depot and every destination (Dijkstra)
    stops = sorted({p["destination"] for p in selected})
    t = time.perf_counter()
    dist, parents = shortest_path_matrix(graph, [depot] + stops)
    timings["Dijkstra (all stops)"] = time.perf_counter() - t

    # Phase 3b - visiting order (Nearest-Neighbour TSP)
    t = time.perf_counter()
    route, route_length = nearest_neighbor_tsp(dist, depot, stops)
    timings["Nearest-Neighbour TSP"] = time.perf_counter() - t

    return {
        "sorted_parcels": sorted_parcels, "best_value": best_value,
        "chosen_idx": chosen_idx, "dp": dp, "selected": selected,
        "stops": stops, "dist": dist, "parents": parents,
        "route": route, "route_length": route_length,
        "full_path": expand_route(route, parents), "timings": timings,
    }
