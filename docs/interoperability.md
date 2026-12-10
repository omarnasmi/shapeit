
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

## 6. Démonstration et tests

Depuis la racine du dépôt, lancer la démonstration complète :

```bash
python examples/sprint4_integration_demo.py
```

Elle construit un graphe ShapeIt avec sommets isolés, types, attributs, signes
et poids, exécute les algorithmes ShapeIt, puis réalise un calcul matriciel
NumPy et un aller-retour ShapeIt ↔ PyG `Data` / `HeteroData`. NetworkX est
également utilisé pour calculer PageRank lorsqu'il est installé. NumPy est
nécessaire à la démonstration ; PyTorch, PyTorch Geometric et NetworkX restent
facultatifs et leurs étapes sont signalées comme ignorées s'ils manquent.

Installer seulement les bibliothèques externes voulues, par exemple :

```bash
python -m pip install numpy networkx
python -m pip install torch torch-geometric
```

Le choix du paquet PyTorch peut dépendre de la plateforme et de l'accélération
matérielle ; suivre au besoin les instructions d'installation de PyTorch pour
l'environnement concerné.

Les tests d'intégration et de non-régression se lancent avec :

```bash
python -m pytest -q
```

Les tests de conversion PyG utilisent des doubles fidèles lorsque PyG n'est
pas installé ; un test supplémentaire exerce `Data` et `HeteroData` réels
lorsque les dépendances facultatives sont disponibles.

## 7. Pertes de données et incompatibilités connues

| Bibliothèque / Format | Données conservées | Pertes de données ou incompatibilités connues |
|---|---|---|
| **NetworkX** (`to_networkx` / `from_networkx`) | Sommets, arêtes, orientation, poids (`weight`), `node_attributes`, `edge_attributes`. | Les multigraphes (arêtes parallèles) sont refusés (`ValueError`). Un attribut d'arête nommé `"weight"` entre en conflit avec le poids ShapeIt (`ValueError`). `signs`, `node_types` et `edge_types` ne sont pas exportés automatiquement s'ils ne sont pas copiés dans `node_attributes`/`edge_attributes`. |
| **NumPy** (`to_numpy` / `from_numpy`) | Poids des arêtes dans une matrice $N \times N$ (`float64`) ; `edge_mask` ; `metadata` optionnel. | Sans `edge_mask`, une arête de poids `0` est perdue lors de la reconstruction. Sans `metadata`, l'orientation (`directed=False` par défaut) et les attributs sont perdus. Les poids entiers deviennent `float64`. `signs`, `node_types` et `edge_types` ne sont pas stockés. |
| **PyG `Data`** (`to_pyg_data` / `from_pyg_data`) | Structure (`edge_index`), poids (`edge_weight`, `shapeit_weights`), `node_labels`, `directed`, attributs Python en métadonnées. | Les arêtes non orientées sont dupliquées en deux arcs dans `edge_index`. Les attributs génériques ne sont pas convertis en tenseurs (`x`, `edge_attr`). Un objet `Data` externe sans `directed` exige `directed=True/False` explicite ; les arêtes parallèles contradictoires lèvent `ValueError`. `signs`, `node_types` et `edge_types` ne sont pas exportés. |
| **PyG `HeteroData`** (`to_heterodata` / `from_heterodata`) | Sommets groupés par `node_attributes["type"]`, relations par `edge_attributes["relation"]`, poids et métadonnées. | Repose sur `node_attributes["type"]` et `edge_attributes["relation"]` plutôt que sur `Graph.node_types`/`Graph.edge_types` (un graphe hétérogène créé sans renseigner ces attributs utilise `"node"` et `"connects"`). Les arêtes parallèles de même triplet `(src_type, relation, dst_type)` et `signs` ne sont pas pris en charge. |
