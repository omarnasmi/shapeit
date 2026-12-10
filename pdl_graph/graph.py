"""Core graph data structure for :mod:`pdl_graph`.

This module exposes the :class:`Graph` class.

The graph implementation supports:
- directed and undirected graphs;
- weighted edges;
- signed edges;
- heterogeneous node and edge types;
- BFS and DFS;
- random walks;
- shortest paths with Bellman-Ford;
- graph coloring;
- connected components.
"""

from __future__ import annotations

import random
from collections import deque


class Graph:
    """Adjacency-list graph implementation."""

    def __init__(self, directed: bool = False) -> None:
        """Initialise an empty graph."""
        self.directed = directed

        self.adjacency: dict[
            object,
            list[object],
        ] = {}

        self.weights: dict[
            tuple[object, object],
            int | float,
        ] = {}

        self.signs: dict[
            tuple[object, object],
            str,
        ] = {}

        self.node_types: dict[
            object,
            str,
        ] = {}

        self.edge_types: dict[
            tuple[object, object],
            str,
        ] = {}

        self.node_attributes: dict[
            object,
            dict[str, object],
        ] = {}

        self.edge_attributes: dict[
            tuple[object, object],
            dict[str, object],
        ] = {}

    # =========================================================
    # NODE OPERATIONS
    # =========================================================

    def add_node(
        self,
        node: object,
        node_type: str = "default",
    ) -> None:
        """Add a node if it does not already exist."""
        self._validate_type(
            node_type,
            "node type",
        )

        if node not in self.adjacency:
            self.adjacency[node] = []
            self.node_types[node] = node_type

    def remove_node(
        self,
        node: object,
    ) -> None:
        """Remove a node and all information associated with it."""
        if node not in self.adjacency:
            return

        del self.adjacency[node]
        self.node_types.pop(
            node,
            None,
        )

        self.node_attributes.pop(
            node,
            None,
        )

        for neighbors in self.adjacency.values():
            if node in neighbors:
                neighbors.remove(node)

        weights_to_remove = [
            edge
            for edge in self.weights
            if node in edge
        ]

        for edge in weights_to_remove:
            del self.weights[edge]

        signs_to_remove = [
            edge
            for edge in self.signs
            if node in edge
        ]

        for edge in signs_to_remove:
            del self.signs[edge]

        types_to_remove = [
            edge
            for edge in self.edge_types
            if node in edge
        ]

        for edge in types_to_remove:
            del self.edge_types[edge]

        attrs_to_remove = [
            edge
            for edge in self.edge_attributes
            if node in edge
        ]

        for edge in attrs_to_remove:
            del self.edge_attributes[edge]

    def get_node_type(
        self,
        node: object,
    ) -> str:
        """Return the type of a node."""
        if node not in self.adjacency:
            raise ValueError(
                f"The node {node!r} does not exist."
            )

        return self.node_types[node]

    def set_node_type(
        self,
        node: object,
        node_type: str,
    ) -> None:
        """Change the type of an existing node."""
        if node not in self.adjacency:
            raise ValueError(
                f"The node {node!r} does not exist."
            )

        self._validate_type(
            node_type,
            "node type",
        )

        self.node_types[node] = node_type
        if "type" in self.node_attributes.get(node, {}):
            self.node_attributes[node]["type"] = node_type

    def nodes_by_type(
        self,
        node_type: str,
    ) -> list[object]:
        """Return nodes having a given type."""
        self._validate_type(
            node_type,
            "node type",
        )

        return [
            node
            for node, current_type
            in self.node_types.items()
            if current_type == node_type
        ]

    def set_node_attribute(
        self,
        node: object,
        key: str,
        value: object,
    ) -> None:
        """Add or update an attribute of an existing node."""
        if node not in self.adjacency:
            raise ValueError("The node does not exist.")

        if key == "type":
            self.set_node_type(node, value)

        if node not in self.node_attributes:
            self.node_attributes[node] = {}

        self.node_attributes[node][key] = value

    def get_node_attribute(
        self,
        node: object,
        key: str,
    ) -> object:
        """Return an attribute of an existing node."""
        if node not in self.adjacency:
            raise ValueError("The node does not exist.")

        if key not in self.node_attributes.get(node, {}):
            raise ValueError("The attribute does not exist.")

        return self.node_attributes[node][key]

    def remove_node_attribute(
        self,
        node: object,
        key: str,
    ) -> None:
        """Remove an attribute from an existing node."""
        if node not in self.adjacency:
            raise ValueError("The node does not exist.")

        if key not in self.node_attributes.get(node, {}):
            raise ValueError("The attribute does not exist.")

        del self.node_attributes[node][key]

    # =========================================================
    # EDGE OPERATIONS
    # =========================================================

    def add_edge(
        self,
        source: object,
        target: object,
        weight: int | float = 1,
        sign: str = "+",
        edge_type: str = "default",
    ) -> None:
        """Add an edge between two nodes.

        Nodes are automatically created if necessary.
        """
        if (
            not isinstance(
                weight,
                (int, float),
            )
            or isinstance(
                weight,
                bool,
            )
        ):
            raise TypeError(
                "The edge weight must be numeric."
            )

        if sign not in {"+", "-"}:
            raise ValueError(
                "The edge sign must be '+' or '-'."
            )

        self._validate_type(
            edge_type,
            "edge type",
        )

        if source not in self.adjacency:
            self.add_node(source)

        if target not in self.adjacency:
            self.add_node(target)

        if target not in self.adjacency[source]:
            self.adjacency[source].append(
                target
            )

        self.weights[
            (source, target)
        ] = weight

        self.signs[
            (source, target)
        ] = sign

        self.edge_types[
            (source, target)
        ] = edge_type

        if not self.directed:
            if source not in self.adjacency[target]:
                self.adjacency[target].append(
                    source
                )

            self.weights[
                (target, source)
            ] = weight

            self.signs[
                (target, source)
            ] = sign

            self.edge_types[
                (target, source)
            ] = edge_type

    def remove_edge(
        self,
        source: object,
        target: object,
    ) -> None:
        """Remove an edge and its metadata."""
        if (
            source in self.adjacency
            and target in self.adjacency[source]
        ):
            self.adjacency[source].remove(
                target
            )

        self.weights.pop(
            (source, target),
            None,
        )

        self.signs.pop(
            (source, target),
            None,
        )

        self.edge_types.pop(
            (source, target),
            None,
        )
        self.edge_attributes.pop(
            (source, target),
            None,
        )

        if not self.directed:
            if (
                target in self.adjacency
                and source in self.adjacency[target]
            ):
                self.adjacency[target].remove(
                    source
                )

            self.weights.pop(
                (target, source),
                None,
            )

            self.signs.pop(
                (target, source),
                None,
            )

            self.edge_types.pop(
                (target, source),
                None,
            )
            self.edge_attributes.pop(
                (target, source),
                None,
            )

    # =========================================================
    # EDGE QUERIES
    # =========================================================

    def edges(
        self,
    ) -> list[
        tuple[object, object]
    ]:
        """Return the graph edges.

        Undirected edges are returned once.
        """
        result: list[
            tuple[object, object]
        ] = []

        seen: set[frozenset] = set()

        for source, neighbors in (
            self.adjacency.items()
        ):
            for target in neighbors:
                if self.directed:
                    result.append(
                        (source, target)
                    )

                else:
                    edge = frozenset(
                        (source, target)
                    )

                    if edge not in seen:
                        seen.add(edge)

                        result.append(
                            (source, target)
                        )

        return result

    def has_edge(
        self,
        source: object,
        target: object,
    ) -> bool:
        """Return True when an edge exists."""
        return target in self.adjacency.get(
            source,
            [],
        )

    def get_edge_weight(
        self,
        source: object,
        target: object,
    ) -> int | float:
        """Return an edge weight."""
        self._check_edge(
            source,
            target,
        )

        return self.weights[
            (source, target)
        ]

    def get_edge_sign(
        self,
        source: object,
        target: object,
    ) -> str:
        """Return an edge sign."""
        self._check_edge(
            source,
            target,
        )

        return self.signs[
            (source, target)
        ]

    def set_edge_sign(
        self,
        source: object,
        target: object,
        sign: str,
    ) -> None:
        """Change the sign of an existing edge."""
        if sign not in {"+", "-"}:
            raise ValueError(
                "The edge sign must be '+' or '-'."
            )

        self._check_edge(
            source,
            target,
        )

        self.signs[
            (source, target)
        ] = sign

        if not self.directed:
            self.signs[
                (target, source)
            ] = sign

    def get_edge_type(
        self,
        source: object,
        target: object,
    ) -> str:
        """Return the type of an edge."""
        self._check_edge(
            source,
            target,
        )

        return self.edge_types[
            (source, target)
        ]

    def set_edge_type(
        self,
        source: object,
        target: object,
        edge_type: str,
    ) -> None:
        """Change the type of an existing edge."""
        self._validate_type(
            edge_type,
            "edge type",
        )

        self._check_edge(
            source,
            target,
        )

        self.edge_types[
            (source, target)
        ] = edge_type
        if "relation" in self.edge_attributes.get((source, target), {}):
            self.edge_attributes[(source, target)]["relation"] = edge_type

        if not self.directed:
            self.edge_types[
                (target, source)
            ] = edge_type
            if "relation" in self.edge_attributes.get((target, source), {}):
                self.edge_attributes[(target, source)]["relation"] = edge_type

    def edges_by_type(
        self,
        edge_type: str,
    ) -> list[
        tuple[object, object]
    ]:
        """Return edges having a given type."""
        self._validate_type(
            edge_type,
            "edge type",
        )

        return [
            (source, target)
            for source, target in self.edges()
            if self.get_edge_type(
                source,
                target,
            ) == edge_type
        ]

    def set_edge_attribute(
        self,
        source: object,
        target: object,
        key: str,
        value: object,
    ) -> None:
        """Add or update an attribute of an existing edge."""
        self._check_edge(source, target)

        if key == "relation":
            self.set_edge_type(source, target, value)

        if (source, target) not in self.edge_attributes:
            self.edge_attributes[(source, target)] = {}

        self.edge_attributes[(source, target)][key] = value

        if not self.directed:
            self.edge_attributes[(target, source)] = (
                self.edge_attributes[(source, target)]
            )

    def get_edge_attribute(
        self,
        source: object,
        target: object,
        key: str,
    ) -> object:
        """Return an attribute of an existing edge."""
        self._check_edge(source, target)

        if key not in self.edge_attributes.get((source, target), {}):
            raise ValueError("The attribute does not exist.")

        return self.edge_attributes[(source, target)][key]

    def remove_edge_attribute(
        self,
        source: object,
        target: object,
        key: str,
    ) -> None:
        """Remove an attribute from an existing edge."""
        self._check_edge(source, target)

        if key not in self.edge_attributes.get((source, target), {}):
            raise ValueError("The attribute does not exist.")

        del self.edge_attributes[(source, target)][key]

    # =========================================================
    # GENERAL GRAPH QUERIES
    # =========================================================

    def neighbors(
        self,
        node: object,
    ) -> list[object]:
        """Return direct neighbours of a node."""
        return self.adjacency.get(
            node,
            [],
        )

    def degree(
        self,
        node: object,
        mode: str = "out",
    ) -> int:
        """Return the degree of a node."""
        if node not in self.adjacency:
            return 0

        if not self.directed:
            result = len(
                self.adjacency[node]
            )

            if node in self.adjacency[node]:
                result += 1

            return result

        out_degree = len(
            self.adjacency[node]
        )

        in_degree = sum(
            1
            for neighbors
            in self.adjacency.values()
            if node in neighbors
        )

        if mode == "out":
            return out_degree

        if mode == "in":
            return in_degree

        if mode == "total":
            return (
                in_degree
                + out_degree
            )

        raise ValueError(
            "mode must be 'in', 'out' or 'total'"
        )

    def density(
        self,
    ) -> float:
        """Return graph density.

        Self-loops are ignored.
        """
        n = len(
            self.adjacency
        )

        if n < 2:
            return 0.0

        m = sum(
            1
            for source, target in self.edges()
            if source != target
        )

        if self.directed:
            return (
                m
                / (
                    n
                    * (n - 1)
                )
            )

        return (
            2
            * m
            / (
                n
                * (n - 1)
            )
        )

    # =========================================================
    # CONNECTED COMPONENTS
    # =========================================================

    def connected_components(
        self,
    ) -> list[set]:
        """Return connected components.

        Directed graphs use weak connectivity.
        """
        visited = set()
        components = []

        connections = {
            node: set()
            for node in self.adjacency
        }

        for source, neighbors in (
            self.adjacency.items()
        ):
            for target in neighbors:
                connections[
                    source
                ].add(target)

                connections[
                    target
                ].add(source)

        for node in self.adjacency:
            if node in visited:
                continue

            component = set()
            stack = [node]

            visited.add(node)

            while stack:
                current = stack.pop()

                component.add(
                    current
                )

                for neighbor in (
                    connections[current]
                ):
                    if neighbor not in visited:
                        visited.add(
                            neighbor
                        )

                        stack.append(
                            neighbor
                        )

            components.append(
                component
            )

        return components

    def strongly_connected_components(
        self,
    ) -> list[set]:
        """Return strongly connected components.

        Kosaraju's algorithm is used for directed graphs.
        """
        if not self.directed:
            return self.connected_components()

        visited = set()
        order = []

        for start in self.adjacency:
            if start in visited:
                continue

            visited.add(start)

            stack = [
                (
                    start,
                    iter(
                        self.adjacency[start]
                    ),
                )
            ]

            while stack:
                node, neighbors = stack[-1]

                neighbor = next(
                    neighbors,
                    None,
                )

                if neighbor is None:
                    order.append(
                        node
                    )

                    stack.pop()

                elif neighbor not in visited:
                    visited.add(
                        neighbor
                    )

                    stack.append(
                        (
                            neighbor,
                            iter(
                                self.adjacency[
                                    neighbor
                                ]
                            ),
                        )
                    )

        reversed_graph = {
            node: []
            for node in self.adjacency
        }

        for source, neighbors in (
            self.adjacency.items()
        ):
            for target in neighbors:
                reversed_graph[
                    target
                ].append(
                    source
                )

        visited.clear()
        components = []

        for start in reversed(
            order
        ):
            if start in visited:
                continue

            component = set()
            stack = [start]

            visited.add(start)

            while stack:
                node = stack.pop()

                component.add(
                    node
                )

                for neighbor in (
                    reversed_graph[node]
                ):
                    if neighbor not in visited:
                        visited.add(
                            neighbor
                        )

                        stack.append(
                            neighbor
                        )

            components.append(
                component
            )

        return components

    # =========================================================
    # MATRIX
    # =========================================================

    def adjacency_matrix(
        self,
    ) -> tuple[
        list[object],
        list[list[int]],
    ]:
        """Return an adjacency matrix."""
        nodes = list(
            self.adjacency.keys()
        )

        matrix = []

        for source in nodes:
            row = []

            for target in nodes:
                if target in self.adjacency[source]:
                    row.append(1)
                else:
                    row.append(0)

            matrix.append(
                row
            )

        return (
            nodes,
            matrix,
        )

    # =========================================================
    # BFS / DFS / RANDOM WALK
    # =========================================================

    def bfs(
        self,
        start: object,
    ) -> list[object]:
        """Perform breadth-first search."""
        if start not in self.adjacency:
            raise ValueError(
                "The starting node does not exist."
            )

        visited = {
            start
        }

        path = []

        queue = deque(
            [start]
        )

        while queue:
            current = (
                queue.popleft()
            )

            path.append(
                current
            )

            for neighbor in (
                self.neighbors(
                    current
                )
            ):
                if neighbor not in visited:
                    visited.add(
                        neighbor
                    )

                    queue.append(
                        neighbor
                    )

        return path

    def dfs(
        self,
        start: object,
    ) -> list[object]:
        """Perform depth-first search."""
        if start not in self.adjacency:
            raise ValueError(
                "The starting node does not exist."
            )

        visited = set()
        path = []

        stack = [
            start
        ]

        while stack:
            current = stack.pop()

            if current in visited:
                continue

            visited.add(
                current
            )

            path.append(
                current
            )

            for neighbor in reversed(
                self.neighbors(
                    current
                )
            ):
                if neighbor not in visited:
                    stack.append(
                        neighbor
                    )

        return path

    def random_walk(
        self,
        start: object,
        steps: int,
        seed=None,
    ) -> list[object]:
        """Perform a random walk."""
        if (
            not isinstance(
                steps,
                int,
            )
            or isinstance(
                steps,
                bool,
            )
            or steps < 0
        ):
            raise ValueError(
                "The number of steps must be "
                "a non-negative integer."
            )

        if start not in self.adjacency:
            raise ValueError(
                "The starting node does not exist."
            )

        rng = random.Random(
            seed
        )

        current = start

        path = [
            current
        ]

        for _ in range(
            steps
        ):
            current_neighbors = (
                self.neighbors(
                    current
                )
            )

            if not current_neighbors:
                break

            current = rng.choice(
                current_neighbors
            )

            path.append(
                current
            )

        return path

    # =========================================================
    # SHORTEST PATH - BELLMAN-FORD
    # =========================================================

    def shortest_path(
        self,
        start: object,
        end: object,
    ) -> tuple[
        list[object],
        int | float,
    ]:
        """Find a shortest path using Bellman-Ford.

        Positive and negative weights are supported.

        Raises:
            ValueError: If a node does not exist.
            ValueError: If no path exists.
            ValueError: If a reachable negative-weight cycle exists.
        """
        if start not in self.adjacency:
            raise ValueError(
                "The starting node does not exist."
            )

        if end not in self.adjacency:
            raise ValueError(
                "The destination node does not exist."
            )

        if start == end:
            return (
                [start],
                0,
            )

        distances = {
            node: float("inf")
            for node in self.adjacency
        }

        previous = {
            node: None
            for node in self.adjacency
        }

        distances[
            start
        ] = 0

        weighted_edges = [
            (
                source,
                target,
                weight,
            )
            for (
                source,
                target,
            ), weight
            in self.weights.items()
        ]

        # Relax edges |V| - 1 times.
        for _ in range(
            len(
                self.adjacency
            ) - 1
        ):
            changed = False

            for (
                source,
                target,
                weight,
            ) in weighted_edges:

                if (
                    distances[source]
                    == float("inf")
                ):
                    continue

                new_distance = (
                    distances[source]
                    + weight
                )

                if (
                    new_distance
                    < distances[target]
                ):
                    distances[
                        target
                    ] = new_distance

                    previous[
                        target
                    ] = source

                    changed = True

            if not changed:
                break

        # Detect reachable negative-weight cycles.
        for (
            source,
            target,
            weight,
        ) in weighted_edges:

            if (
                distances[source]
                == float("inf")
            ):
                continue

            if (
                distances[source]
                + weight
                < distances[target]
            ):
                raise ValueError(
                    "A negative-weight cycle is reachable "
                    "from the starting node."
                )

        if (
            distances[end]
            == float("inf")
        ):
            raise ValueError(
                f"No path exists between "
                f"{start!r} and {end!r}."
            )

        path = []
        current = end

        while current is not None:
            path.append(
                current
            )

            current = previous[
                current
            ]

        path.reverse()

        return (
            path,
            distances[end],
        )

    # =========================================================
    # GRAPH COLORING
    # =========================================================

    def graph_coloring(
        self,
    ) -> dict[
        object,
        int,
    ]:
        """Color the graph using a greedy coloring algorithm.

        Adjacent nodes are assigned different non-negative
        integer colors.

        Directed edges are treated as undirected relationships
        for coloring.
        """
        if not self.adjacency:
            return {}

        connections = {
            node: set()
            for node in self.adjacency
        }

        for source, neighbors in (
            self.adjacency.items()
        ):
            for target in neighbors:

                if source == target:
                    raise ValueError(
                        "Graph coloring is not possible "
                        "with self-loops."
                    )

                connections[
                    source
                ].add(target)

                connections[
                    target
                ].add(source)

        colors: dict[
            object,
            int,
        ] = {}

        for node in self.adjacency:
            used_colors = {
                colors[neighbor]
                for neighbor
                in connections[node]
                if neighbor in colors
            }

            color = 0

            while color in used_colors:
                color += 1

            colors[
                node
            ] = color

        return colors

    # =========================================================
    # INTERNAL HELPERS
    # =========================================================

    def _check_edge(
        self,
        source: object,
        target: object,
    ) -> None:
        """Check that an edge exists."""
        if not self.has_edge(
            source,
            target,
        ):
            raise ValueError(
                f"The edge ({source!r}, {target!r}) "
                "does not exist."
            )

    @staticmethod
    def _validate_type(
        value: str,
        name: str,
    ) -> None:
        """Validate node and edge type labels."""
        if not isinstance(
            value,
            str,
        ):
            raise TypeError(
                f"The {name} must be a string."
            )

        if not value.strip():
            raise ValueError(
                f"The {name} cannot be empty."
            )

    # =========================================================
    # REPRESENTATION
    # =========================================================

    def __str__(
        self,
    ) -> str:
        """Return adjacency list representation."""
        return str(
            self.adjacency
        )