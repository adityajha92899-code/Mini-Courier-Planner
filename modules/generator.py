"""Random dataset generator (seeded, so results are reproducible).

Run  `python -m modules.generator`  to (re)create the files in data/.
"""
import json
import math
import os
import random

from modules.data_loader import DATA_DIR


def nodes_for(num_parcels):
    """Number of graph nodes (depot + customers) for a given parcel count."""
    return max(7, num_parcels // 2 + 1)


def generate_parcels(num_parcels, num_nodes, seed=42):
    rng = random.Random(seed)
    parcels = []
    for i in range(1, num_parcels + 1):
        parcels.append({
            "id": f"P{i:04d}",
            "weight": rng.randint(1, 15),            # kg
            "priority": rng.randint(1, 10),          # 10 = most important (knapsack value)
            "deadline": rng.randint(1, 48),          # hours from now
            "destination": rng.randint(1, num_nodes - 1),   # node 0 is the depot
        })
    return parcels


def generate_graph(num_nodes, seed=42, k_nearest=2):
    """Connected undirected road network on a 100x100 map.
    Edge weight = rounded Euclidean distance between the two points."""
    rng = random.Random(seed)
    coords = {i: (rng.randint(0, 100), rng.randint(0, 100)) for i in range(num_nodes)}

    edges = set()
    for i in range(1, num_nodes):                    # spanning tree -> guarantees connectivity
        nearest = min(range(i), key=lambda j: math.dist(coords[i], coords[j]))
        edges.add((nearest, i))
    for i in range(num_nodes):                       # extra roads to nearest neighbours
        others = sorted((j for j in range(num_nodes) if j != i),
                        key=lambda j: math.dist(coords[i], coords[j]))[:k_nearest]
        for j in others:
            edges.add((min(i, j), max(i, j)))

    edge_list = [[u, v, max(1, round(math.dist(coords[u], coords[v])))] for u, v in sorted(edges)]
    return coords, edge_list


def save_dataset(name, num_parcels, seed):
    num_nodes = nodes_for(num_parcels)
    parcels = generate_parcels(num_parcels, num_nodes, seed)
    coords, edges = generate_graph(num_nodes, seed)
    with open(os.path.join(DATA_DIR, f"parcels_{name}.json"), "w") as f:
        json.dump(parcels, f, indent=2)
    graph = {"depot": 0, "num_nodes": num_nodes,
             "coords": {str(k): list(v) for k, v in coords.items()}, "edges": edges}
    with open(os.path.join(DATA_DIR, f"graph_{name}.json"), "w") as f:
        json.dump(graph, f)
    print(f"saved '{name}': {num_parcels} parcels, {num_nodes} nodes, {len(edges)} roads")


if __name__ == "__main__":
    os.makedirs(DATA_DIR, exist_ok=True)
    save_dataset("small", 8, seed=7)
    save_dataset("medium", 100, seed=42)
    save_dataset("large", 500, seed=99)
