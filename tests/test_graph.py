"""Tests for pdl_graph.Graph."""

from pdl_graph import Graph


# ============================================================
# BASIC GRAPH
# ============================================================

def test_add_node():
    g = Graph()
    g.add_node("A")

    assert "A" in g.adjacency


def test_add_edge():
    g = Graph()
    g.add_edge("A", "B")

    assert "B" in g.neighbors("A")
    assert "A" in g.neighbors("B")


def test_remove_edge():
    g = Graph()

    g.add_edge("A", "B")
    g.remove_edge("A", "B")

    assert "B" not in g.neighbors("A")
    assert "A" not in g.neighbors("B")


def test_remove_node():
    g = Graph()

    g.add_edge("A", "B")
    g.remove_node("B")

    assert "B" not in g.adjacency
    assert "B" not in g.neighbors("A")


def test_directed_graph():
    g = Graph(directed=True)

    g.add_edge("A", "B")

    assert "B" in g.neighbors("A")
    assert "A" not in g.neighbors("B")


def test_adjacency_matrix():
    g = Graph()

    g.add_edge("A", "B")

    nodes, matrix = g.adjacency_matrix()

    assert nodes == [
        "A",
        "B",
    ]

    assert matrix == [
        [0, 1],
        [1, 0],
    ]


def test_degree():
    g = Graph()

    g.add_edge("A", "B")
    g.add_edge("A", "C")

    assert g.degree("A") == 2
    assert g.degree("B") == 1
    assert g.degree("C") == 1


def test_has_edge():
    g = Graph()

    g.add_edge("A", "B")

    assert g.has_edge("A", "B")
    assert g.has_edge("B", "A")
    assert not g.has_edge("A", "C")


def test_edges():
    g = Graph()

    g.add_edge("A", "B")
    g.add_edge("A", "C")

    assert len(g.edges()) == 2
    assert ("A", "B") in g.edges()
    assert ("A", "C") in g.edges()


def test_edges_directed():
    g = Graph(directed=True)

    g.add_edge("A", "B")
    g.add_edge("B", "A")

    assert len(g.edges()) == 2
    assert ("A", "B") in g.edges()
    assert ("B", "A") in g.edges()


# ============================================================
# DENSITY
# ============================================================

def test_density_empty_graph():
    g = Graph()

    assert g.density() == 0.0


def test_density_single_node():
    g = Graph()
    g.add_node("A")

    assert g.density() == 0.0


def test_density_without_edges():
    g = Graph()

    g.add_node("A")
    g.add_node("B")

    assert g.density() == 0.0


def test_density_undirected_graph():
    g = Graph()

    g.add_edge("A", "B")
    g.add_edge("B", "C")

    assert g.density() == 2 / 3


def test_density_directed_graph():
    g = Graph(directed=True)

    g.add_edge("A", "B")
    g.add_edge("B", "C")

    assert g.density() == 1 / 3


def test_density_complete_graph():
    g = Graph()

    g.add_edge("A", "B")
    g.add_edge("A", "C")
    g.add_edge("B", "C")

    assert g.density() == 1.0


def test_density_self_loop():
    g = Graph()

    g.add_edge("A", "A")
    g.add_node("B")

    assert g.density() == 0.0


def test_density_complete_directed_graph():
    g = Graph(directed=True)

    g.add_edge("A", "B")
    g.add_edge("B", "A")

    assert g.density() == 1.0


# ============================================================
# EDGE WEIGHTS
# ============================================================

def test_default_edge_weight():
    g = Graph()

    g.add_edge("A", "B")

    assert g.get_edge_weight(
        "A",
        "B",
    ) == 1

    assert g.get_edge_weight(
        "B",
        "A",
    ) == 1


def test_custom_edge_weight():
    g = Graph()

    g.add_edge(
        "A",
        "B",
        5,
    )

    assert g.get_edge_weight(
        "A",
        "B",
    ) == 5


def test_directed_edge_weight():
    g = Graph(
        directed=True
    )

    g.add_edge(
        "A",
        "B",
        4,
    )

    assert g.get_edge_weight(
        "A",
        "B",
    ) == 4


def test_remove_edge_removes_weight():
    g = Graph()

    g.add_edge(
        "A",
        "B",
        6,
    )

    g.remove_edge(
        "A",
        "B",
    )

    assert (
        "A",
        "B",
    ) not in g.weights

    assert (
        "B",
        "A",
    ) not in g.weights


def test_remove_node_removes_weights():
    g = Graph()

    g.add_edge(
        "A",
        "B",
        3,
    )

    g.add_edge(
        "B",
        "C",
        7,
    )

    g.remove_node(
        "B"
    )

    assert (
        "A",
        "B",
    ) not in g.weights

    assert (
        "B",
        "A",
    ) not in g.weights

    assert (
        "B",
        "C",
    ) not in g.weights

    assert (
        "C",
        "B",
    ) not in g.weights


def test_invalid_edge_weight():
    g = Graph()

    try:
        g.add_edge(
            "A",
            "B",
            "invalid",
        )

        assert False

    except TypeError:
        pass


# ============================================================
# SHORTEST PATH
# ============================================================

def test_shortest_path_weighted():
    g = Graph()

    g.add_edge("A", "B", 4)
    g.add_edge("A", "C", 2)
    g.add_edge("C", "B", 1)
    g.add_edge("B", "D", 3)
    g.add_edge("C", "D", 7)

    path, distance = g.shortest_path(
        "A",
        "D",
    )

    assert path == [
        "A",
        "C",
        "B",
        "D",
    ]

    assert distance == 6


def test_shortest_path_unweighted():
    g = Graph()

    g.add_edge("A", "B")
    g.add_edge("B", "C")

    path, distance = g.shortest_path(
        "A",
        "C",
    )

    assert path == [
        "A",
        "B",
        "C",
    ]

    assert distance == 2


def test_shortest_path_directed():
    g = Graph(
        directed=True
    )

    g.add_edge(
        "A",
        "B",
        2,
    )

    g.add_edge(
        "B",
        "C",
        3,
    )

    path, distance = g.shortest_path(
        "A",
        "C",
    )

    assert path == [
        "A",
        "B",
        "C",
    ]

    assert distance == 5


def test_shortest_path_same_node():
    g = Graph()

    g.add_node("A")

    path, distance = g.shortest_path(
        "A",
        "A",
    )

    assert path == [
        "A"
    ]

    assert distance == 0


def test_shortest_path_missing_start():
    g = Graph()

    g.add_node("B")

    try:
        g.shortest_path(
            "A",
            "B",
        )

        assert False

    except ValueError:
        pass


def test_shortest_path_missing_end():
    g = Graph()

    g.add_node("A")

    try:
        g.shortest_path(
            "A",
            "B",
        )

        assert False

    except ValueError:
        pass


def test_shortest_path_no_path():
    g = Graph()

    g.add_node("A")
    g.add_node("B")

    try:
        g.shortest_path(
            "A",
            "B",
        )

        assert False

    except ValueError:
        pass


def test_shortest_path_negative_weight():
    g = Graph(
        directed=True
    )

    g.add_edge(
        "A",
        "B",
        4,
    )

    g.add_edge(
        "B",
        "C",
        -2,
    )

    path, distance = g.shortest_path(
        "A",
        "C",
    )

    assert path == [
        "A",
        "B",
        "C",
    ]

    assert distance == 2


def test_shortest_path_negative_cycle():
    g = Graph(
        directed=True
    )

    g.add_edge(
        "A",
        "B",
        1,
    )

    g.add_edge(
        "B",
        "C",
        -3,
    )

    g.add_edge(
        "C",
        "A",
        1,
    )

    try:
        g.shortest_path(
            "A",
            "C",
        )

        assert False

    except ValueError as error:
        assert (
            "negative-weight cycle"
            in str(error)
        )


# ============================================================
# SIGNED GRAPHS
# ============================================================

def test_default_edge_sign():
    g = Graph()

    g.add_edge(
        "A",
        "B",
    )

    assert g.get_edge_sign(
        "A",
        "B",
    ) == "+"

    assert g.get_edge_sign(
        "B",
        "A",
    ) == "+"


def test_negative_edge_sign():
    g = Graph()

    g.add_edge(
        "A",
        "B",
        sign="-",
    )

    assert g.get_edge_sign(
        "A",
        "B",
    ) == "-"


def test_edge_sign_and_weight_are_independent():
    g = Graph()

    g.add_edge(
        "A",
        "B",
        weight=5,
        sign="-",
    )

    assert g.get_edge_weight(
        "A",
        "B",
    ) == 5

    assert g.get_edge_sign(
        "A",
        "B",
    ) == "-"


def test_set_edge_sign():
    g = Graph()

    g.add_edge(
        "A",
        "B",
        sign="+",
    )

    g.set_edge_sign(
        "A",
        "B",
        "-",
    )

    assert g.get_edge_sign(
        "A",
        "B",
    ) == "-"

    assert g.get_edge_sign(
        "B",
        "A",
    ) == "-"


def test_directed_edge_sign():
    g = Graph(
        directed=True
    )

    g.add_edge(
        "A",
        "B",
        sign="-",
    )

    assert g.get_edge_sign(
        "A",
        "B",
    ) == "-"

    assert not g.has_edge(
        "B",
        "A",
    )


def test_invalid_edge_sign():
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
    g = Graph()

    g.add_edge(
        "A",
        "B",
    )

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
    g = Graph()

    g.add_node("A")
    g.add_node("B")

    try:
        g.get_edge_sign(
            "A",
            "B",
        )

        assert False

    except ValueError:
        pass


def test_set_sign_missing_edge():
    g = Graph()

    g.add_node("A")
    g.add_node("B")

    try:
        g.set_edge_sign(
            "A",
            "B",
            "-",
        )

        assert False

    except ValueError:
        pass


def test_remove_edge_removes_sign():
    g = Graph()

    g.add_edge(
        "A",
        "B",
        sign="-",
    )

    g.remove_edge(
        "A",
        "B",
    )

    assert (
        "A",
        "B",
    ) not in g.signs

    assert (
        "B",
        "A",
    ) not in g.signs


def test_remove_node_removes_signs():
    g = Graph()

    g.add_edge(
        "A",
        "B",
        sign="+",
    )

    g.add_edge(
        "B",
        "C",
        sign="-",
    )

    g.remove_node(
        "B"
    )

    assert (
        "A",
        "B",
    ) not in g.signs

    assert (
        "B",
        "C",
    ) not in g.signs


def test_changing_sign_does_not_change_weight():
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

    assert g.get_edge_weight(
        "A",
        "B",
    ) == 8

    assert g.get_edge_sign(
        "A",
        "B",
    ) == "-"


# ============================================================
# HETEROGENEOUS GRAPHS
# ============================================================

def test_default_node_type():
    g = Graph()

    g.add_node(
        "A"
    )

    assert g.get_node_type(
        "A"
    ) == "default"


def test_custom_node_type():
    g = Graph()

    g.add_node(
        "Alice",
        node_type="person",
    )

    assert g.get_node_type(
        "Alice"
    ) == "person"


def test_set_node_type():
    g = Graph()

    g.add_node(
        "Alice"
    )

    g.set_node_type(
        "Alice",
        "student",
    )

    assert g.get_node_type(
        "Alice"
    ) == "student"


def test_nodes_by_type():
    g = Graph()

    g.add_node(
        "Alice",
        node_type="person",
    )

    g.add_node(
        "Bob",
        node_type="person",
    )

    g.add_node(
        "Python",
        node_type="course",
    )

    assert g.nodes_by_type(
        "person"
    ) == [
        "Alice",
        "Bob",
    ]


def test_default_edge_type():
    g = Graph()

    g.add_edge(
        "A",
        "B",
    )

    assert g.get_edge_type(
        "A",
        "B",
    ) == "default"


def test_custom_edge_type():
    g = Graph()

    g.add_node(
        "Alice",
        node_type="student",
    )

    g.add_node(
        "Python",
        node_type="course",
    )

    g.add_edge(
        "Alice",
        "Python",
        edge_type="follows",
    )

    assert g.get_edge_type(
        "Alice",
        "Python",
    ) == "follows"


def test_undirected_edge_type():
    g = Graph()

    g.add_edge(
        "A",
        "B",
        edge_type="friend",
    )

    assert g.get_edge_type(
        "A",
        "B",
    ) == "friend"

    assert g.get_edge_type(
        "B",
        "A",
    ) == "friend"


def test_directed_edge_type():
    g = Graph(
        directed=True
    )

    g.add_edge(
        "Alice",
        "Python",
        edge_type="follows",
    )

    assert g.get_edge_type(
        "Alice",
        "Python",
    ) == "follows"

    assert not g.has_edge(
        "Python",
        "Alice",
    )


def test_set_edge_type():
    g = Graph()

    g.add_edge(
        "A",
        "B",
    )

    g.set_edge_type(
        "A",
        "B",
        "friend",
    )

    assert g.get_edge_type(
        "A",
        "B",
    ) == "friend"

    assert g.get_edge_type(
        "B",
        "A",
    ) == "friend"


def test_edges_by_type():
    g = Graph()

    g.add_edge(
        "A",
        "B",
        edge_type="friend",
    )

    g.add_edge(
        "B",
        "C",
        edge_type="enemy",
    )

    assert g.edges_by_type(
        "friend"
    ) == [
        ("A", "B")
    ]


def test_remove_node_removes_node_type():
    g = Graph()

    g.add_node(
        "Alice",
        node_type="person",
    )

    g.remove_node(
        "Alice"
    )

    assert (
        "Alice"
        not in g.node_types
    )


def test_remove_node_removes_edge_types():
    g = Graph()

    g.add_edge(
        "A",
        "B",
        edge_type="friend",
    )

    g.add_edge(
        "B",
        "C",
        edge_type="enemy",
    )

    g.remove_node(
        "B"
    )

    assert (
        "A",
        "B",
    ) not in g.edge_types

    assert (
        "B",
        "C",
    ) not in g.edge_types


def test_remove_edge_removes_edge_type():
    g = Graph()

    g.add_edge(
        "A",
        "B",
        edge_type="friend",
    )

    g.remove_edge(
        "A",
        "B",
    )

    assert (
        "A",
        "B",
    ) not in g.edge_types

    assert (
        "B",
        "A",
    ) not in g.edge_types


def test_missing_node_type():
    g = Graph()

    try:
        g.get_node_type(
            "A"
        )

        assert False

    except ValueError:
        pass


def test_missing_edge_type():
    g = Graph()

    g.add_node("A")
    g.add_node("B")

    try:
        g.get_edge_type(
            "A",
            "B",
        )

        assert False

    except ValueError:
        pass


def test_invalid_node_type():
    g = Graph()

    try:
        g.add_node(
            "A",
            node_type="",
        )

        assert False

    except ValueError:
        pass


def test_invalid_edge_type():
    g = Graph()

    try:
        g.add_edge(
            "A",
            "B",
            edge_type="",
        )

        assert False

    except ValueError:
        pass


def test_heterogeneous_graph_keeps_weight_and_sign():
    g = Graph()

    g.add_node(
        "Alice",
        node_type="person",
    )

    g.add_node(
        "Bob",
        node_type="person",
    )

    g.add_edge(
        "Alice",
        "Bob",
        weight=7,
        sign="-",
        edge_type="opposes",
    )

    assert g.get_edge_weight(
        "Alice",
        "Bob",
    ) == 7

    assert g.get_edge_sign(
        "Alice",
        "Bob",
    ) == "-"

    assert g.get_edge_type(
        "Alice",
        "Bob",
    ) == "opposes"