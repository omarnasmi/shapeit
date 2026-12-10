"""Conversions between ShapeIt, NetworkX, NumPy and PyTorch Geometric.

External dependencies are imported only by the functions that need them.
ShapeIt uses simple graphs: parallel edges cannot be represented without loss.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping
from numbers import Real

from pdl_graph.graph import Graph


def _check_graph(graph):
    if not isinstance(graph, Graph):
        raise TypeError("Expected a ShapeIt Graph object.")

def _edge_data(graph, source, target):
    return graph.edge_attributes.get((source, target), {}).copy()


def _node_data(graph, node):
    return graph.node_attributes.get(node, {}).copy()


def _is_valid_weight(weight):
    return isinstance(weight, Real) and not isinstance(weight, bool)


def _add_edge_checked(graph, source, target, weight, attributes=None):
    """Never silently overwrite a parallel or inconsistent PyG edge."""
    if not _is_valid_weight(weight):
        raise TypeError("The edge weight must be numeric and not boolean.")
    if attributes is None:
        attributes = {}
    if not isinstance(attributes, Mapping):
        raise TypeError("Edge attributes must be a dictionary.")
    if graph.has_edge(source, target):
        if graph.get_edge_weight(source, target) != weight:
            raise ValueError("Conflicting weights for the same edge.")
        if graph.edge_attributes.get((source, target), {}) != dict(attributes):
            raise ValueError("Conflicting attributes for the same edge.")
        return
    graph.add_edge(source, target, weight=weight)
    for key, value in attributes.items():
        graph.set_edge_attribute(source, target, key, value)


def _node_labels(labels, number):
    if number is None or isinstance(number, bool) or int(number) != number or number < 0:
        raise ValueError("A valid number of nodes is required.")
    if labels is None:
        labels = list(range(int(number)))
    else:
        labels = list(labels)
    if len(labels) != number:
        raise ValueError("Node labels do not match the number of nodes.")
    try:
        if len(set(labels)) != len(labels):
            raise ValueError("Node labels must be unique.")
    except TypeError as error:
        raise TypeError("Node labels must be hashable.") from error
    return labels


def _orientation(obj, directed):
    if directed is None:
        directed = getattr(obj, "directed", None)
    if not isinstance(directed, bool):
        raise ValueError("Graph orientation is missing; pass directed=True/False.")
    return directed


def _edge_index(store):
    import torch

    index = getattr(store, "edge_index", None)
    if index is None:
        return torch.empty((2, 0), dtype=torch.long)
    if (not isinstance(index, torch.Tensor) or index.ndim != 2
            or index.shape[0] != 2 or index.dtype != torch.long):
        raise ValueError("edge_index must be a LongTensor of shape [2, E].")
    return index


def _edge_weights(store, count):
    # Exact values are kept separately for round-trips made by ShapeIt.
    exact = getattr(store, "shapeit_weights", None)
    if exact is not None:
        if len(exact) != count:
            raise ValueError("Invalid number of original edge weights.")
        return exact
    weights = getattr(store, "edge_weight", None)
    if weights is None:
        return [1] * count
    if weights.ndim != 1 or weights.numel() != count:
        raise ValueError("edge_weight must be a vector with one value per edge.")
    return [value.item() for value in weights]


def _attributes(store, field, count):
    attributes = getattr(store, field, None)
    if attributes is None:
        return [{} for _ in range(count)]
    if len(attributes) != count or any(not isinstance(x, Mapping) for x in attributes):
        raise ValueError(f"{field} must contain one dictionary per item.")
    return [dict(x) for x in attributes]


def _graph_extras(graph):
    """Preserve ShapeIt-specific signs and types separately from user attributes."""
    return {
        "node_types": graph.node_types.copy(),
        "edge_types": {edge: graph.edge_types[edge] for edge in graph.edges()},
        "signs": {edge: graph.signs[edge] for edge in graph.edges()},
    }


def _restore_extras(graph, extras):
    """Restore the extra graph fields when an object originated in ShapeIt."""
    if not extras:
        return graph
    for node, kind in extras.get("node_types", {}).items():
        graph.set_node_type(node, kind)
    for (source, target), kind in extras.get("edge_types", {}).items():
        graph.set_edge_type(source, target, kind)
    for (source, target), sign in extras.get("signs", {}).items():
        graph.set_edge_sign(source, target, sign)
    return graph


# ---------------------------------------------------------------------------
# NetworkX
# ---------------------------------------------------------------------------

def to_networkx(graph: Graph):
    """Convert ShapeIt into NetworkX Graph/DiGraph, including attributes."""
    _check_graph(graph)
    import networkx as nx

    result = nx.DiGraph() if graph.directed else nx.Graph()
    result.graph["shapeit_extras"] = _graph_extras(graph)
    for node in graph.adjacency:
        result.add_node(node, **_node_data(graph, node))
    for source, target in graph.edges():
        attributes = _edge_data(graph, source, target)
        if "weight" in attributes:
            raise ValueError("The 'weight' edge attribute conflicts with ShapeIt weights.")
        attributes["weight"] = graph.get_edge_weight(source, target)
        result.add_edge(source, target, **attributes)
    return result


def from_networkx(nx_graph):
    """Convert NetworkX Graph/DiGraph, or MultiGraph without parallel edges."""
    import networkx as nx

    if not isinstance(nx_graph, (nx.Graph, nx.DiGraph, nx.MultiGraph, nx.MultiDiGraph)):
        raise TypeError("Expected a NetworkX graph.")
    graph = Graph(directed=nx_graph.is_directed())
    for node, attributes in nx_graph.nodes(data=True):
        graph.add_node(node)
        for key, value in attributes.items():
            graph.set_node_attribute(node, key, value)
    for source, target, attributes in nx_graph.edges(data=True):
        if graph.has_edge(source, target):
            raise ValueError("Parallel edges cannot be represented in ShapeIt.")
        weight = attributes.get("weight", 1)
        _add_edge_checked(graph, source, target, weight,
                          {k: v for k, v in attributes.items() if k != "weight"})
    return _restore_extras(graph, nx_graph.graph.get("shapeit_extras"))


# ---------------------------------------------------------------------------
# NumPy
# ---------------------------------------------------------------------------

def to_numpy(graph: Graph, return_mask=False, return_metadata=False):
    """Return (nodes, weights[, presence mask][, attributes metadata]).

    Use return_mask=True when zero-weight edges must survive round-trips.
    """
    _check_graph(graph)
    import numpy as np

    nodes = list(graph.adjacency)
    index = {node: i for i, node in enumerate(nodes)}
    matrix = np.zeros((len(nodes), len(nodes)), dtype=np.float64)
    mask = np.zeros((len(nodes), len(nodes)), dtype=bool)
    for source, target in graph.edges():
        weight = graph.get_edge_weight(source, target)
        matrix[index[source], index[target]] = weight
        mask[index[source], index[target]] = True
        if not graph.directed:
            matrix[index[target], index[source]] = weight
            mask[index[target], index[source]] = True

    result = [nodes, matrix]
    if return_mask:
        result.append(mask)
    if return_metadata:
        result.append({
            "directed": graph.directed,
            "shapeit_extras": _graph_extras(graph),
            "node_attributes": {n: _node_data(graph, n) for n in nodes},
            "edge_attributes": {(s, t): _edge_data(graph, s, t)
                                for s, t in graph.edges()},
        })
    return tuple(result)


def from_numpy(nodes, matrix, directed=False, edge_mask=None, metadata=None):
    """Rebuild a ShapeIt graph from a weighted adjacency matrix."""
    import numpy as np

    nodes = list(nodes)
    _node_labels(nodes, len(nodes))
    matrix = np.asarray(matrix)
    if matrix.ndim != 2 or matrix.shape != (len(nodes), len(nodes)):
        raise ValueError("The matrix must be square and match the nodes.")
    if matrix.dtype.kind not in "iuf":
        raise TypeError("The matrix must contain real numbers.")
    if metadata is not None:
        if not isinstance(metadata, Mapping):
            raise TypeError("Metadata must be a dictionary.")
        if "directed" in metadata:
            if directed is not False and directed != metadata["directed"]:
                raise ValueError("Conflicting graph orientation.")
            directed = metadata["directed"]
    if not isinstance(directed, bool):
        raise ValueError("Graph orientation must be a boolean.")
    if edge_mask is not None:
        mask = np.asarray(edge_mask)
        if mask.shape != matrix.shape or mask.dtype.kind != "b":
            raise ValueError("The edge mask must be a boolean matrix of matching shape.")
    else:
        mask = matrix != 0
    if not directed:
        if not np.array_equal(mask, mask.T):
            raise ValueError("An undirected graph requires a symmetric mask.")
        if not np.array_equal(matrix[mask], matrix.T[mask]):
            raise ValueError("An undirected graph requires symmetric edge weights.")

    graph = Graph(directed=directed)
    for node in nodes:
        graph.add_node(node)
    for i, source in enumerate(nodes):
        for j, target in enumerate(nodes):
            if mask[i, j] and (directed or i <= j):
                _add_edge_checked(graph, source, target, matrix[i, j].item())

    if metadata is not None:
        for node, attributes in metadata.get("node_attributes", {}).items():
            if node not in graph.adjacency or not isinstance(attributes, Mapping):
                raise ValueError("Invalid node metadata.")
            for key, value in attributes.items():
                graph.set_node_attribute(node, key, value)
        for edge, attributes in metadata.get("edge_attributes", {}).items():
            if not isinstance(edge, tuple) or len(edge) != 2:
                raise ValueError("Invalid edge metadata key.")
            source, target = edge
            if not graph.has_edge(source, target) or not isinstance(attributes, Mapping):
                raise ValueError("Invalid edge metadata.")
            for key, value in attributes.items():
                graph.set_edge_attribute(source, target, key, value)
    return _restore_extras(graph, metadata.get("shapeit_extras") if metadata else None)


# ---------------------------------------------------------------------------
# PyTorch Geometric Data (homogeneous)
# ---------------------------------------------------------------------------

def to_pyg_data(graph: Graph):
    """Convert to Data; arbitrary Python attributes are metadata, not tensors."""
    _check_graph(graph)
    import torch
    from torch_geometric.data import Data

    nodes = list(graph.adjacency)
    index = {node: i for i, node in enumerate(nodes)}
    edges, weights, attributes = [], [], []
    for source, target in graph.edges():
        directions = [(source, target)]
        if not graph.directed and source != target:
            directions.append((target, source))
        for u, v in directions:
            edges.append((index[u], index[v]))
            weights.append(graph.get_edge_weight(u, v))
            attributes.append(_edge_data(graph, u, v))

    edge_index = (torch.tensor(edges, dtype=torch.long).T.contiguous()
                  if edges else torch.empty((2, 0), dtype=torch.long))
    data = Data(edge_index=edge_index,
                edge_weight=torch.tensor(weights, dtype=torch.float64),
                num_nodes=len(nodes))
    data.node_labels = nodes
    data.directed = graph.directed
    data.node_attributes = [_node_data(graph, n) for n in nodes]
    data.edge_attributes = attributes
    data.shapeit_weights = weights.copy()  # exact Python numbers (e.g. large ints)
    data.shapeit_extras = _graph_extras(graph)
    return data


def from_pyg_data(data, directed=None):
    """Convert standard Data; specify directed if not recorded on Data."""
    from torch_geometric.data import Data

    if not isinstance(data, Data):
        raise TypeError("Expected a PyTorch Geometric Data object.")
    nodes = _node_labels(getattr(data, "node_labels", None), data.num_nodes)
    directed = _orientation(data, directed)
    graph = Graph(directed=directed)
    node_attributes = _attributes(data, "node_attributes", len(nodes))
    for node, attributes in zip(nodes, node_attributes):
        graph.add_node(node)
        for key, value in attributes.items():
            graph.set_node_attribute(node, key, value)

    edge_index = _edge_index(data)
    weights = _edge_weights(data, edge_index.shape[1])
    edge_attributes = _attributes(data, "edge_attributes", edge_index.shape[1])
    for i in range(edge_index.shape[1]):
        u, v = int(edge_index[0, i]), int(edge_index[1, i])
        if not (0 <= u < len(nodes) and 0 <= v < len(nodes)):
            raise ValueError("Invalid node index in edge_index.")
        _add_edge_checked(graph, nodes[u], nodes[v], weights[i], edge_attributes[i])
    return _restore_extras(graph, getattr(data, "shapeit_extras", None))


# ---------------------------------------------------------------------------
# PyTorch Geometric HeteroData (heterogeneous)
# ---------------------------------------------------------------------------

def to_heterodata(graph: Graph):
    """Convert to HeteroData, using node 'type' and edge 'relation'."""
    _check_graph(graph)
    import torch
    from torch_geometric.data import HeteroData

    data = HeteroData()
    data.directed = graph.directed
    data.shapeit_extras = _graph_extras(graph)
    groups = defaultdict(list)
    for node in graph.adjacency:
        attrs = _node_data(graph, node)
        node_type = attrs.get("type", graph.node_types.get(node, "node"))
        if not isinstance(node_type, str) or not node_type:
            raise ValueError("Node type must be a nonempty string.")
        groups[node_type].append(node)

    indices = {}
    for node_type, nodes in groups.items():
        store = data[node_type]
        store.num_nodes = len(nodes)
        store.node_labels = nodes.copy()
        store.node_attributes = [_node_data(graph, n) for n in nodes]
        store.shapeit_type_present = ["type" in graph.node_attributes.get(n, {})
                                      for n in nodes]
        for i, node in enumerate(nodes):
            indices[node] = (node_type, i)

    edge_groups = defaultdict(list)
    weight_groups = defaultdict(list)
    attribute_groups = defaultdict(list)
    relation_presence = defaultdict(list)
    for source, target in graph.edges():
        attributes = _edge_data(graph, source, target)
        relation = attributes.get("relation", graph.edge_types.get((source, target), "connects"))
        if not isinstance(relation, str) or not relation:
            raise ValueError("Edge relation must be a nonempty string.")
        directions = [(source, target)]
        if not graph.directed and source != target:
            directions.append((target, source))
        for u, v in directions:
            source_type, source_index = indices[u]
            target_type, target_index = indices[v]
            kind = (source_type, relation, target_type)
            edge_groups[kind].append([source_index, target_index])
            weight_groups[kind].append(graph.get_edge_weight(u, v))
            attribute_groups[kind].append(_edge_data(graph, u, v))
            relation_presence[kind].append("relation" in attributes)

    for kind, edges in edge_groups.items():
        store = data[kind]
        store.edge_index = torch.tensor(edges, dtype=torch.long).T.contiguous()
        store.edge_weight = torch.tensor(weight_groups[kind], dtype=torch.float64)
        store.edge_attributes = attribute_groups[kind]
        store.shapeit_weights = weight_groups[kind].copy()
        store.shapeit_relation_present = relation_presence[kind]
    return data


def from_heterodata(data, directed=None):
    """Convert HeteroData to ShapeIt; reject incompatible parallel edges."""
    from torch_geometric.data import HeteroData

    if not isinstance(data, HeteroData):
        raise TypeError("Expected a PyTorch Geometric HeteroData object.")
    directed = _orientation(data, directed)
    graph = Graph(directed=directed)
    labels = {}
    for node_type in data.node_types:
        store = data[node_type]
        count = store.num_nodes
        raw_labels = getattr(store, "node_labels", None)
        # External HeteroData often uses local indices 0, 1, ... per type.
        # Prefix generated labels with the node type to avoid collisions.
        if raw_labels is None:
            raw_labels = [(node_type, i) for i in range(count)]
        nodes = _node_labels(raw_labels, count)
        attributes = _attributes(store, "node_attributes", len(nodes))
        presence = getattr(store, "shapeit_type_present", None)
        if presence is not None and len(presence) != len(nodes):
            raise ValueError("Invalid node type metadata.")
        for i, (node, attrs) in enumerate(zip(nodes, attributes)):
            if node in graph.adjacency:
                raise ValueError("Duplicate node labels across node types.")
            if "type" in attrs and attrs["type"] != node_type:
                raise ValueError("Node type does not match its HeteroData store.")
            graph.add_node(node, node_type=node_type)
            if presence is None or presence[i]:
                graph.set_node_attribute(node, "type", node_type)
            for key, value in attrs.items():
                if key != "type":
                    graph.set_node_attribute(node, key, value)
            labels[(node_type, i)] = node

    for kind in data.edge_types:
        source_type, relation, target_type = kind
        store = data[kind]
        edge_index = _edge_index(store)
        count = edge_index.shape[1]
        weights = _edge_weights(store, count)
        attributes = _attributes(store, "edge_attributes", count)
        presence = getattr(store, "shapeit_relation_present", None)
        if presence is not None and len(presence) != count:
            raise ValueError("Invalid relation metadata.")
        for i in range(count):
            u, v = int(edge_index[0, i]), int(edge_index[1, i])
            if (source_type, u) not in labels or (target_type, v) not in labels:
                raise ValueError("Invalid node index in heterogenous edge_index.")
            attrs = attributes[i]
            if "relation" in attrs and attrs["relation"] != relation:
                raise ValueError("Relation does not match its HeteroData store.")
            if presence is None or presence[i]:
                attrs["relation"] = relation
            source, target = labels[(source_type, u)], labels[(target_type, v)]
            _add_edge_checked(graph, source, target, weights[i], attrs)
            graph.set_edge_type(source, target, relation)
    return _restore_extras(graph, getattr(data, "shapeit_extras", None))
