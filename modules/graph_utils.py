"""Helpers that combine Dijkstra's output into what the TSP step needs."""
from algorithms.dijkstra import dijkstra, get_path


def shortest_path_matrix(graph, points):
    """Run Dijkstra from every point of interest (depot + stops).

    Returns:
        dist    - dist[a][b] = shortest road distance between points a and b
        parents - parents[a] = Dijkstra parent map from source a (for path rebuilding)
    """
    dist, parents = {}, {}
    for p in points:
        d, par = dijkstra(graph, p)
        dist[p] = {q: d[q] for q in points}
        parents[p] = par
    return dist, parents


def expand_route(route, parents):
    """Turn the stop-to-stop route into the full list of road nodes driven."""
    full = [route[0]]
    for a, b in zip(route, route[1:]):
        segment = get_path(parents[a], a, b)
        full.extend(segment[1:])
    return full
