# PDL Graph — ShapeIt

**PDL Graph** (`pdl_graph`), développé dans le cadre du projet **ShapeIt**, est une bibliothèque Python de création, de manipulation, d'analyse et de visualisation de graphes réalisée dans le cadre de l'UE **Processus du Développement Logiciel** (M1 Informatique ILSEN).

Le cœur de la bibliothèque est implémenté de zéro à partir de listes d'adjacence et de dictionnaires Python. NetworkX, NumPy et PyTorch Geometric sont utilisés uniquement pour les conversions, et Matplotlib pour la visualisation.

## Fonctionnalités

| Catégorie | Fonctionnalités |
|---|---|
| Structure | Graphes orientés et non orientés, sommets isolés, boucles |
| Manipulation | Ajout et suppression de sommets et d'arêtes, recherche de voisins, vérification de l'existence d'une arête |
| Graphes enrichis | Poids, signes (`+` et `-`), types de sommets et d'arêtes, attributs personnalisés |
| Parcours | BFS, DFS, marche aléatoire avec graine optionnelle |
| Analyse | Degré entrant, sortant et total, densité, matrice d'adjacence |
| Connexité | Composantes connexes (faiblement connexes pour les graphes orientés), composantes fortement connexes (Kosaraju) |
| Plus court chemin | Bellman-Ford, prise en charge des poids négatifs et détection des cycles négatifs accessibles |
| Coloration | Coloration gloutonne des sommets |
| Interopérabilité | Conversions aller-retour avec NetworkX, NumPy et PyTorch Geometric (`Data` et `HeteroData`) |
| Visualisation | Affichage et export d'images avec Matplotlib, graphes orientés et non orientés, métadonnées des graphes enrichis |

## Installation

Après avoir cloné le dépôt, depuis sa racine :

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
```

Pour une installation standard, utilisez `python -m pip install .` à la place de l'installation éditable.

**Prérequis :** Python ≥ 3.10. Matplotlib est déclaré dans `pyproject.toml`.

Les dépendances d'interopérabilité sont facultatives. Pour utiliser toutes les conversions :

```bash
python -m pip install networkx numpy torch torch-geometric
```

Les bibliothèques externes sont importées uniquement dans les fonctions de conversion qui en ont besoin.

## Prise en main

### Créer et manipuler un graphe

```python
from pdl_graph import Graph, draw_graph

g = Graph()
g.add_edge("A", "B")
g.add_edge("B", "C")
g.add_edge("C", "A")
g.add_node("D")  # Sommet isolé

print(g.neighbors("A"))  # ['B', 'C']
print(g.has_edge("A", "B"))  # True
print(g.degree("A"))  # 2
print(g.edges())  # [('A', 'B'), ('A', 'C'), ('B', 'C')]

nodes, matrix = g.adjacency_matrix()
draw_graph(g, show=True)
```

### Créer un graphe orienté et enrichi

```python
g = Graph(directed=True)
g.add_node("Alice", node_type="person")
g.add_node("Bob", node_type="person")
g.add_node("University", node_type="school")

g.add_edge("Alice", "Bob", weight=5, sign="+", edge_type="friend")
g.add_edge("Alice", "University", weight=2, edge_type="studies_at")
g.set_node_attribute("Alice", "age", 23)
g.set_edge_attribute("Alice", "Bob", "since", 2024)

print(g.get_node_type("Alice"))  # person
print(g.get_edge_weight("Alice", "Bob"))  # 5
print(g.get_edge_sign("Alice", "Bob"))  # +
print(g.get_edge_type("Alice", "Bob"))  # friend
print(g.neighbors("Bob"))  # []
```

Le poids numérique, le signe et le type d'une arête sont des propriétés distinctes. Les attributs personnalisés permettent d'ajouter des informations supplémentaires.

### Utiliser les algorithmes

```python
g = Graph()
g.add_edge("A", "B", weight=2)
g.add_edge("B", "C", weight=3)
g.add_edge("A", "C", weight=10)
g.add_node("D")

print(g.bfs("A"))  # ['A', 'B', 'C']
print(g.dfs("A"))  # ['A', 'B', 'C']
print(g.random_walk("A", steps=4, seed=42))
print(g.shortest_path("A", "C"))  # (['A', 'B', 'C'], 5)
print(g.connected_components())
print(g.strongly_connected_components())
print(g.density())
print(g.graph_coloring())
```

Bellman-Ford utilise les poids numériques, et non les signes des arêtes. La coloration gloutonne ne garantit pas un nombre minimal de couleurs et ne prend pas en charge les boucles.

## Interopérabilité

Les conversions permettent d'exploiter les graphes ShapeIt dans d'autres bibliothèques et de reconstruire un graphe ShapeIt à partir de leurs représentations.

| Bibliothèque | Export depuis ShapeIt | Import vers ShapeIt |
|---|---|---|
| NetworkX | `to_networkx` | `from_networkx` |
| NumPy | `to_numpy` | `from_numpy` |
| PyTorch Geometric — Data | `to_pyg_data` | `from_pyg_data` |
| PyTorch Geometric — HeteroData | `to_heterodata` | `from_heterodata` |

```python
from pdl_graph.converters import (
    to_networkx, from_networkx,
    to_numpy, from_numpy,
    to_pyg_data, from_pyg_data,
    to_heterodata, from_heterodata,
)

# NetworkX
nx_graph = to_networkx(g)
g_nx = from_networkx(nx_graph)

# NumPy : conserver les arêtes de poids nul et les métadonnées
nodes, matrix, mask, metadata = to_numpy(
    g, return_mask=True, return_metadata=True
)
g_np = from_numpy(nodes, matrix, edge_mask=mask, metadata=metadata)

# PyTorch Geometric
pyg_data = to_pyg_data(g)
g_pyg = from_pyg_data(pyg_data)

# PyTorch Geometric : graphes hétérogènes
hetero_data = to_heterodata(g)
g_hetero = from_heterodata(hetero_data)
```

### Conservation des informations et limites

- Les métadonnées `shapeit_extras` permettent de préserver les signes et les types lors des conversions aller-retour.
- Pour NumPy, le masque de présence distingue une arête de poids nul d'une absence d'arête. Les métadonnées facultatives préservent notamment les attributs et l'orientation. La matrice `float64` peut perdre de la précision pour certains grands entiers.
- Pour PyTorch Geometric, les arêtes sont représentées par `edge_index`, un tenseur de forme `[2, E]`. Les poids Python originaux sont également conservés dans `shapeit_weights`.
- `HeteroData` regroupe les sommets par type et les arêtes par triplet `(type_source, relation, type_destination)`.
- ShapeIt ne représente pas les arêtes parallèles distinctes. Les conversions rejettent les doublons NetworkX et les poids ou attributs contradictoires lors de l'import PyG ; des entrées PyG identiques peuvent être fusionnées.
- Pour les objets PyG externes sans information d'orientation, il faut préciser `directed=True` ou `directed=False`.

Pour plus de détails, consulter [`docs/interoperability.md`](docs/interoperability.md).

## Visualisation et démonstrations

Depuis la racine du dépôt :

```bash
python examples/basic_visualization.py
python examples/sprint4_integration_demo.py
python examples/visualization_gallery.py
```

Pour afficher les fenêtres de la galerie :

```bash
python examples/visualization_gallery.py --show
```

Sans `--show`, la galerie enregistre les images dans `examples/output/`, ce qui permet de générer les visualisations sans interface graphique. NumPy est requis pour la démonstration d'intégration Sprint 4 ; les étapes NetworkX et PyTorch Geometric s'exécutent lorsqu'ils sont installés.

## Structure du projet

```text
pdl_graph/
├── __init__.py
├── graph.py                  # Structure Graph et algorithmes
├── converters.py             # Conversions optionnelles
└── visualization.py          # Visualisation

tests/
├── test_graph.py
├── test_algorithms.py
├── test_visualization.py
└── test_sprint4_integration.py

examples/
├── basic_visualization.py
├── sprint4_integration_demo.py
└── visualization_gallery.py

docs/
├── visualization.md
└── interoperability.md

.github/workflows/docs.yml
pyproject.toml
requirements.txt
```

## Tests

Installer les dépendances de test, puis lancer pytest depuis la racine :

```bash
python -m pip install -r requirements.txt
python -m pytest tests/ -q
```

Les tests couvrent notamment les opérations sur les graphes, les algorithmes, la visualisation et l'intégration des conversions. Installer les dépendances facultatives pour tester également les conversions correspondantes.

## Documentation

La documentation détaillée est disponible dans [`docs/`](docs/).

La documentation API est générée avec [pdoc](https://pdoc.dev/) et publiée sur GitHub Pages par le workflow [`.github/workflows/docs.yml`](.github/workflows/docs.yml), à chaque modification de la branche `main`.

Pour générer la documentation localement :

```bash
python -m pip install . pdoc
python -m pdoc --output-directory site pdl_graph
```

GitHub Pages doit être configuré avec **GitHub Actions** comme source de déploiement.

## Développement du projet

Le projet est organisé en sprints, avec des objectifs fonctionnels, des tests et des retours réguliers de l'enseignant. Les tâches sont suivies dans Linear et le code est versionné avec Git et GitHub.

## Feuille de route

- Approfondir les analyses de graphes, notamment la détection des triangles.
- Enrichir les possibilités de visualisation.

## Technologies

| Usage | Outil |
|---|---|
| Langage | Python ≥ 3.10 |
| Visualisation | Matplotlib |
| Interopérabilité | NetworkX, NumPy, PyTorch Geometric |
| Tests | pytest |
| Documentation | pdoc, GitHub Pages |
| Gestion de versions | Git / GitHub |
| Gestion de projet | Linear |
