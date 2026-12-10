# PDL Graph

**PDL Graph** (`pdl_graph`) est une bibliothèque Python pour la création, la manipulation et la visualisation de graphes, développée dans le cadre de l'UE **Processus du Développement Logiciel** (M1 Informatique ILSEN).

Le cœur de la bibliothèque est développé de zéro — aucune bibliothèque comme NetworkX n'est utilisée pour implémenter les fonctionnalités principales.

## État actuel

Les fonctionnalités suivantes sont implémentées et testées :

- Graphes orientés et non orientés
- Ajout et suppression de nœuds et d'arêtes
- Recherche de voisins et vérification de l'existence d'une arête
- Calcul du degré d'un nœud
- Génération de la matrice d'adjacence
- Graphes pondérés, signés et hétérogènes, avec attributs de sommets et d'arêtes
- Parcours BFS / DFS, marche aléatoire et plus court chemin
- Conversions facultatives vers NetworkX, NumPy et PyTorch Geometric
- Coloration gloutonne des sommets (`graph_coloring`)
- Visualisation avec Matplotlib (`draw_graph`), y compris graphes orientés et métadonnées Sprint 4

La démonstration d'intégration Sprint 4 et les limites connues des conversions
sont documentées dans [`docs/interoperability.md`](docs/interoperability.md).
Depuis la racine du dépôt, lancez `python examples/sprint4_integration_demo.py`.
NumPy est requis pour cette démonstration ; les étapes PyTorch Geometric et
NetworkX s'exécutent lorsqu'ils sont installés.

## Installation

Cloner le dépôt, puis installer le paquet (optionnellement dans un environnement virtuel) :

```bash
python -m venv .venv
source .venv/bin/activate

pip install .          # installation standard
pip install -e .       # installation éditable pour le développement
```

Dépendances : `matplotlib` (listé dans `pyproject.toml`).  
Pour exécuter les tests : `pytest` (listé dans `requirements.txt`).

## Prise en main rapide

```python
from pdl_graph import Graph, draw_graph

# Créer un graphe non orienté (par défaut)
g = Graph()
g.add_edge("A", "B")
g.add_edge("B", "C")
g.add_edge("C", "A")
g.add_node("D")          # nœud isolé

# Requêtes de base
print(g.neighbors("A"))  # ['B', 'C']
print(g.degree("A"))     # 2
print(g.edges())         # [('A', 'B'), ('B', 'C'), ('C', 'A')]

# Matrice d'adjacence
nodes, matrix = g.adjacency_matrix()

# Visualisation (graphes non orientés uniquement)
draw_graph(g, show=True)

# Graphe orienté
dg = Graph(directed=True)
dg.add_edge("X", "Y")
print(dg.neighbors("Y"))  # []  — orienté, pas d'arête retour
```

Un exemple exécutable est disponible dans [`examples/basic_visualization.py`](examples/basic_visualization.py).

## Structure du projet

```
pdl_graph/           # code source de la bibliothèque
├── __init__.py
├── graph.py         # classe Graph et algorithmes
├── converters.py    # conversions optionnelles
└── visualization.py # draw_graph / visualize_graph

tests/               # suite de tests pytest
├── test_graph.py
├── test_algorithms.py
├── test_visualization.py
└── test_sprint4_integration.py

examples/
├── basic_visualization.py
└── sprint4_integration_demo.py

docs/                # documentation détaillée (en cours de rédaction)
├── visualization.md
└── interoperability.md

pyproject.toml
requirements.txt
```

## Exécution des tests

```bash
pytest
```

## Documentation

La documentation détaillée de chaque module est en cours de rédaction dans [`docs/`](docs/).
La documentation API est générée automatiquement avec
[`pdoc`](https://pdoc.dev/) et publiée sur GitHub Pages à chaque modification de
la branche `main`. Pour lancer la génération localement :

```bash
pip install . pdoc
python -m pdoc --output-directory site pdl_graph
```

Le workflow est défini dans
[`.github/workflows/docs.yml`](.github/workflows/docs.yml). GitHub Pages doit
être configuré avec **GitHub Actions** comme source de déploiement dans les
paramètres du dépôt.

## Feuille de route (Roadmap)

Fonctionnalités à approfondir :

- Analyses complémentaires (par exemple, détection des triangles)
- Formats et fonctionnalités de visualisation supplémentaires

## Technologies

| Usage | Outil |
|---|---|
| Langage | Python ≥ 3.10 |
| Visualisation | Matplotlib |
| Tests | pytest |
| Gestion de versions | Git / GitHub |
| Gestion de projet | Linear |
