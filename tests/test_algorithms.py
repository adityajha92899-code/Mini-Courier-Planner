"""Unit tests - run from the project root with:
    python -m unittest discover -s tests -t . -v
"""
import itertools
import random
import unittest

from algorithms import (merge_sort, knapsack_01, knapsack_01_space_optimized,
                        dijkstra, get_path, nearest_neighbor_tsp)
from modules.data_loader import build_adjacency, load_parcels, load_graph
from modules.generator import generate_graph
from modules.graph_utils import shortest_path_matrix, expand_route
from modules.planner import plan_trip


class TestMergeSort(unittest.TestCase):
    def test_matches_python_sorted_on_random_lists(self):
        rng = random.Random(1)
        for _ in range(50):
            data = [rng.randint(-100, 100) for _ in range(rng.randint(0, 60))]
            self.assertEqual(merge_sort(data), sorted(data))

    def test_empty_and_single(self):
        self.assertEqual(merge_sort([]), [])
        self.assertEqual(merge_sort([5]), [5])

    def test_is_stable(self):
        data = [("a", 1), ("b", 1), ("c", 0), ("d", 1)]
        self.assertEqual(merge_sort(data, key=lambda x: x[1]),
                         [("c", 0), ("a", 1), ("b", 1), ("d", 1)])

    def test_does_not_modify_input(self):
        data = [3, 1, 2]
        merge_sort(data)
        self.assertEqual(data, [3, 1, 2])


class TestKnapsack(unittest.TestCase):
    @staticmethod
    def brute_force(weights, values, cap):
        best = 0
        for r in range(len(weights) + 1):
            for combo in itertools.combinations(range(len(weights)), r):
                if sum(weights[i] for i in combo) <= cap:
                    best = max(best, sum(values[i] for i in combo))
        return best

    def test_known_example(self):
        value, chosen, _ = knapsack_01([1, 3, 4, 5], [1, 4, 5, 7], 7)
        self.assertEqual(value, 9)
        self.assertEqual(sum([1, 3, 4, 5][i] for i in chosen), 7)

    def test_matches_brute_force(self):
        rng = random.Random(2)
        for _ in range(40):
            n = rng.randint(1, 10)
            w = [rng.randint(1, 10) for _ in range(n)]
            v = [rng.randint(1, 10) for _ in range(n)]
            cap = rng.randint(0, 30)
            value, chosen, _ = knapsack_01(w, v, cap)
            self.assertEqual(value, self.brute_force(w, v, cap))
            self.assertLessEqual(sum(w[i] for i in chosen), cap)
            self.assertEqual(sum(v[i] for i in chosen), value)
            self.assertEqual(knapsack_01_space_optimized(w, v, cap), value)

    def test_zero_capacity(self):
        value, chosen, _ = knapsack_01([2, 3], [5, 6], 0)
        self.assertEqual((value, chosen), (0, []))


def floyd_warshall(num_nodes, edges):
    INF = float("inf")
    d = [[0 if i == j else INF for j in range(num_nodes)] for i in range(num_nodes)]
    for u, v, w in edges:
        d[u][v] = min(d[u][v], w)
        d[v][u] = min(d[v][u], w)
    for k in range(num_nodes):
        for i in range(num_nodes):
            for j in range(num_nodes):
                d[i][j] = min(d[i][j], d[i][k] + d[k][j])
    return d


class TestDijkstra(unittest.TestCase):
    def test_small_known_graph(self):
        g = build_adjacency(5, [[0, 1, 4], [0, 2, 1], [2, 1, 2], [1, 3, 1], [2, 3, 5]])
        dist, parent = dijkstra(g, 0)
        self.assertEqual([dist[i] for i in range(4)], [0, 3, 1, 4])
        self.assertEqual(get_path(parent, 0, 3), [0, 2, 1, 3])

    def test_unreachable_node(self):
        g = build_adjacency(5, [[0, 1, 4], [0, 2, 1], [2, 1, 2], [1, 3, 1], [2, 3, 5]])
        dist, parent = dijkstra(g, 0)
        self.assertEqual(dist[4], float("inf"))
        self.assertEqual(get_path(parent, 0, 4), [])

    def test_matches_floyd_warshall(self):
        _, edges = generate_graph(30, seed=5)
        g = build_adjacency(30, edges)
        fw = floyd_warshall(30, edges)
        for src in (0, 7, 29):
            dist, _ = dijkstra(g, src)
            for t in range(30):
                self.assertEqual(dist[t], fw[src][t])

    def test_negative_weight_rejected(self):
        g = {0: [(1, -1)], 1: [(0, -1)]}
        with self.assertRaises(ValueError):
            dijkstra(g, 0)


class TestTSP(unittest.TestCase):
    def test_route_valid_and_length_consistent(self):
        coords, edges = generate_graph(25, seed=3)
        g = build_adjacency(25, edges)
        stops = [3, 8, 12, 17, 21]
        dist, parents = shortest_path_matrix(g, [0] + stops)
        route, length = nearest_neighbor_tsp(dist, 0, stops)
        self.assertEqual(route[0], 0)
        self.assertEqual(route[-1], 0)
        self.assertEqual(sorted(route[1:-1]), stops)         # every stop exactly once
        self.assertEqual(length, sum(dist[a][b] for a, b in zip(route, route[1:])))
        full = expand_route(route, parents)
        self.assertEqual((full[0], full[-1]), (0, 0))

    def test_points_on_a_line(self):
        dist = {a: {b: abs(a - b) for b in range(4)} for a in range(4)}
        route, length = nearest_neighbor_tsp(dist, 0, [1, 2, 3])
        self.assertEqual(route, [0, 1, 2, 3, 0])
        self.assertEqual(length, 6)


class TestFullPipeline(unittest.TestCase):
    def test_small_dataset_end_to_end(self):
        parcels = load_parcels("small")
        graph, _, depot = load_graph("small")
        capacity = 15
        res = plan_trip(parcels, graph, depot, capacity)
        self.assertLessEqual(sum(p["weight"] for p in res["selected"]), capacity)
        self.assertEqual(res["best_value"], sum(p["priority"] for p in res["selected"]))
        self.assertEqual(res["route"][0], depot)
        self.assertEqual(res["route"][-1], depot)
        self.assertEqual(sorted(res["route"][1:-1]), res["stops"])
        deadlines = [p["deadline"] for p in res["sorted_parcels"]]
        self.assertEqual(deadlines, sorted(deadlines))


if __name__ == "__main__":
    unittest.main()
