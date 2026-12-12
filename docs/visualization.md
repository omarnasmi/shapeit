# Visualisation des graphes

ShapeIt (`pdl_graph`) permet de visualiser les graphes avec [Matplotlib](https://matplotlib.org/), sans utiliser NetworkX pour leur représentation.

## Fonctionnalités

- Graphes orientés et non orientés, pondérés, signés et hétérogènes.
- Graphes vides, sommets isolés et arêtes réciproques courbées.
- Placement circulaire ou par forces (`spring`).
- Personnalisation des couleurs, tailles et groupes de sommets.
- Affichage des poids, signes, types et attributs personnalisés.
- Affichage interactif ou export vers un fichier image.

## Installation

Matplotlib est une dépendance du projet. Depuis la racine du dépôt :

```bash
python -m pip install -e .
```

Si un environnement virtuel est déjà disponible, il est possible d'utiliser `.venv/bin/python` à la place de `python`.

## Prise en main

```python
from pdl_graph import Graph, draw_graph

graph = Graph()
graph.add_edge("A", "B")
graph.add_edge("B", "C")
graph.add_edge("C", "A")
graph.add_node("D")  # Sommet isolé

draw_graph(graph, show=True)
```

Par défaut, les sommets sont placés sur un cercle, les arêtes sont représentées par des segments et les identifiants sont affichés au centre des sommets. Le placement circulaire est déterministe pour un même ordre de sommets.

Pour visualiser un graphe orienté :

```python
graph = Graph(directed=True)
graph.add_edge("A", "B")
graph.add_edge("B", "A")
graph.add_edge("B", "C")

draw_graph(graph, show=True)
```

Les flèches indiquent le sens des arêtes. Les arêtes réciproques sont courbées afin de les distinguer.

## Placement des sommets

Deux placements automatiques sont disponibles :

| Valeur de `layout` | Description |
|---|---|
| `"circular"` | Placement circulaire (par défaut). |
| `"spring"` | Placement par forces, visant à limiter les chevauchements. |

```python
draw_graph(graph, layout="spring", show=True)
```

Il est également possible de fournir des coordonnées personnalisées. Pour le graphe orienté de l'exemple précédent :

```python
positions = {
    "A": (0, 0),
    "B": (1, 0),
    "C": (1, 1),
}

draw_graph(graph, positions=positions, show=True)
```

Le dictionnaire doit contenir exactement une paire `(x, y)` pour chaque sommet. Une `ValueError` est levée si un sommet est manquant ou si une position supplémentaire est fournie.

## Personnalisation des sommets

```python
draw_graph(
    graph,
    layout="spring",
    node_color={"A": "tab:red"},
    node_size={"A": 50},
    highlight={"tab:orange": ["B"], "tab:green": ["C"]},
    show=True,
)
```

| Paramètre | Rôle |
|---|---|
| `node_color` | Couleur unique ou dictionnaire associant les sommets à leurs couleurs. |
| `node_size` | Diamètre en points, unique ou défini par sommet. |
| `highlight` | Dictionnaire associant une couleur à un groupe de sommets. |

Les noms sont affichés au centre des sommets, avec une taille adaptée à leur longueur et une couleur de texte choisie selon le contraste. Une `ValueError` est levée lorsqu'un sommet inconnu est fourni dans ces paramètres.

## Visualisation des graphes enrichis

Les poids, signes, types et attributs introduits au Sprint 4 peuvent être représentés sans modifier la structure du graphe.

```python
graph = Graph(directed=True)
graph.add_node("Alice", node_type="person")
graph.add_node("Bob", node_type="person")
graph.add_node("Université", node_type="school")

graph.add_edge("Alice", "Bob", weight=5, sign="-", edge_type="friend")
graph.add_edge("Alice", "Université", weight=2, edge_type="studies_at")
graph.set_node_attribute("Alice", "niveau", "M1")
graph.set_edge_attribute("Alice", "Bob", "depuis", 2024)

draw_graph(
    graph,
    layout="spring",
    show_weights=True,
    show_attributes=True,
    show_signs=True,
    show_types=True,
    show_legend=True,
    show=True,
)
```

| Paramètre | Rôle |
|---|---|
| `show_weights` | Affiche les poids des arêtes. |
| `show_attributes` | Affiche les attributs ou uniquement les clés sélectionnées. |
| `show_signs` | Active ou désactive l'affichage des signes ; `None` active le mode automatique si des arêtes négatives existent. |
| `show_types` | Active ou désactive l'affichage des types ; `None` active le mode automatique si des types différents de `default` existent. |
| `show_legend` | Contrôle l'affichage de la légende ; `None` utilise le mode automatique. |

Lorsque les signes sont affichés, les arêtes positives sont vertes et continues, tandis que les arêtes négatives sont rouges et pointillées.

Lorsque les types sont affichés, les sommets sont automatiquement colorés selon leur type (sauf personnalisation via `node_color` ou `highlight`), et les types des relations sont affichés sur les arêtes.

Pour sélectionner uniquement certains attributs :

```python
draw_graph(graph, show_attributes=["niveau", "depuis"], show=True)
```

## Personnaliser et enregistrer une figure

`draw_graph` retourne le couple `(figure, axes)` de Matplotlib. Par défaut, la fonction prépare la figure sans l'afficher.

```python
figure, axes = draw_graph(graph)
axes.set_title("Mon graphe")
figure.savefig("graph.png", dpi=150, bbox_inches="tight")
```

Il est aussi possible d'utiliser des axes existants :

```python
import matplotlib.pyplot as plt

figure, axes = plt.subplots(figsize=(6, 6))
draw_graph(graph, ax=axes)
figure.savefig("graph.svg")
```

Le paramètre `show=True` appelle `matplotlib.pyplot.show()`. La fonction `visualize_graph` est également disponible comme alias de `draw_graph`.

## Démonstrations

Depuis la racine du dépôt, après installation du paquet :

```bash
python examples/basic_visualization.py
```

La galerie présente plusieurs exemples de visualisation :

```bash
python examples/visualization_gallery.py
```

Cette commande génère des images dans `examples/output/`, notamment `gallery.png`, sans ouvrir de fenêtre. Pour afficher la galerie à l'écran :

```bash
python examples/visualization_gallery.py --show
```

## Tests

```bash
python -m pytest tests/test_visualization.py -q
```

Pour exécuter l'ensemble des tests du projet :

```bash
python -m pytest -q
```

## Évolution de la visualisation

| Étape | Améliorations |
|---|---|
| Version initiale | Graphes simples, placement circulaire, labels et export de figures. |
| Sprint 2 | Graphes orientés, flèches, arêtes réciproques, graphes vides, placement `spring` et personnalisation. |
| Sprint 4 | Poids, signes, types de sommets et d'arêtes, attributs et légendes. |

## Pistes d'amélioration

La visualisation repose actuellement sur Matplotlib et propose deux placements automatiques. D'autres algorithmes de placement, des styles supplémentaires et des fonctionnalités de visualisation interactive plus avancées pourraient être étudiés dans de futures versions.
