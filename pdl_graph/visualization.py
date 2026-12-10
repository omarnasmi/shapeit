"""Matplotlib visualisations for :mod:`pdl_graph`.

This module provides helpers to render :class:`~pdl_graph.Graph` instances
as 2-D plots using `Matplotlib <https://matplotlib.org/>`_.

The primary entry point is :func:`draw_graph`.  A public alias
:data:`visualize_graph` is also exported for backwards compatibility.

Typical usage
-------------
>>> from pdl_graph import Graph, draw_graph
>>> g = Graph()
>>> g.add_edge("A", "B")
>>> g.add_edge("B", "C")
>>> fig, ax = draw_graph(g)          # uses automatic circular layout
>>> fig.savefig("my_graph.png")      # persist the figure

Custom node positions
---------------------
Pass an explicit *positions* mapping to override the default circular
layout::

    >>> positions = {"A": (0, 0), "B": (1, 0), "C": (0.5, 1)}
    >>> fig, ax = draw_graph(g, positions=positions)
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping

import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.colors import to_rgb
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, FancyArrowPatch

_NODE_TYPE_PALETTE = (
    "tab:blue",
    "tab:orange",
    "tab:green",
    "tab:purple",
    "tab:brown",
    "tab:pink",
    "tab:cyan",
    "tab:olive",
)
_EDGE_TYPE_PALETTE = (
    "#2563eb",
    "#9333ea",
    "#0d9488",
    "#d97706",
    "#db2777",
    "#0891b2",
    "#475569",
)
_SIGN_STYLES = {
    "+": {
        "color": "#16a34a",
        "linestyle": "-",
        "text_color": "#166534",
        "edgecolor": "#86efac",
        "label": "+ (positif)",
    },
    "-": {
        "color": "#dc2626",
        "linestyle": "--",
        "text_color": "#991b1b",
        "edgecolor": "#fca5a5",
        "label": "- (négatif)",
    },
}


def _circular_positions(nodes: list[object]) -> dict[object, tuple[float, float]]:
    """Compute deterministic node positions arranged on a unit circle.

    Nodes are placed at equal angular intervals starting at angle 0
    (i.e. the rightmost point of the circle) and going counter-clockwise.
    The arrangement is fully deterministic: given the same list of nodes
    in the same order the output is always identical.

    Args:
        nodes: Ordered list of node identifiers for which positions should
            be computed.

    Returns:
        A dictionary mapping each node identifier to an ``(x, y)`` tuple
        of floating-point coordinates on the unit circle.
        Returns an empty dict when *nodes* is empty.

    Example:
        >>> import math
        >>> positions = _circular_positions(["A", "B"])
        >>> positions["A"]          # angle 0
        (1.0, 0.0)
        >>> round(positions["B"][0], 10)  # angle π  ≈ (−1, 0)
        -1.0
    """
    if not nodes:
        return {}

    angle_step = 2 * math.pi / len(nodes)
    return {
        node: (math.cos(index * angle_step), math.sin(index * angle_step))
        for index, node in enumerate(nodes)
    }


def _spring_positions(
    nodes: list[object],
    edges: list[tuple[object, object]],
    iterations: int = 200,
) -> dict[object, tuple[float, float]]:
    """Deterministic force-directed (Fruchterman-Reingold) layout.

    Nodes start on a circle, repel each other and are attracted along
    edges, which limits overlaps. Isolated nodes are pushed apart by the
    repulsion. The result is normalised into ``[-1, 1]``.
    """
    n = len(nodes)
    if n == 0:
        return {}
    if n == 1:
        return {nodes[0]: (0.0, 0.0)}

    pos = _circular_positions(nodes)
    xs = [pos[v][0] for v in nodes]
    ys = [pos[v][1] for v in nodes]
    index = {v: i for i, v in enumerate(nodes)}
    pairs = {
        (min(index[a], index[b]), max(index[a], index[b]))
        for a, b in edges
        if a != b
    }
    k = math.sqrt(4.0 / n)
    temperature = 0.5
    cooling = temperature / (iterations + 1)
    for _ in range(iterations):
        dx = [0.0] * n
        dy = [0.0] * n
        for i in range(n):
            for j in range(i + 1, n):
                vx, vy = xs[i] - xs[j], ys[i] - ys[j]
                dist = max(math.hypot(vx, vy), 1e-6)
                force = k * k / dist
                fx, fy = vx / dist * force, vy / dist * force
                dx[i] += fx
                dy[i] += fy
                dx[j] -= fx
                dy[j] -= fy
        for i, j in pairs:
            vx, vy = xs[i] - xs[j], ys[i] - ys[j]
            dist = max(math.hypot(vx, vy), 1e-6)
            force = 0.25 * dist * dist / k
            fx, fy = vx / dist * force, vy / dist * force
            dx[i] -= fx
            dy[i] -= fy
            dx[j] += fx
            dy[j] += fy
        for i in range(n):
            # gravity keeps isolated nodes and components balanced around the centre
            dx[i] -= xs[i] * 2.2
            dy[i] -= ys[i] * 2.2
            length = max(math.hypot(dx[i], dy[i]), 1e-6)
            step = min(length, temperature)
            xs[i] += dx[i] / length * step
            ys[i] += dy[i] / length * step
        temperature -= cooling

    cx, cy = sum(xs) / n, sum(ys) / n
    xs = [x - cx for x in xs]
    ys = [y - cy for y in ys]
    scale = max(max(abs(v) for v in xs + ys), 1e-6)
    return {v: (xs[i] / scale, ys[i] / scale) for i, v in enumerate(nodes)}


def _per_node(value, nodes, default, name):
    """Expand a scalar or mapping *value* into a per-node dict."""
    if value is None:
        return {node: default for node in nodes}
    if isinstance(value, Mapping):
        unknown = set(value) - set(nodes)
        if unknown:
            raise ValueError(f"{name} refers to unknown nodes: {sorted(map(str, unknown))}")
        return {node: value.get(node, default) for node in nodes}
    return {node: value for node in nodes}


def _text_color(color) -> str:
    """Return black or white, whichever is readable on *color*."""
    r, g, b = to_rgb(color)
    return "black" if 0.299 * r + 0.587 * g + 0.114 * b > 0.55 else "white"


def _get_node_type(graph, node: object) -> str | None:
    """Return the custom node type if defined and not ``'default'``."""
    node_types = getattr(graph, "node_types", None) or {}
    value = node_types.get(node)
    if not value or value == "default":
        attrs = (getattr(graph, "node_attributes", None) or {}).get(node, {})
        value = attrs.get("type")
    if value is None or str(value) == "default":
        return None
    return str(value)


def _get_edge_type(graph, source: object, target: object) -> str | None:
    """Return the custom edge type/relation if defined and not ``'default'``."""
    edge_types = getattr(graph, "edge_types", None) or {}
    value = edge_types.get((source, target))
    if not value or value == "default":
        attrs = (getattr(graph, "edge_attributes", None) or {}).get((source, target), {})
        value = attrs.get("relation")
    if value is None or str(value) == "default":
        return None
    return str(value)


def _get_edge_sign(graph, source: object, target: object) -> str:
    """Return ``'+'`` or ``'-'`` for an edge (defaults to ``'+'``)."""
    signs = getattr(graph, "signs", None) or {}
    return signs.get((source, target), "+")


def _filter_attributes(
    attrs: Mapping[str, object],
    keys_filter: set[str] | None,
    *,
    excluded_key: str | None = None,
) -> dict[str, object]:
    """Filter an attribute dictionary according to user selection."""
    result: dict[str, object] = {}
    for key, value in attrs.items():
        if keys_filter is not None:
            if key in keys_filter:
                result[key] = value
        elif key != excluded_key:
            result[key] = value
    return result


def _palette_mapping(items: Iterable[str], palette: tuple[str, ...], default_color: str) -> dict[str, str]:
    """Map unique labels deterministically to colours."""
    mapping: dict[str, str] = {}
    idx = 0
    for item in items:
        if item in mapping:
            continue
        if item == "default":
            mapping[item] = default_color
        else:
            mapping[item] = palette[idx % len(palette)]
            idx += 1
    return mapping


def _edge_label_position(
    sx: float,
    sy: float,
    tx: float,
    ty: float,
    *,
    curved: bool,
    centered: bool = False,
) -> tuple[float, float]:
    """Compute a readable midpoint for an edge label."""
    if sx == tx and sy == ty:
        return sx, sy + 0.32
    mx, my = (sx + tx) / 2, (sy + ty) / 2
    dx, dy = tx - sx, ty - sy
    if curved:
        # Matches Matplotlib Arc3(rad=0.2) quadratic Bezier midpoint shift.
        return mx + 0.1 * dy, my - 0.1 * dx
    if centered:
        return mx, my
    length = max(math.hypot(dx, dy), 1e-9)
    return mx - dy / length * 0.07, my + dx / length * 0.07


def _format_node_annotation(
    graph,
    node: object,
    *,
    node_type: str | None,
    include_type: bool,
    attributes_active: bool,
    keys_filter: set[str] | None,
) -> str:
    """Build the sub-label displayed below a vertex when requested."""
    lines: list[str] = []
    show_type_tag = include_type and node_type is not None and (
        keys_filter is None or "type" in keys_filter
    )
    if show_type_tag:
        lines.append(f"[{node_type}]")
    if attributes_active:
        raw_attrs = (getattr(graph, "node_attributes", None) or {}).get(node, {})
        attrs = _filter_attributes(
            raw_attrs,
            keys_filter,
            excluded_key="type" if show_type_tag else None,
        )
        pairs = [f"{k}={v}" for k, v in attrs.items()]
        for i in range(0, len(pairs), 2):
            lines.append(", ".join(pairs[i : i + 2]))
    return "\n".join(lines)


def _format_edge_label(
    graph,
    source: object,
    target: object,
    *,
    sign: str,
    edge_type: str | None,
    signs_active: bool,
    types_active: bool,
    show_weights: bool,
    attributes_active: bool,
    keys_filter: set[str] | None,
) -> str:
    """Build a compact label combining sign, relation type, weight and attributes."""
    parts: list[str] = []
    has_other_parts = (
        (types_active and edge_type is not None)
        or show_weights
        or attributes_active
    )
    if signs_active:
        parts.append(f"[{sign}]" if has_other_parts else sign)
    if types_active and edge_type is not None:
        parts.append(edge_type)
    if show_weights:
        weight = graph.get_edge_weight(source, target)
        parts.append(str(weight) if not parts else f"w={weight}")
    if attributes_active:
        raw_attrs = (getattr(graph, "edge_attributes", None) or {}).get((source, target), {})
        attrs = _filter_attributes(
            raw_attrs,
            keys_filter,
            excluded_key="relation" if (types_active and edge_type is not None) else None,
        )
        if attrs:
            parts.append(", ".join(f"{k}={v}" for k, v in attrs.items()))
    return " · ".join(parts)


def draw_graph(
    graph,
    *,
    positions: Mapping[object, tuple[float, float]] | None = None,
    layout: str = "circular",
    node_color=None,
    node_size=None,
    highlight: Mapping[object, Iterable[object]] | None = None,
    edge_color: str = "black",
    highlight_edges: Iterable[tuple[object, object]] | None = None,
    visit_order: Iterable[object] | None = None,
    walk: Iterable[object] | None = None,
    show_weights: bool = False,
    show_attributes: bool | Iterable[str] = False,
    show_signs: bool | None = None,
    show_types: bool | None = None,
    show_legend: bool | None = None,
    total_distance: int | float | None = None,
    title: str | None = None,
    ax: Axes | None = None,
    show: bool = False,
) -> tuple[Figure, Axes]:
    """Draw a directed or undirected graph with Matplotlib.

    Args:
        graph: A :class:`~pdl_graph.Graph`.
        positions: Optional mapping covering exactly every node. Overrides
            *layout*.
        layout: ``"circular"`` (default) or ``"spring"`` (force-directed,
            deterministic, limits overlaps on non-trivial graphs).
        node_color: A single colour or a ``{node: colour}`` mapping
            (default ``tab:blue``, or automatically grouped by node type
            when heterogeneous vertex types are present).
        node_size: A single diameter in points or a ``{node: size}``
            mapping. By default the size adapts to the label length so
            names stay readable.
        highlight: Mapping ``{colour: nodes}``; each group of nodes is
            coloured with its colour (overrides *node_color*), e.g. to show
            analysis results such as components or a path.
        edge_color: Colour of the edges.
        highlight_edges: Edges to emphasise (for example a shortest path).
        visit_order: Order in which nodes were discovered by BFS/DFS.
        walk: Consecutive nodes visited during a random walk (repeats allowed).
        show_weights: Display the numerical weight of each edge.
        show_attributes: ``True`` to display all vertex/edge attributes
            (including custom types and ``node_attributes``/``edge_attributes``),
            or an iterable of attribute keys to display only selected ones.
        show_signs: ``True`` to distinguish ``'+'`` and ``'-'`` edges,
            ``False`` to hide signs, or ``None`` (default) to enable
            automatically when negative (``'-'``) edges are present.
        show_types: ``True`` to distinguish vertex/relation types,
            ``False`` to hide them, or ``None`` (default) to enable
            automatically when non-default types are present.
        show_legend: ``True`` / ``False`` to force or hide the legend, or
            ``None`` (default) to show a legend whenever signs or types
            are actively distinguished.
        total_distance: Optional shortest-path distance shown under the graph.
        title: Optional title of the figure.
        ax: Existing axes to draw on.
        show: Call :func:`matplotlib.pyplot.show` after drawing.

    Directed edges are drawn as arrows pointing to the target; reciprocal
    edges are curved so both stay visible. Empty graphs give an empty axes
    and isolated nodes are drawn without edges.

    Returns:
        ``(figure, axes)``.

    Raises:
        ValueError: If *positions* does not cover exactly the graph nodes,
            if *layout* is unknown, or if colour/size/highlight refer to
            unknown nodes.
    """
    nodes = list(graph.adjacency)
    edges = graph.edges()
    if positions is not None:
        node_positions = dict(positions)
    elif layout == "circular":
        node_positions = _circular_positions(nodes)
    elif layout == "spring":
        node_positions = _spring_positions(nodes, edges)
    else:
        raise ValueError(f"unknown layout: {layout!r}")
    if set(node_positions) != set(nodes):
        raise ValueError("positions must contain exactly every graph node")

    if isinstance(show_attributes, bool):
        attributes_active = show_attributes
        attr_keys_filter: set[str] | None = None
    else:
        selected_keys = list(show_attributes)
        attr_keys_filter = set(selected_keys)
        attributes_active = bool(attr_keys_filter)

    resolved_node_types = {node: _get_node_type(graph, node) for node in nodes}
    resolved_edge_types = {edge: _get_edge_type(graph, *edge) for edge in edges}
    resolved_signs = {edge: _get_edge_sign(graph, *edge) for edge in edges}

    has_node_types = any(value is not None for value in resolved_node_types.values())
    has_edge_types = any(value is not None for value in resolved_edge_types.values())
    has_negative_signs = any(sign == "-" for sign in resolved_signs.values())

    signs_active = has_negative_signs if show_signs is None else bool(show_signs)
    types_active = (has_node_types or has_edge_types) if show_types is None else bool(show_types)
    legend_active = (
        (types_active and (has_node_types or (has_edge_types and not signs_active)))
        or (signs_active and bool(edges))
    ) if show_legend is None else bool(show_legend)

    default_sizes = {
        node: max(26.0, 9.0 * len(str(node)) + 14.0) for node in nodes
    }
    diameters = _per_node(node_size, nodes, None, "node_size")
    diameters = {
        node: float(diameters[node] if diameters[node] is not None else default_sizes[node])
        for node in nodes
    }

    node_type_colors: dict[str, str] = {}
    if types_active and has_node_types:
        node_type_colors = _palette_mapping(
            [resolved_node_types[n] or "default" for n in nodes],
            _NODE_TYPE_PALETTE,
            "#94a3b8",
        )

    if node_color is None and highlight is None and node_type_colors:
        colors = {
            node: node_type_colors[resolved_node_types[node] or "default"]
            for node in nodes
        }
    else:
        colors = _per_node(node_color, nodes, "tab:blue", "node_color")
    for group_color, members in (highlight or {}).items():
        members = list(members)
        unknown = [m for m in members if m not in colors]
        if unknown:
            raise ValueError(f"highlight refers to unknown nodes: {unknown}")
        for member in members:
            colors[member] = group_color

    edge_type_colors: dict[str, str] = {}
    if types_active and has_edge_types and not signs_active and edge_color == "black":
        edge_type_colors = _palette_mapping(
            [resolved_edge_types[e] or "default" for e in edges],
            _EDGE_TYPE_PALETTE,
            "#64748b",
        )

    # A traversal order (BFS/DFS) is not necessarily an edge-by-edge path.
    # Only actual path edges are highlighted for shortest paths and walks.
    ordered_nodes = list(visit_order) if visit_order is not None else None
    walk_nodes = list(walk) if walk is not None else None
    if ordered_nodes is not None:
        if len(ordered_nodes) != len(set(ordered_nodes)):
            raise ValueError("visit_order must not repeat nodes")
        unknown = [node for node in ordered_nodes if node not in graph.adjacency]
        if unknown:
            raise ValueError(f"visit_order refers to unknown nodes: {unknown}")
    if walk_nodes is not None:
        unknown = [node for node in walk_nodes if node not in graph.adjacency]
        if unknown:
            raise ValueError(f"walk refers to unknown nodes: {unknown}")
        for source, target in zip(walk_nodes, walk_nodes[1:]):
            if not graph.has_edge(source, target):
                raise ValueError(f"walk uses a missing edge: {(source, target)!r}")

    selected_edges = set(highlight_edges or [])
    if walk_nodes is not None:
        selected_edges.update(zip(walk_nodes, walk_nodes[1:]))
    actual_edges = set(edges)
    for source, target in selected_edges:
        if (source, target) not in actual_edges and not (
            not graph.directed and (target, source) in actual_edges
        ):
            raise ValueError(f"highlight_edges contains a missing edge: {(source, target)!r}")

    if ax is None:
        figure, ax = plt.subplots(figsize=(8.5, 6))
    else:
        figure = ax.figure

    edge_set = set(edges)
    for source, target in edges:
        selected = ((source, target) in selected_edges or
                    (not graph.directed and (target, source) in selected_edges))
        sign = resolved_signs[(source, target)]
        edge_type = resolved_edge_types[(source, target)]

        if selected:
            current_color = "tab:green"
            current_width = 3.8
            current_linestyle = "--" if (signs_active and sign == "-") else "-"
        elif signs_active:
            sign_style = _SIGN_STYLES[sign]
            current_color = sign_style["color"]
            current_linestyle = sign_style["linestyle"]
            current_width = 1.8
        elif edge_type_colors:
            current_color = edge_type_colors[edge_type or "default"]
            current_linestyle = "-"
            current_width = 1.7
        else:
            current_color = edge_color
            current_linestyle = "-"
            current_width = 1.4

        sx, sy = node_positions[source]
        tx, ty = node_positions[target]
        curved = graph.directed and source != target and (target, source) in edge_set
        if source == target:
            radius = 0.12
            ax.add_patch(
                Circle((sx, sy + radius * 1.6), radius, fill=False,
                       edgecolor=current_color, linewidth=current_width,
                       linestyle=current_linestyle, zorder=1)
            )
        elif graph.directed:
            ax.add_patch(
                FancyArrowPatch(
                    (sx, sy), (tx, ty),
                    arrowstyle="-|>", mutation_scale=15,
                    connectionstyle="arc3,rad=0.2" if curved else "arc3,rad=0",
                    shrinkA=diameters[source] / 2 + 1,
                    shrinkB=diameters[target] / 2 + 1,
                    color=current_color, linewidth=current_width,
                    linestyle=current_linestyle, zorder=1,
                )
            )
        else:
            ax.plot([sx, tx], [sy, ty], color=current_color,
                    linewidth=current_width, linestyle=current_linestyle, zorder=1)

        edge_label = _format_edge_label(
            graph,
            source,
            target,
            sign=sign,
            edge_type=edge_type,
            signs_active=signs_active,
            types_active=types_active,
            show_weights=show_weights,
            attributes_active=attributes_active,
            keys_filter=attr_keys_filter,
        )
        if edge_label:
            rich_edge = (types_active and edge_type is not None) or attributes_active or signs_active
            mx, my = _edge_label_position(sx, sy, tx, ty, curved=curved, centered=rich_edge)
            if signs_active:
                sign_style = _SIGN_STYLES[sign]
                label_color = sign_style["text_color"]
                box_edge = sign_style["edgecolor"]
            elif rich_edge:
                label_color = "#1e293b"
                box_edge = "#cbd5e1"
            else:
                label_color = "#0f172a"
                box_edge = "none"
            ax.text(
                mx, my, edge_label, ha="center", va="center",
                fontsize=8 if rich_edge else 10,
                fontweight="bold",
                color=label_color, zorder=4,
                bbox={"facecolor": "white", "alpha": 0.92,
                      "edgecolor": box_edge, "boxstyle": "round,pad=0.18"},
            )

    if nodes:
        ax.scatter(
            [node_positions[v][0] for v in nodes],
            [node_positions[v][1] for v in nodes],
            s=[diameters[v] ** 2 for v in nodes],
            color=[colors[v] for v in nodes],
            edgecolors="black",
            linewidths=0.8,
            zorder=2,
            clip_on=False,
        )
        for node in nodes:
            x, y = node_positions[node]
            ax.text(x, y, str(node), ha="center", va="center", zorder=3,
                    color=_text_color(colors[node]), fontweight="bold")
            if attributes_active or show_types is True:
                annotation = _format_node_annotation(
                    graph,
                    node,
                    node_type=resolved_node_types[node],
                    include_type=(show_types is not False),
                    attributes_active=attributes_active,
                    keys_filter=attr_keys_filter,
                )
                if annotation:
                    ax.annotate(
                        annotation,
                        (x, y),
                        xytext=(0, -(diameters[node] / 2 + 7)),
                        textcoords="offset points",
                        ha="center",
                        va="top",
                        fontsize=8,
                        color="#1e293b",
                        zorder=5,
                        bbox={"boxstyle": "round,pad=0.2", "facecolor": "white",
                              "edgecolor": "#cbd5e1", "alpha": 0.92},
                    )

    if walk_nodes is not None:
        # Number each move. Repeated passages are deliberately visible.
        passage_counts = {}
        for step, (source, target) in enumerate(zip(walk_nodes, walk_nodes[1:]), start=1):
            key = (source, target) if graph.directed else frozenset((source, target))
            repetition = passage_counts.get(key, 0)
            passage_counts[key] = repetition + 1
            sx, sy = node_positions[source]
            tx, ty = node_positions[target]
            mx, my = (sx + tx) / 2, (sy + ty) / 2
            dx, dy = tx - sx, ty - sy
            length = max(math.hypot(dx, dy), 1e-9)
            offset = 14 + 16 * repetition
            ax.annotate(str(step), (mx, my),
                        xytext=(-dy / length * offset, dx / length * offset),
                        textcoords="offset points", ha="center", va="center",
                        fontsize=8, fontweight="bold", color="white", zorder=7,
                        bbox={"boxstyle": "circle,pad=0.25", "facecolor": "#b45309",
                              "edgecolor": "white", "linewidth": 1})

    if ordered_nodes is not None:
        for order_number, node in enumerate(ordered_nodes, start=1):
            x, y = node_positions[node]
            ax.annotate(str(order_number), (x, y), xytext=(18, 16),
                        textcoords="offset points", ha="center", va="center",
                        fontsize=9, fontweight="bold", color="white", zorder=6,
                        bbox={"boxstyle": "circle,pad=0.25", "facecolor": "#b45309",
                              "edgecolor": "white", "linewidth": 1})

    if legend_active and nodes:
        legend_handles: list[Line2D] = []
        if types_active and has_node_types:
            seen_types: dict[str, set[str]] = {}
            for node in nodes:
                t_name = resolved_node_types[node] or "default"
                seen_types.setdefault(t_name, set()).add(str(colors[node]))
            for t_name, t_colors in seen_types.items():
                if len(t_colors) == 1:
                    c = next(iter(t_colors))
                    legend_handles.append(
                        Line2D(
                            [0], [0], marker="o", color="none",
                            markerfacecolor=c, markeredgecolor="black",
                            markersize=8, label=f"Sommet : {t_name}",
                        )
                    )
        if signs_active and edges:
            present_signs = set(resolved_signs.values())
            for sign_key in ("+", "-"):
                if sign_key in present_signs:
                    style = _SIGN_STYLES[sign_key]
                    legend_handles.append(
                        Line2D(
                            [0], [0], color=style["color"],
                            linestyle=style["linestyle"], linewidth=2,
                            label=style["label"],
                        )
                    )
        if edge_type_colors:
            for etype, ecolor in edge_type_colors.items():
                legend_handles.append(
                    Line2D(
                        [0], [0], color=ecolor, linewidth=2,
                        label=f"Relation : {etype}",
                    )
                )
        if legend_handles:
            legend_y = (
                -0.15 if walk_nodes is not None
                else (-0.09 if total_distance is not None else -0.02)
            )
            ax.legend(
                handles=legend_handles,
                loc="upper center",
                bbox_to_anchor=(0.5, legend_y),
                ncol=min(len(legend_handles), 3),
                frameon=True,
                facecolor="white",
                edgecolor="#cbd5e1",
                fontsize=8.0,
            )

    if title:
        ax.set_title(title, fontsize=13, fontweight="bold", pad=18)
    if total_distance is not None:
        ax.text(0.5, -0.03, f"Distance totale : {total_distance}",
                transform=ax.transAxes, ha="center", va="top",
                fontsize=11, fontweight="bold", color="tab:green")
    if walk_nodes is not None:
        description = "  →  ".join(str(node) for node in walk_nodes)
        ax.text(0.5, -0.1, f"Marche aléatoire : {description}",
                transform=ax.transAxes, ha="center", va="top", fontsize=10,
                wrap=True)
        # The step-by-step sequence preserves repeat visits that cannot be
        # expressed by one unique number on each vertex.
    ax.set_aspect("equal")
    ax.margins(0.28)
    ax.autoscale_view()
    ax.axis("off")

    if show:
        plt.show()

    return figure, ax


#: Public alias for :func:`draw_graph` kept for backwards compatibility.
#:
#: .. deprecated::
#:    Prefer :func:`draw_graph` in new code.  ``visualize_graph`` may be
#:    removed in a future release.
visualize_graph = draw_graph
