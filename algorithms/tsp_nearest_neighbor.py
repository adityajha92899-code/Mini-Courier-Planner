"""Nearest-Neighbour TSP approximation - overall delivery route (Phase 3).

Exact TSP is NP-hard (O(n!)). Nearest Neighbour is a greedy heuristic:
from the current stop always drive to the closest unvisited stop, then
return to the depot. Time: O(k^2) for k stops. Not optimal, but fast.
"""


def nearest_neighbor_tsp(dist, depot, stops):
    """dist: dict-of-dicts of shortest distances between all relevant points.
    Returns (route, total_length) where route starts and ends at the depot."""
    unvisited = set(stops) - {depot}
    route = [depot]
    total = 0
    current = depot

    while unvisited:
        # nearest unvisited stop (ties broken by smaller node id -> deterministic)
        nxt = min(unvisited, key=lambda s: (dist[current][s], s))
        total += dist[current][nxt]
        route.append(nxt)
        unvisited.remove(nxt)
        current = nxt

    total += dist[current][depot]            # return to depot
    route.append(depot)
    return route, total
