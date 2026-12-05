"""Tests for :class:`~pdl_graph.Graph`.

Each test function exercises a single public method or a closely related
pair of methods to keep failure messages narrow and easy to diagnose.
Tests follow the Arrange / Act / Assert pattern.
"""

from pdl_graph import Graph


def test_add_node():
    """Adding a node inserts it into the adjacency mapping."""
    g = Graph()

    g.add_node("A")

    assert "A" in g.adjacency


def test_add_edge():
    """Adding an undirected edge registers both directions."""
    g = Graph()

    g.add_edge("A", "B")

    assert "B" in g.neighbors("A")
    assert "A" in g.neighbors("B")


def test_remove_edge():
    """Removing an undirected edge clears both directions."""
    g = Graph()

    g.add_edge("A", "B")
    g.remove_edge("A", "B")

    assert "B" not in g.neighbors("A")
    assert "A" not in g.neighbors("B")


def test_remove_node():
    """Removing a node deletes it and all references to it."""
    g = Graph()

    g.add_edge("A", "B")
    g.remove_node("B")

    assert "B" not in g.adjacency
    assert "B" not in g.neighbors("A")


def test_directed_graph():
    """A directed graph only stores the stated direction."""
    g = Graph(directed=True)

    g.add_edge("A", "B")

    assert "B" in g.neighbors("A")
    assert "A" not in g.neighbors("B")


def test_adjacency_matrix():
    """The adjacency matrix reflects an undirected edge."""
    g = Graph()

    g.add_edge("A", "B")

    nodes, matrix = g.adjacency_matrix()

    assert nodes == ["A", "B"]
    assert matrix == [
        [0, 1],
        [1, 0],
    ]


def test_degree():
    """The degree equals the number of direct neighbours."""
    g = Graph()

    g.add_edge("A", "B")
    g.add_edge("A", "C")

    assert g.degree("A") == 2
    assert g.degree("B") == 1
    assert g.degree("C") == 1


def test_has_edge():
    """has_edge returns True for existing edges."""
    g = Graph()

    g.add_edge("A", "B")

    assert g.has_edge("A", "B")
    assert g.has_edge("B", "A")
    assert not g.has_edge("A", "C")


def test_edges():
    """edges() returns every undirected edge once."""
    g = Graph()

    g.add_edge("A", "B")
    g.add_edge("A", "C")

    assert len(g.edges()) == 2
    assert ("A", "B") in g.edges()
    assert ("A", "C") in g.edges()


def test_edges_directed():
    """Directed edges are stored independently."""
    g = Graph(directed=True)

    g.add_edge("A", "B")
    g.add_edge("B", "A")

    assert len(g.edges()) == 2
    assert ("A", "B") in g.edges()
    assert ("B", "A") in g.edges()


def test_density_empty_graph():
    """An empty graph has density 0."""
    g = Graph()

    assert g.density() == 0.0


def test_density_single_node():
    """A graph with one node has density 0."""
    g = Graph()
    g.add_node("A")

    assert g.density() == 0.0


def test_density_without_edges():
    """A graph without edges has density 0."""
    g = Graph()

    g.add_node("A")
    g.add_node("B")

    assert g.density() == 0.0


def test_density_undirected_graph():
    """Check density of a partially connected undirected graph."""
    g = Graph()

    g.add_edge("A", "B")
    g.add_edge("B", "C")

    assert g.density() == 2 / 3


def test_density_directed_graph():
    """Check density of a partially connected directed graph."""
    g = Graph(directed=True)

    g.add_edge("A", "B")
    g.add_edge("B", "C")

    assert g.density() == 1 / 3


def test_density_complete_graph():
    """A complete undirected graph has density 1."""
    g = Graph()

    g.add_edge("A", "B")
    g.add_edge("A", "C")
    g.add_edge("B", "C")

    assert g.density() == 1.0


def test_density_self_loop():
    """Self-loops are ignored in density calculation."""
    g = Graph()

    g.add_edge("A", "A")
    g.add_node("B")

    assert g.density() == 0.0


def test_density_complete_directed_graph():
    """A complete directed graph has density 1."""
    g = Graph(directed=True)

    g.add_edge("A", "B")
    g.add_edge("B", "A")

    assert g.density() == 1.0


# ============================================================
# EDGE WEIGHTS
# ============================================================

def test_default_edge_weight():
    """An edge without explicit weight has weight 1."""
    g = Graph()

    g.add_edge("A", "B")

    assert g.get_edge_weight("A", "B") == 1
    assert g.get_edge_weight("B", "A") == 1


def test_custom_edge_weight():
    """An edge can store a custom numerical weight."""
    g = Graph()

    g.add_edge("A", "B", 5)

    assert g.get_edge_weight("A", "B") == 5
    assert g.get_edge_weight("B", "A") == 5


def test_directed_edge_weight():
    """A directed graph stores weight in the given direction."""
    g = Graph(directed=True)

    g.add_edge("A", "B", 4)

    assert g.get_edge_weight("A", "B") == 4


def test_remove_edge_removes_weight():
    """Removing an edge removes its stored weight."""
    g = Graph()

    g.add_edge("A", "B", 6)
    g.remove_edge("A", "B")

    assert ("A", "B") not in g.weights
    assert ("B", "A") not in g.weights


def test_remove_node_removes_weights():
    """Removing a node removes every associated weight."""
    g = Graph()

    g.add_edge("A", "B", 3)
    g.add_edge("B", "C", 7)

    g.remove_node("B")

    assert ("A", "B") not in g.weights
    assert ("B", "A") not in g.weights
    assert ("B", "C") not in g.weights
    assert ("C", "B") not in g.weights


def test_invalid_edge_weight():
    """A non-numeric edge weight must be rejected."""
    g = Graph()

    try:
        g.add_edge("A", "B", "invalid")
        assert False
    except TypeError:
        pass


# ============================================================
# SHORTEST PATH
# ============================================================

def test_shortest_path_weighted():
    """Dijkstra returns the shortest weighted path."""
    g = Graph()

    g.add_edge("A", "B", 4)
    g.add_edge("A", "C", 2)
    g.add_edge("C", "B", 1)
    g.add_edge("B", "D", 3)
    g.add_edge("C", "D", 7)

    path, distance = g.shortest_path("A", "D")

    assert path == ["A", "C", "B", "D"]
    assert distance == 6


def test_shortest_path_unweighted():
    """Unweighted edges have a cost of 1."""
    g = Graph()

    g.add_edge("A", "B")
    g.add_edge("B", "C")

    path, distance = g.shortest_path("A", "C")

    assert path == ["A", "B", "C"]
    assert distance == 2


def test_shortest_path_directed():
    """Shortest path respects edge direction."""
    g = Graph(directed=True)

    g.add_edge("A", "B", 2)
    g.add_edge("B", "C", 3)

    path, distance = g.shortest_path("A", "C")

    assert path == ["A", "B", "C"]
    assert distance == 5


def test_shortest_path_same_node():
    """A path from a node to itself has distance 0."""
    g = Graph()

    g.add_node("A")

    path, distance = g.shortest_path("A", "A")

    assert path == ["A"]
    assert distance == 0


def test_shortest_path_missing_start():
    """Missing starting node raises ValueError."""
    g = Graph()

    g.add_node("B")

    try:
        g.shortest_path("A", "B")
        assert False
    except ValueError:
        pass


def test_shortest_path_missing_end():
    """Missing destination raises ValueError."""
    g = Graph()

    g.add_node("A")

    try:
        g.shortest_path("A", "B")
        assert False
    except ValueError:
        pass


def test_shortest_path_no_path():
    """No route between nodes raises ValueError."""
    g = Graph()

    g.add_node("A")
    g.add_node("B")

    try:
        g.shortest_path("A", "B")
        assert False
    except ValueError:
        pass


def test_shortest_path_negative_weight():
    """Dijkstra rejects negative edge weights."""
    g = Graph()

    g.add_edge("A", "B", -2)

    try:
        g.shortest_path("A", "B")
        assert False
    except ValueError:
        pass


# ============================================================
# SIGNED GRAPHS
# ============================================================

def test_default_edge_sign():
    """An edge is positive by default."""
    g = Graph()

    g.add_edge("A", "B")

    assert g.get_edge_sign("A", "B") == "+"
    assert g.get_edge_sign("B", "A") == "+"


def test_negative_edge_sign():
    """An edge can explicitly have a negative sign."""
    g = Graph()

    g.add_edge("A", "B", sign="-")

    assert g.get_edge_sign("A", "B") == "-"
    assert g.get_edge_sign("B", "A") == "-"


def test_edge_sign_and_weight_are_independent():
    """The edge sign is independent from its weight."""
    g = Graph()

    g.add_edge(
        "A",
        "B",
        weight=5,
        sign="-",
    )

    assert g.get_edge_weight("A", "B") == 5
    assert g.get_edge_sign("A", "B") == "-"


def test_set_edge_sign():
    """The sign of an existing edge can be changed."""
    g = Graph()

    g.add_edge("A", "B", sign="+")
    g.set_edge_sign("A", "B", "-")

    assert g.get_edge_sign("A", "B") == "-"
    assert g.get_edge_sign("B", "A") == "-"


def test_directed_edge_sign():
    """A directed graph stores a sign in one direction."""
    g = Graph(directed=True)

    g.add_edge("A", "B", sign="-")

    assert g.get_edge_sign("A", "B") == "-"
    assert not g.has_edge("B", "A")


def test_invalid_edge_sign():
    """An invalid sign must be rejected."""
    g = Graph()

    try:
        g.add_edge(
            "A",
            "B",
            sign="invalid",
        )
        assert False
    except ValueError:
        pass


def test_invalid_modified_edge_sign():
    """Changing an edge to an invalid sign is rejected."""
    g = Graph()

    g.add_edge("A", "B")

    try:
        g.set_edge_sign(
            "A",
            "B",
            "invalid",
        )
        assert False
    except ValueError:
        pass


def test_get_sign_missing_edge():
    """Reading the sign of a missing edge raises ValueError."""
    g = Graph()

    g.add_node("A")
    g.add_node("B")

    try:
        g.get_edge_sign("A", "B")
        assert False
    except ValueError:
        pass


def test_set_sign_missing_edge():
    """Changing the sign of a missing edge raises ValueError."""
    g = Graph()

    g.add_node("A")
    g.add_node("B")

    try:
        g.set_edge_sign("A", "B", "-")
        assert False
    except ValueError:
        pass


def test_remove_edge_removes_sign():
    """Removing an edge removes its stored sign."""
    g = Graph()

    g.add_edge("A", "B", sign="-")
    g.remove_edge("A", "B")

    assert ("A", "B") not in g.signs
    assert ("B", "A") not in g.signs


def test_remove_node_removes_signs():
    """Removing a node removes every associated sign."""
    g = Graph()

    g.add_edge("A", "B", sign="+")
    g.add_edge("B", "C", sign="-")

    g.remove_node("B")

    assert ("A", "B") not in g.signs
    assert ("B", "A") not in g.signs
    assert ("B", "C") not in g.signs
    assert ("C", "B") not in g.signs


def test_changing_sign_does_not_change_weight():
    """Changing the sign must not modify the weight."""
    g = Graph()

    g.add_edge(
        "A",
        "B",
        weight=8,
        sign="+",
    )

    g.set_edge_sign(
        "A",
        "B",
        "-",
    )

    assert g.get_edge_weight("A", "B") == 8
    assert g.get_edge_sign("A", "B") == "-"