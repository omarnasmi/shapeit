"""Integration and regression tests for Sprint 4 features and interoperability.

Covers:
- Node and edge attributes, edge signs, and heterogeneous node/edge types
- Compatibility with Sprints 1-3 (BFS, DFS, random walk, shortest path,
  graph coloring, connected components, density, degree, visualization)
- Edge cases (empty graphs, isolated nodes, directed/undirected, invalid inputs)
- Conversions with NumPy, PyTorch Geometric (Data & HeteroData), and NetworkX
"""

from __future__ import annotations

import importlib.util
import sys
from types import ModuleType

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pytest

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


# ----------------------------------------------------------------------
# Helpers for optional external libraries (PyG / NetworkX)
# ----------------------------------------------------------------------


def _has_module(name: str) -> bool:
    return importlib.util.find_spec(name) is not None


def _install_fake_pyg(monkeypatch):
    """Register minimal faithful torch & torch_geometric.data shims when absent."""
    if _has_module("torch") and _has_module("torch_geometric"):
        return

    torch_mod = ModuleType("torch")
    torch_mod.long = "int64"
    torch_mod.float64 = "float64"

    class FakeTensor:
        def __init__(self, arr, dtype=None):
            self._arr = np.asarray(arr, dtype=np.int64 if dtype == "int64" else np.float64)
            self.dtype = dtype or ("int64" if self._arr.dtype.kind in "iu" else "float64")

        @property
        def ndim(self):
            return self._arr.ndim

        @property
        def shape(self):
            return self._arr.shape

        @property
        def T(self):
            return FakeTensor(self._arr.T, dtype=self.dtype)

        def contiguous(self):
            return FakeTensor(np.ascontiguousarray(self._arr), dtype=self.dtype)

        def numel(self):
            return int(self._arr.size)

        def tolist(self):
            return self._arr.tolist()

        def __getitem__(self, idx):
            val = self._arr[idx]
            if np.ndim(val) == 0:
                return FakeScalar(val.item())
            return FakeTensor(val, dtype=self.dtype)

    class FakeScalar:
        def __init__(self, value):
            self._value = value

        def item(self):
            return self._value

        def __int__(self):
            return int(self._value)

    torch_mod.Tensor = FakeTensor
    torch_mod.tensor = lambda data, dtype=None: FakeTensor(data, dtype=dtype)
    torch_mod.empty = lambda shape, dtype=None: FakeTensor(
        np.empty(shape, dtype=np.int64 if dtype == "int64" else np.float64),
        dtype=dtype,
    )

    pyg_mod = ModuleType("torch_geometric")
    pyg_data_mod = ModuleType("torch_geometric.data")

    class FakeData:
        def __init__(self, edge_index=None, edge_weight=None, num_nodes=0):
            self.edge_index = edge_index
            self.edge_weight = edge_weight
            self.num_nodes = num_nodes

    class FakeStore:
        def __init__(self):
            self.num_nodes = 0

    class FakeHeteroData:
        def __init__(self):
            self._node_stores: dict[str, FakeStore] = {}
            self._edge_stores: dict[tuple[str, str, str], FakeStore] = {}

        def __getitem__(self, key):
            if isinstance(key, tuple):
                return self._edge_stores.setdefault(key, FakeStore())
            return self._node_stores.setdefault(key, FakeStore())

        @property
        def node_types(self):
            return list(self._node_stores.keys())

        @property
        def edge_types(self):
            return list(self._edge_stores.keys())

    pyg_data_mod.Data = FakeData
    pyg_data_mod.HeteroData = FakeHeteroData
    pyg_mod.data = pyg_data_mod

    monkeypatch.setitem(sys.modules, "torch", torch_mod)
    monkeypatch.setitem(sys.modules, "torch_geometric", pyg_mod)
    monkeypatch.setitem(sys.modules, "torch_geometric.data", pyg_data_mod)


def _install_fake_networkx(monkeypatch):
    """Register minimal faithful networkx shim when networkx is absent."""
    if _has_module("networkx"):
        return

    nx_mod = ModuleType("networkx")

    class _BaseNxGraph:
        _directed = False

        def __init__(self):
            self._nodes: dict[object, dict] = {}
            self._edges: dict[tuple[object, object], dict] = {}

        def is_directed(self):
            return self._directed

        def add_node(self, node, **attrs):
            self._nodes.setdefault(node, {}).update(attrs)

        def add_edge(self, u, v, **attrs):
            self.add_node(u)
            self.add_node(v)
            key = (u, v) if self._directed or str(u) <= str(v) else (v, u)
            self._edges[key] = dict(attrs)

        def nodes(self, data=False):
            if data:
                return list(self._nodes.items())
            return list(self._nodes.keys())

        def edges(self, data=False):
            if data:
                return [(u, v, dict(a)) for (u, v), a in self._edges.items()]
            return list(self._edges.keys())

    class FakeGraph(_BaseNxGraph):
        _directed = False

    class FakeDiGraph(_BaseNxGraph):
        _directed = True

    class FakeMultiGraph(FakeGraph):
        def add_edge(self, u, v, **attrs):
            self.add_node(u)
            self.add_node(v)
            self._edge_list = getattr(self, "_edge_list", [])
            self._edge_list.append((u, v, dict(attrs)))

        def edges(self, data=False):
            items = getattr(self, "_edge_list", [])
            if data:
                return items
            return [(u, v) for u, v, _ in items]

    class FakeMultiDiGraph(FakeMultiGraph):
        _directed = True

    nx_mod.Graph = FakeGraph
    nx_mod.DiGraph = FakeDiGraph
    nx_mod.MultiGraph = FakeMultiGraph
    nx_mod.MultiDiGraph = FakeMultiDiGraph
    monkeypatch.setitem(sys.modules, "networkx", nx_mod)


# ----------------------------------------------------------------------
# 1. Sprint 4 Attributes, Signs, and Heterogeneous Types
# ----------------------------------------------------------------------


def test_node_and_edge_attributes_lifecycle_and_cleanup():
    """Attributes on nodes and edges are stored, shared if undirected, and cleaned up."""
    g = Graph(directed=False)
    g.add_edge("Alice", "Bob", weight=2)
    g.add_node("Solo")

    g.set_node_attribute("Alice", "age", 22)
    g.set_node_attribute("Solo", "role", "guest")
    g.set_edge_attribute("Alice", "Bob", "relation", "ami")

    assert g.get_node_attribute("Alice", "age") == 22
    assert g.get_node_attribute("Solo", "role") == "guest"
    assert g.get_edge_attribute("Alice", "Bob", "relation") == "ami"
    assert g.get_edge_attribute("Bob", "Alice", "relation") == "ami"

    g.remove_node_attribute("Solo", "role")
    with pytest.raises(ValueError):
        g.get_node_attribute("Solo", "role")

    g.remove_edge_attribute("Alice", "Bob", "relation")
    with pytest.raises(ValueError):
        g.get_edge_attribute("Bob", "Alice", "relation")

    g.set_edge_attribute("Alice", "Bob", "since", 2024)
    g.remove_node("Bob")
    assert "Bob" not in g.node_attributes
    assert ("Alice", "Bob") not in g.edge_attributes
    assert ("Bob", "Alice") not in g.edge_attributes


def test_attributes_invalid_inputs():
    """Missing nodes, edges, or attribute keys raise ValueError."""
    g = Graph()
    g.add_edge("A", "B")

    with pytest.raises(ValueError):
        g.set_node_attribute("MISSING", "k", 1)
    with pytest.raises(ValueError):
        g.get_node_attribute("A", "missing_key")
    with pytest.raises(ValueError):
        g.remove_node_attribute("A", "missing_key")
    with pytest.raises(ValueError):
        g.set_edge_attribute("A", "MISSING", "k", 1)
    with pytest.raises(ValueError):
        g.get_edge_attribute("A", "B", "missing_key")
    with pytest.raises(ValueError):
        g.remove_edge_attribute("A", "B", "missing_key")


def test_signs_types_and_weights_combined_directed_and_undirected():
    """Signs, types, weights, and attributes stay independent on directed & undirected graphs."""
    dg = Graph(directed=True)
    dg.add_node("Alice", node_type="student")
    dg.add_node("Python", node_type="course")
    dg.add_node("Room1", node_type="room")  # isolated
    dg.add_edge("Alice", "Python", weight=3.5, sign="-", edge_type="drops")
    dg.set_node_attribute("Alice", "level", "M1")
    dg.set_edge_attribute("Alice", "Python", "reason", "clash")

    assert dg.get_node_type("Alice") == "student"
    assert dg.get_node_type("Room1") == "room"
    assert dg.get_edge_weight("Alice", "Python") == 3.5
    assert dg.get_edge_sign("Alice", "Python") == "-"
    assert dg.get_edge_type("Alice", "Python") == "drops"
    assert dg.get_edge_attribute("Alice", "Python", "reason") == "clash"
    assert dg.nodes_by_type("student") == ["Alice"]
    assert dg.edges_by_type("drops") == [("Alice", "Python")]

    with pytest.raises(TypeError):
        dg.add_node("X", node_type=123)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        dg.add_edge("Alice", "Room1", sign="?")
    with pytest.raises(ValueError):
        dg.add_edge("Alice", "Room1", edge_type="   ")


# ----------------------------------------------------------------------
# 2. Compatibility with Sprints 1-3 & Non-Regression
# ----------------------------------------------------------------------


def test_sprint4_graph_compatible_with_sprint1_to_3_algorithms():
    """Enriched graphs (weights, signs, types, attrs) work with all Sprints 1-3 algorithms."""
    g = Graph()
    g.add_node("A", node_type="hub")
    g.add_node("B", node_type="relay")
    g.add_node("C", node_type="relay")
    g.add_node("D", node_type="leaf")
    g.add_node("ISO", node_type="isolated")

    g.add_edge("A", "B", weight=4, sign="+", edge_type="fiber")
    g.add_edge("A", "C", weight=1, sign="-", edge_type="backup")
    g.add_edge("C", "B", weight=1, sign="+", edge_type="fiber")
    g.add_edge("B", "D", weight=2, sign="+", edge_type="copper")
    g.set_node_attribute("A", "city", "Avignon")
    g.set_edge_attribute("A", "C", "latency", 12)

    assert g.degree("A") == 2
    assert g.degree("ISO") == 0
    assert g.density() == pytest.approx(4 / 10)
    assert len(g.connected_components()) == 2

    nodes, matrix = g.adjacency_matrix()
    assert len(nodes) == 5
    assert len(matrix) == 5

    assert g.bfs("A") == ["A", "B", "C", "D"]
    assert g.dfs("A")[0] == "A"
    assert set(g.dfs("A")) == {"A", "B", "C", "D"}

    walk = g.random_walk("A", steps=6, seed=7)
    assert walk[0] == "A"
    assert all(g.has_edge(u, v) for u, v in zip(walk, walk[1:]))

    path, dist = g.shortest_path("A", "D")
    assert path == ["A", "C", "B", "D"]
    assert dist == 4

    colors = g.graph_coloring()
    assert set(colors) == {"A", "B", "C", "D", "ISO"}
    assert all(colors[u] != colors[v] for u, v in g.edges() if u != v)

    fig, ax = draw_graph(g, layout="spring", show_weights=True, show_attributes=True)
    assert ax.get_legend() is not None
    plt.close(fig)


def test_graph_coloring_rejects_self_loop():
    """graph_coloring rejects graphs containing self-loops."""
    g = Graph()
    g.add_edge("A", "A")
    with pytest.raises(ValueError, match="self-loops"):
        g.graph_coloring()


# ----------------------------------------------------------------------
# 3. Interoperability — NumPy
# ----------------------------------------------------------------------


def test_numpy_roundtrip_with_mask_and_metadata():
    """NumPy conversion preserves zero-weight edges, orientation, and attributes when requested."""
    g = Graph(directed=True)
    g.add_edge("A", "B", weight=0)
    g.add_edge("B", "C", weight=3.5)
    g.add_node("ISO")
    g.set_node_attribute("A", "role", "source")
    g.set_edge_attribute("A", "B", "relation", "links")

    nodes, matrix, mask, metadata = to_numpy(g, return_mask=True, return_metadata=True)
    assert nodes == ["A", "B", "C", "ISO"]
    assert matrix.shape == (4, 4)
    assert bool(mask[0, 1]) is True

    rebuilt = from_numpy(nodes, matrix, edge_mask=mask, metadata=metadata)
    assert rebuilt.directed is True
    assert rebuilt.has_edge("A", "B")
    assert rebuilt.get_edge_weight("A", "B") == 0.0
    assert rebuilt.get_edge_weight("B", "C") == 3.5
    assert rebuilt.get_node_attribute("A", "role") == "source"
    assert rebuilt.get_edge_attribute("A", "B", "relation") == "links"
    assert "ISO" in rebuilt.adjacency


def test_numpy_known_data_losses_and_validation():
    """Documented NumPy limits: zero-weight edges & metadata drop without mask/metadata."""
    g = Graph(directed=True)
    g.add_edge("A", "B", weight=0)
    g.add_edge("B", "C", weight=2)
    g.set_node_attribute("A", "tag", "x")

    nodes, matrix = to_numpy(g)
    # Without mask & metadata: directed becomes False (error on asymmetric matrix!)
    with pytest.raises(ValueError, match="symmetric"):
        from_numpy(nodes, matrix)

    # Even specifying directed=True, weight=0 edge & attributes are lost without mask/metadata
    rebuilt = from_numpy(nodes, matrix, directed=True)
    assert not rebuilt.has_edge("A", "B")
    assert rebuilt.has_edge("B", "C")
    assert rebuilt.node_attributes == {}

    # Empty graph round-trip
    e_nodes, e_mat, e_mask, e_meta = to_numpy(Graph(), return_mask=True, return_metadata=True)
    assert e_nodes == []
    assert e_mat.shape == (0, 0)
    assert from_numpy(e_nodes, e_mat, edge_mask=e_mask, metadata=e_meta).adjacency == {}

    # Invalid input
    with pytest.raises(TypeError):
        to_numpy("not a graph")  # type: ignore[arg-type]


# ----------------------------------------------------------------------
# 4. Interoperability — PyTorch Geometric (Data & HeteroData)
# ----------------------------------------------------------------------


def test_pyg_data_roundtrip_undirected_directed_empty_and_isolated(monkeypatch):
    """to_pyg_data / from_pyg_data handle weighted, directed, undirected, empty & isolated graphs."""
    _install_fake_pyg(monkeypatch)

    # Undirected weighted graph with isolated node + attributes
    g = Graph(directed=False)
    g.add_edge("A", "B", weight=0)
    g.add_edge("B", "C", weight=5)
    g.add_node("ISO")
    g.set_node_attribute("A", "score", 10)
    g.set_edge_attribute("A", "B", "kind", "zero_link")

    data = to_pyg_data(g)
    assert data.num_nodes == 4
    # Undirected A-B and B-C expand to 4 directed edges in edge_index
    assert data.edge_index.shape == (2, 4)
    assert data.edge_weight.tolist() == [0.0, 0.0, 5.0, 5.0]

    rebuilt = from_pyg_data(data)
    assert rebuilt.directed is False
    assert set(rebuilt.adjacency) == {"A", "B", "C", "ISO"}
    assert rebuilt.get_edge_weight("A", "B") == 0
    assert rebuilt.get_edge_weight("B", "C") == 5
    assert rebuilt.get_node_attribute("A", "score") == 10
    assert rebuilt.get_edge_attribute("B", "A", "kind") == "zero_link"

    # Directed graph with negative weight
    dg = Graph(directed=True)
    dg.add_edge("X", "Y", weight=-2)
    d_data = to_pyg_data(dg)
    assert d_data.edge_index.tolist() == [[0], [1]]
    rebuilt_dg = from_pyg_data(d_data)
    assert rebuilt_dg.directed is True
    assert rebuilt_dg.get_edge_weight("X", "Y") == -2
    assert not rebuilt_dg.has_edge("Y", "X")

    # Empty graph
    empty_data = to_pyg_data(Graph())
    assert empty_data.num_nodes == 0
    assert empty_data.edge_index.shape == (2, 0)
    assert from_pyg_data(empty_data).adjacency == {}


def test_pyg_data_external_validation_and_errors(monkeypatch):
    """from_pyg_data validates orientation, indices, and conflicting parallel edges."""
    _install_fake_pyg(monkeypatch)
    import torch
    from torch_geometric.data import Data

    # Missing orientation on external Data
    ext = Data(
        edge_index=torch.tensor([[0, 0], [1, 1]], dtype=torch.long),
        edge_weight=torch.tensor([1.0, 2.0], dtype=torch.float64),
        num_nodes=2,
    )
    with pytest.raises(ValueError, match="orientation"):
        from_pyg_data(ext)

    # Parallel edges with conflicting weights are rejected
    with pytest.raises(ValueError, match="Conflicting weights"):
        from_pyg_data(ext, directed=True)

    # Out-of-range node index
    bad_idx = Data(
        edge_index=torch.tensor([[0], [5]], dtype=torch.long),
        num_nodes=2,
    )
    with pytest.raises(ValueError, match="Invalid node index"):
        from_pyg_data(bad_idx, directed=True)

    with pytest.raises(TypeError):
        from_pyg_data("not_pyg_data")


def test_pyg_heterodata_roundtrip_and_constraints(monkeypatch):
    """to_heterodata / from_heterodata preserve vertex types, relation types, weights, and attrs."""
    _install_fake_pyg(monkeypatch)

    g = Graph(directed=True)
    g.add_edge("Alice", "Google", weight=2)
    g.add_edge("Alice", "Bob", weight=1)
    g.add_node("Charlie")
    g.set_node_attribute("Alice", "type", "personne")
    g.set_node_attribute("Alice", "age", 22)
    g.set_node_attribute("Bob", "type", "personne")
    g.set_node_attribute("Charlie", "type", "personne")
    g.set_node_attribute("Google", "type", "entreprise")
    g.set_edge_attribute("Alice", "Google", "relation", "travaille_pour")
    g.set_edge_attribute("Alice", "Google", "depuis", 2024)
    g.set_edge_attribute("Alice", "Bob", "relation", "connait")

    hdata = to_heterodata(g)
    assert set(hdata.node_types) == {"personne", "entreprise"}
    assert hdata["personne"].num_nodes == 3
    assert hdata["entreprise"].num_nodes == 1
    assert ("personne", "travaille_pour", "entreprise") in hdata.edge_types
    assert ("personne", "connait", "personne") in hdata.edge_types

    rebuilt = from_heterodata(hdata)
    assert rebuilt.directed is True
    assert set(rebuilt.adjacency) == {"Alice", "Google", "Bob", "Charlie"}
    assert rebuilt.get_node_attribute("Alice", "type") == "personne"
    assert rebuilt.get_node_attribute("Alice", "age") == 22
    assert rebuilt.get_edge_attribute("Alice", "Google", "relation") == "travaille_pour"
    assert rebuilt.get_edge_attribute("Alice", "Google", "depuis") == 2024
    assert rebuilt.get_edge_weight("Alice", "Google") == 2

    # Empty graph
    empty_h = to_heterodata(Graph())
    assert empty_h.node_types == []
    assert from_heterodata(empty_h).adjacency == {}

    # External HeteroData without node_labels generates collision-free (type, index) nodes
    import torch
    from torch_geometric.data import HeteroData

    ext = HeteroData()
    ext["user"].num_nodes = 2
    ext["item"].num_nodes = 1
    ext[("user", "buys", "item")].edge_index = torch.tensor([[0], [0]], dtype=torch.long)
    rebuilt_ext = from_heterodata(ext, directed=True)
    assert ("user", 0) in rebuilt_ext.adjacency
    assert ("item", 0) in rebuilt_ext.adjacency
    assert rebuilt_ext.has_edge(("user", 0), ("item", 0))


def test_real_pyg_data_and_heterodata_integration():
    """Exercise conversions against PyG itself when the optional dependency is installed."""
    pytest.importorskip("torch")
    pyg_data = pytest.importorskip("torch_geometric.data")

    graph = Graph(directed=True)
    graph.add_node("Alice", node_type="person")
    graph.add_node("Book", node_type="item")
    graph.add_node("Isolated", node_type="person")
    graph.set_node_attribute("Alice", "type", "person")
    graph.set_node_attribute("Book", "type", "item")
    graph.set_node_attribute("Isolated", "type", "person")
    graph.add_edge("Alice", "Book", weight=2.5)
    graph.set_node_attribute("Alice", "age", 22)
    graph.set_edge_attribute("Alice", "Book", "relation", "reads")

    data = to_pyg_data(graph)
    assert isinstance(data, pyg_data.Data)
    assert data.num_nodes == 3
    assert data.edge_index.tolist() == [[0], [1]]
    assert data.edge_weight.tolist() == [2.5]
    assert from_pyg_data(data).get_node_attribute("Alice", "age") == 22

    hetero = to_heterodata(graph)
    assert isinstance(hetero, pyg_data.HeteroData)
    assert ("person", "reads", "item") in hetero.edge_types
    rebuilt = from_heterodata(hetero)
    assert rebuilt.directed is True
    assert rebuilt.get_node_attribute("Alice", "type") == "person"
    assert rebuilt.get_edge_weight("Alice", "Book") == 2.5
    assert "Isolated" in rebuilt.adjacency


# ----------------------------------------------------------------------
# 5. Interoperability — NetworkX
# ----------------------------------------------------------------------


def test_networkx_roundtrip_and_incompatibilities(monkeypatch):
    """NetworkX conversion preserves structure/attributes and rejects multigraphs or weight clash."""
    _install_fake_networkx(monkeypatch)
    import networkx as nx

    g = Graph(directed=True)
    g.add_edge("A", "B", weight=4)
    g.add_node("C")
    g.set_node_attribute("A", "kind", "hub")
    g.set_edge_attribute("A", "B", "relation", "feeds")

    nxg = to_networkx(g)
    assert nxg.is_directed() is True
    rebuilt = from_networkx(nxg)
    assert rebuilt.directed is True
    assert rebuilt.get_edge_weight("A", "B") == 4
    assert rebuilt.get_node_attribute("A", "kind") == "hub"
    assert rebuilt.get_edge_attribute("A", "B", "relation") == "feeds"
    assert "C" in rebuilt.adjacency

    # Conflict: edge attribute named 'weight'
    g_clash = Graph()
    g_clash.add_edge("A", "B", weight=2)
    g_clash.set_edge_attribute("A", "B", "weight", 99)
    with pytest.raises(ValueError, match="weight"):
        to_networkx(g_clash)

    # Parallel edges in MultiGraph are rejected
    mg = nx.MultiGraph()
    mg.add_edge("A", "B", weight=1)
    mg.add_edge("A", "B", weight=2)
    with pytest.raises(ValueError, match="Parallel edges"):
        from_networkx(mg)
