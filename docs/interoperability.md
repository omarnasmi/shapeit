
# Interopérabilité avec d'autres bibliothèques Python

ShapeIt permet de convertir ses graphes vers d'autres bibliothèques Python et inversement.

Les conversions sont disponibles dans `pdl_graph/converters.py`.

## 1. NetworkX

Les fonctions `to_networkx()` et `from_networkx()` permettent de convertir les graphes entre ShapeIt et NetworkX.

Elles prennent en charge les graphes orientés et non orientés, les sommets, les arêtes, leurs poids et leurs attributs.

```python
from pdl_graph import Graph
from pdl_graph.converters import to_networkx, from_networkx

g = Graph()
g.add_edge("A", "B", weight=3)

nx_graph = to_networkx(g)
new_graph = from_networkx(nx_graph)
```

Limite : les graphes possédant plusieurs arêtes distinctes entre les mêmes sommets ne sont pas pris en charge par notre structure actuelle.

## 2. NumPy

Les fonctions `to_numpy()` et `from_numpy()` permettent de convertir un graphe ShapeIt en matrice NumPy et inversement.

```python
from pdl_graph import Graph
from pdl_graph.converters import to_numpy, from_numpy

g = Graph()
g.add_edge("A", "B", weight=0)

nodes, matrix, mask = to_numpy(g, return_mask=True)
new_graph = from_numpy(nodes, matrix, edge_mask=mask)
```

La matrice contient les poids des arêtes.

Le masque permet de distinguer une arête de poids nul d'une absence d'arête.

Limites :
- Sans masque, les arêtes de poids nul sont perdues lors de la reconstruction.
- Les attributs des sommets et des arêtes ne sont pas conservés dans la matrice.
- Pour reconstruire un graphe orienté, il faut préciser `directed=True`.

## 3. PyTorch Geometric — Data

Les fonctions `to_pyg_data()` et `from_pyg_data()` permettent de convertir les graphes classiques entre ShapeIt et PyTorch Geometric.

```python
from pdl_graph import Graph
from pdl_graph.converters import to_pyg_data, from_pyg_data

g = Graph()
g.add_edge("A", "B", weight=3)

data = to_pyg_data(g)
new_graph = from_pyg_data(data)
```

Les connexions sont représentées par `edge_index` et les poids par `edge_weight`.

Les noms des sommets, l'orientation et les attributs sont également conservés dans les métadonnées de notre conversion.

## 4. PyTorch Geometric — HeteroData

Les fonctions `to_heterodata()` et `from_heterodata()` permettent de convertir des graphes ayant différents types de sommets et de relations.

```python
from pdl_graph import Graph
from pdl_graph.converters import to_heterodata, from_heterodata

g = Graph(directed=True)
g.add_edge("Alice", "Google", weight=2)

g.set_node_attribute("Alice", "type", "personne")
g.set_node_attribute("Google", "type", "entreprise")
g.set_edge_attribute("Alice", "Google", "relation", "travaille_pour")

data = to_heterodata(g)
new_graph = from_heterodata(data)
```

Notre conversion utilise les attributs `type` pour les sommets et `relation` pour les arêtes.

Ces conventions devront rester cohérentes avec les fonctionnalités de graphes hétérogènes du projet.

## 5. Limites générales

Les conversions PyTorch Geometric conservent les attributs génériques comme métadonnées Python. Ces attributs ne sont pas automatiquement transformés en tenseurs utilisables par les modèles de machine learning.

Les conversions inverses PyTorch Geometric reposent sur certaines métadonnées ajoutées par ShapeIt, notamment les noms des sommets et l'orientation.

Les dépendances NetworkX, NumPy, PyTorch et PyTorch Geometric sont utilisées uniquement pour les conversions correspondantes.

Les fonctionnalités principales de ShapeIt restent indépendantes de ces bibliothèques.
