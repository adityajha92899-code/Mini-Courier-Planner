"""Draw the road network and the final delivery route (saved as PNG)."""
import os
import matplotlib
matplotlib.use("Agg")                      # no GUI needed
import matplotlib.pyplot as plt


def plot_route(coords, graph, result, depot, filename, title):
    route, full_path, stops = result["route"], result["full_path"], result["stops"]
    fig, ax = plt.subplots(figsize=(8, 7))

    seen = set()
    for u in graph:                                         # all roads (light grey)
        for v, _ in graph[u]:
            if (v, u) in seen:
                continue
            seen.add((u, v))
            ax.plot([coords[u][0], coords[v][0]], [coords[u][1], coords[v][1]],
                    color="#d0d0d0", lw=0.8, zorder=1)

    for a, b in zip(full_path, full_path[1:]):              # driven route (blue)
        ax.plot([coords[a][0], coords[b][0]], [coords[a][1], coords[b][1]],
                color="tab:blue", lw=2.2, zorder=2)

    others = [n for n in graph if n not in stops and n != depot]
    ax.scatter([coords[n][0] for n in others], [coords[n][1] for n in others],
               s=12, color="#999999", zorder=3, label="Other junctions")
    ax.scatter([coords[n][0] for n in stops], [coords[n][1] for n in stops],
               s=45, color="tab:orange", zorder=4, label="Delivery stops")
    ax.scatter([coords[depot][0]], [coords[depot][1]], s=140, marker="*",
               color="tab:red", zorder=5, label="Depot")

    if len(stops) <= 20:                                    # number the visiting order
        for order, node in enumerate(route[1:-1], start=1):
            ax.annotate(str(order), coords[node], textcoords="offset points",
                        xytext=(5, 5), fontsize=9, weight="bold")

    ax.set_title(title)
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.legend(loc="upper right", fontsize=8)
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    fig.savefig(filename, dpi=130, bbox_inches="tight")
    plt.close(fig)
