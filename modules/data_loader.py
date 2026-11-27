"""Load parcel and graph datasets from the data/ folder."""
import json
import os

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")


def build_adjacency(num_nodes, edge_list):
    """Convert an undirected edge list [[u, v, w], ...] into an adjacency list."""
    graph = {i: [] for i in range(num_nodes)}
    for u, v, w in edge_list:
        graph[u].append((v, w))
        graph[v].append((u, w))
    return graph


def load_parcels(name):
    """Load data/parcels_<name>.json -> list of parcel dicts."""
    with open(os.path.join(DATA_DIR, f"parcels_{name}.json")) as f:
        return json.load(f)


def load_graph(name):
    """Load data/graph_<name>.json -> (adjacency_list, coords, depot)."""
    with open(os.path.join(DATA_DIR, f"graph_{name}.json")) as f:
        data = json.load(f)
    graph = build_adjacency(data["num_nodes"], data["edges"])
    coords = {int(k): tuple(v) for k, v in data["coords"].items()}
    return graph, coords, data["depot"]
