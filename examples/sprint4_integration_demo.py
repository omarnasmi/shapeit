"""Démonstration d'intégration Sprint 4 — ShapeIt avec bibliothèques externes.

Exécuter depuis la racine du dépôt :
    python examples/sprint4_integration_demo.py
    python examples/sprint4_integration_demo.py --show

Ce script illustre :
1. La construction d'un graphe ShapeIt enrichi (poids, signes, types et attributs).
2. L'exécution des algorithmes ShapeIt (BFS, DFS, plus court chemin, coloration, densité).
3. La conversion vers NumPy (toujours disponible) et PyTorch Geometric / NetworkX
   (si installés dans l'environnement), suivie de calculs externes et de la
   reconstruction du graphe dans ShapeIt.
4. La visualisation du graphe enrichi avec ``draw_graph``.
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

if "--show" not in sys.argv:
    matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

from pdl_graph import Graph, draw_graph
from pdl_graph.converters import (
    from_heterodata,
    from_networkx,
    from_numpy,
    from_pyg_data,
    to_heterodata,
    to_networkx,
    to_numpy,
    to_pyg_data,
)


def build_enriched_graph() -> Graph:
    """Créer un graphe orienté, pondéré, signé et hétérogène avec attributs."""
    g = Graph(directed=True)

    g.add_node("Alice", node_type="personne")
    g.add_node("Bob", node_type="personne")
    g.add_node("Python", node_type="cours")
    g.add_node("Virgile", node_type="enseignant")
    g.add_node("Labo", node_type="salle")  # sommet isolé

    for node, node_type in g.node_types.items():
        g.set_node_attribute(node, "type", node_type)
    g.set_node_attribute("Alice", "niveau", "M1")
    g.set_node_attribute("Virgile", "equipe", "ILSEN")

    g.add_edge("Alice", "Python", weight=2, sign="+", edge_type="suit")
    g.add_edge("Bob", "Python", weight=1, sign="-", edge_type="abandonne")
    g.add_edge("Virgile", "Python", weight=4, sign="+", edge_type="enseigne")
    g.add_edge("Alice", "Bob", weight=3, sign="+", edge_type="connait")
    g.add_edge("Bob", "Virgile", weight=2, sign="+", edge_type="consulte")

    for (u, v), rel in g.edge_types.items():
        g.set_edge_attribute(u, v, "relation", rel)
    g.set_edge_attribute("Alice", "Bob", "depuis", 2024)

    return g


def run_shapeit_analysis(graph: Graph) -> None:
    """Vérifier la compatibilité des algorithmes ShapeIt (Sprints 1 à 4)."""
    print("=== 1. Analyse ShapeIt ===")
    print(f"Sommets ({len(graph.adjacency)}) : {list(graph.adjacency)}")
    print(f"Densité : {graph.density():.3f}")
    print(f"BFS depuis Alice : {graph.bfs('Alice')}")
    print(f"DFS depuis Alice : {graph.dfs('Alice')}")
    print(f"Marche aléatoire (seed=42) : {graph.random_walk('Alice', 4, seed=42)}")
    path, dist = graph.shortest_path("Alice", "Python")
    print(f"Plus court chemin Alice -> Python : {path} (coût = {dist})")
    print(f"Coloration gloutonne : {graph.graph_coloring()}")
    print(f"Composantes connexes (faibles) : {graph.connected_components()}")


def run_numpy_integration(graph: Graph) -> None:
    """Convertir vers NumPy, calculer des métriques matricielles et reconstruire."""
    print("\n=== 2. Intégration NumPy ===")
    nodes, weights, mask, meta = to_numpy(
        graph, return_mask=True, return_metadata=True
    )
    out_strength = weights.sum(axis=1)
    two_hop = (mask.astype(int) @ mask.astype(int)) > 0

    print("Force sortante pondérée par sommet :")
    for node, strength in zip(nodes, out_strength):
        print(f"  - {node} : {strength}")
    alice_idx = nodes.index("Alice")
    reach_2 = [nodes[j] for j, ok in enumerate(two_hop[alice_idx]) if ok]
    print(f"Sommets atteignables depuis Alice en exactement 2 sauts : {reach_2}")

    rebuilt = from_numpy(nodes, weights, edge_mask=mask, metadata=meta)
    assert set(rebuilt.adjacency) == set(graph.adjacency)
    assert rebuilt.get_edge_weight("Alice", "Python") == 2
    assert rebuilt.get_node_attribute("Alice", "niveau") == "M1"
    print("Aller-retour ShapeIt <-> NumPy validé (poids et attributs conservés).")


def run_pyg_integration(graph: Graph) -> None:
    """Convertir vers PyTorch Geometric (Data & HeteroData) si disponible."""
    print("\n=== 3. Intégration PyTorch Geometric ===")
    try:
        import torch  # noqa: F401
        import torch_geometric  # noqa: F401
    except ImportError:
        print(
            "PyTorch / PyTorch Geometric non installés dans cet environnement.\n"
            "  Installez 'torch' et 'torch_geometric' pour exécuter cette étape en direct.\n"
            "  (La suite pytest valide également les conversions PyG Data & HeteroData.)"
        )
        return

    data = to_pyg_data(graph)
    print(f"PyG Data : num_nodes={data.num_nodes}, edge_index={data.edge_index.tolist()}")
    print(f"PyG edge_weight : {data.edge_weight.tolist()}")
    rebuilt_data = from_pyg_data(data)
    assert set(rebuilt_data.adjacency) == set(graph.adjacency)

    hdata = to_heterodata(graph)
    print(f"PyG HeteroData node_types : {hdata.node_types}")
    print(f"PyG HeteroData edge_types : {hdata.edge_types}")
    rebuilt_hetero = from_heterodata(hdata)
    assert rebuilt_hetero.get_edge_attribute("Alice", "Bob", "depuis") == 2024
    print("Aller-retour ShapeIt <-> PyTorch Geometric validé.")


def run_networkx_integration(graph: Graph) -> None:
    """Convertir vers NetworkX et calculer le PageRank si disponible."""
    print("\n=== 4. Intégration NetworkX ===")
    try:
        import networkx as nx
    except ImportError:
        print("NetworkX non installé dans cet environnement (étape ignorée).")
        return

    nxg = to_networkx(graph)
    ranks = nx.pagerank(nxg, weight="weight")
    print("PageRank (NetworkX) :", {k: round(v, 3) for k, v in ranks.items()})
    rebuilt = from_networkx(nxg)
    assert rebuilt.get_node_attribute("Virgile", "equipe") == "ILSEN"
    print("Aller-retour ShapeIt <-> NetworkX validé.")


def main() -> None:
    graph = build_enriched_graph()
    run_shapeit_analysis(graph)
    run_numpy_integration(graph)
    run_pyg_integration(graph)
    run_networkx_integration(graph)

    out_dir = Path(__file__).parent / "output"
    out_dir.mkdir(exist_ok=True)
    fig, _ = draw_graph(
        graph,
        layout="spring",
        show_weights=True,
        show_attributes=True,
        title="Démonstration d'intégration Sprint 4 — ShapeIt",
    )
    out_path = out_dir / "integration_demo.png"
    fig.savefig(out_path, dpi=130, bbox_inches="tight")
    print(f"\nFigure enregistrée dans : {out_path}")
    if "--show" in sys.argv:
        plt.show()
    else:
        plt.close(fig)


if __name__ == "__main__":
    main()
