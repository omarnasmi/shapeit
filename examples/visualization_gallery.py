"""Gallery of visualization examples.

Run from the repository root: python examples/visualization_gallery.py
Images are saved in examples/output/ (use --show to open windows).
"""

import sys
from pathlib import Path

import matplotlib

if "--show" not in sys.argv:
    matplotlib.use("Agg")

import matplotlib.pyplot as plt

from pdl_graph import Graph, draw_graph


def build_examples():
    undirected = Graph()
    for a, b in [("A", "B"), ("B", "C"), ("C", "A"), ("C", "D"), ("D", "E"), ("E", "F"), ("F", "D")]:
        undirected.add_edge(a, b)
    undirected.add_node("Isolated")

    directed = Graph(directed=True)
    for a, b in [("Paris", "Lyon"), ("Lyon", "Paris"), ("Lyon", "Nice"), ("Nice", "Marseille"), ("Marseille", "Paris"), ("Paris", "Paris")]:
        directed.add_edge(a, b)

    dense = Graph()
    for i in range(14):
        dense.add_edge(i, (i + 1) % 14)
        dense.add_edge(i, (i + 4) % 14)

    signed = Graph()
    signed.add_edge("Alice", "Bob", weight=3, sign="+")
    signed.add_edge("Alice", "Charlie", weight=5, sign="-")
    signed.add_edge("Bob", "Charlie", weight=2, sign="+")
    signed.add_node("Diane")

    enriched = Graph(directed=True)
    enriched.add_node("Alice", node_type="student")
    enriched.add_node("Bob", node_type="student")
    enriched.add_node("Python", node_type="course")
    enriched.add_node("Virgile", node_type="teacher")
    enriched.add_node("Labo", node_type="room")
    enriched.set_node_attribute("Alice", "niveau", "M1")
    enriched.set_node_attribute("Virgile", "dept", "Info")
    enriched.add_edge("Alice", "Python", weight=2, sign="+", edge_type="follows")
    enriched.add_edge("Bob", "Python", weight=1, sign="-", edge_type="drops")
    enriched.add_edge("Virgile", "Python", weight=4, sign="+", edge_type="teaches")
    enriched.add_edge("Alice", "Bob", weight=3, sign="+", edge_type="knows")
    enriched.set_edge_attribute("Alice", "Bob", "depuis", 2024)

    return {
        "Graphe non oriente + sommet isole": (undirected, dict(layout="spring")),
        "Graphe oriente (fleches)": (directed, dict(layout="spring")),
        "Couleurs, tailles et groupes": (
            undirected,
            dict(
                layout="spring",
                node_size={"A": 50, "Isolated": 60},
                highlight={"tab:orange": ["A", "B", "C"], "tab:green": ["D", "E", "F"], "lightgray": ["Isolated"]},
            ),
        ),
        "Graphe signe (poids et signes)": (signed, dict(layout="spring", show_weights=True)),
        "Graphe enrichi (Sprint 4)": (
            enriched,
            dict(layout="spring", show_weights=True, show_attributes=True),
        ),
        "Graphe vide": (Graph(), {}),
    }


if __name__ == "__main__":
    out = Path(__file__).parent / "output"
    out.mkdir(exist_ok=True)
    examples = build_examples()
    fig, axes = plt.subplots(2, 3, figsize=(16, 10))
    for ax, (title, (graph, opts)) in zip(axes.flat, examples.items()):
        draw_graph(graph, ax=ax, **opts)
        ax.set_title(title)
    for ax in list(axes.flat)[len(examples):]:
        ax.axis("off")
    fig.savefig(out / "gallery.png", dpi=120, bbox_inches="tight")
    print("Saved", out / "gallery.png")
    if "--show" in sys.argv:
        plt.show()
