"""Dijkstra's shortest path with a min-heap (Phase 3).

Graph format: adjacency list  {node: [(neighbour, weight), ...]}
Time: O((V + E) log V)     Space: O(V)
Works only for NON-NEGATIVE edge weights.
"""
import heapq


def dijkstra(graph, source):
    """Return (dist, parent) dictionaries for shortest paths from `source`."""
    dist = {node: float("inf") for node in graph}
    parent = {node: None for node in graph}
    dist[source] = 0
    heap = [(0, source)]                     # (distance so far, node)

    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:                      # stale entry - a better one was already processed
            continue
        for v, w in graph[u]:
            if w < 0:
                raise ValueError("Dijkstra does not support negative edge weights")
            new_d = d + w
            if new_d < dist[v]:              # relax the edge
                dist[v] = new_d
                parent[v] = u
                heapq.heappush(heap, (new_d, v))
    return dist, parent


def get_path(parent, source, target):
    """Rebuild the node sequence source -> target from the parent map.
    Returns [] if the target is unreachable."""
    path = []
    node = target
    while node is not None:
        path.append(node)
        node = parent[node]
    path.reverse()
    return path if path and path[0] == source else []
