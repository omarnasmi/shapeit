# Interopérabilité avec d'autres bibliothèques Python

ShapeIt (`pdl_graph`) permet de convertir ses graphes vers NetworkX, NumPy et PyTorch Geometric (PyG), puis de reconstruire un graphe ShapeIt à partir de ces formats.

Les huit fonctions de conversion sont disponibles dans `pdl_graph/converters.py`. Les dépendances externes sont importées uniquement lorsque la conversion correspondante est utilisée : le cœur de ShapeIt reste indépendant de ces bibliothèques.

## 1. Installation

Depuis la racine du dépôt, dans l'environnement Python du projet :

```bash
python -m pip install -e .
python -m pip install numpy networkx
python -m pip install torch torch-geometric
```

Installer uniquement les dépendances nécessaires aux conversions souhaitées. Pour PyTorch, consulter les [instructions d'installation](https://pytorch.org/get-started/locally/) adaptées à la plateforme et à l'accélération matérielle.

## 2. NetworkX

Les fonctions `to_networkx()` et `from_networkx()` convertissent les graphes orientés et non orientés, leurs sommets, arêtes, poids et attributs. Les signes et les types propres à ShapeIt sont sauvegardés dans `nx_graph.graph["shapeit_extras"]` et restaurés lors de la conversion inverse.

```python
from pdl_graph import Graph
from pdl_graph.converters import to_networkx, from_networkx

g = Graph()
g.add_node("A", node_type="personne")
g.add_edge("A", "B", weight=3, sign="-", edge_type="relation")
g.set_node_attribute("A", "age", 23)

nx_graph = to_networkx(g)
new_graph = from_networkx(nx_graph)

assert new_graph.get_edge_weight("A", "B") == 3
assert new_graph.get_edge_sign("A", "B") == "-"
```

Un graphe orienté devient un `nx.DiGraph`, tandis qu'un graphe non orienté devient un `nx.Graph`.

**Limites :** les multigraphes NetworkX sont importables uniquement s'ils ne contiennent pas d'arêtes parallèles. Un attribut utilisateur d'arête nommé `weight` est refusé à l'exportation pour éviter un conflit avec le poids ShapeIt.

## 3. NumPy

Les fonctions `to_numpy()` et `from_numpy()` utilisent une matrice d'adjacence pondérée de taille N × N, où N est le nombre de sommets. La liste `nodes` indique l'ordre des sommets dans la matrice.

```python
from pdl_graph import Graph
from pdl_graph.converters import to_numpy, from_numpy

g = Graph(directed=True)
g.add_edge("A", "B", weight=0, sign="-", edge_type="relation")
g.set_node_attribute("A", "age", 23)
g.add_node("C")  # sommet isolé

nodes, matrix, mask, metadata = to_numpy(
    g, return_mask=True, return_metadata=True
)
new_graph = from_numpy(nodes, matrix, edge_mask=mask, metadata=metadata)

assert new_graph.directed
assert new_graph.has_edge("A", "B")
assert new_graph.get_edge_weight("A", "B") == 0
assert new_graph.get_edge_sign("A", "B") == "-"
```

### Masque de présence

Une valeur nulle dans la matrice peut correspondre à une absence d'arête ou à une arête de poids zéro. Le masque booléen permet de distinguer ces deux situations.

| Situation | Matrice | Masque |
|---|---:|---|
| Absence d'arête | 0 | False |
| Arête de poids nul | 0 | True |
| Arête de poids 3 | 3 | True |

### Métadonnées optionnelles

Avec `return_metadata=True`, la conversion sauvegarde l'orientation, les attributs des sommets et des arêtes ainsi que les signes et les types (`shapeit_extras`). Ces informations peuvent être restaurées en passant `metadata` à `from_numpy()`.

| Options de `to_numpy()` | Valeurs retournées |
|---|---|
| Aucune | `nodes, matrix` |
| `return_mask=True` | `nodes, matrix, mask` |
| `return_metadata=True` | `nodes, matrix, metadata` |
| Les deux options | `nodes, matrix, mask, metadata` |

**Limites :** sans masque, les arêtes de poids zéro ne sont pas reconstruites. Sans métadonnées, les attributs, signes et types personnalisés ne sont pas conservés ; l'orientation doit être précisée avec `directed=True` pour un graphe orienté. La matrice utilise `float64`, ce qui peut entraîner une perte de précision pour certains grands entiers. Pour un graphe non orienté, le masque et les poids des arêtes présentes doivent être symétriques.

## 4. PyTorch Geometric — Data

Les fonctions `to_pyg_data()` et `from_pyg_data()` utilisent le format homogène `Data`, dans lequel les sommets partagent un espace d'indices unique.

```python
from pdl_graph import Graph
from pdl_graph.converters import to_pyg_data, from_pyg_data

g = Graph()
g.add_edge("A", "B", weight=3)
g.add_node("C")

data = to_pyg_data(g)
new_graph = from_pyg_data(data)
```

Les arêtes sont représentées par `edge_index`, un tenseur entier de forme `[2, E]`, où E désigne le nombre d'entrées d'arêtes. Chaque colonne contient l'indice de la source puis celui de la destination. Pour un graphe non orienté, chaque arête est représentée dans les deux sens, sauf les boucles.

Dans cet exemple, les sommets A, B et C ont les indices 0, 1 et 2 :

```text
edge_index = [[0, 1],
              [1, 0]]
edge_weight = [3., 3.]
```

| Champ | Rôle |
|---|---|
| `edge_index` | Connexions entre les sommets |
| `edge_weight` | Poids sous forme de tenseur `float64` |
| `num_nodes` | Nombre de sommets, y compris les sommets isolés |
| `node_labels` | Identifiants originaux des sommets |
| `directed` | Orientation du graphe |
| `node_attributes`, `edge_attributes` | Attributs Python |
| `shapeit_weights` | Poids Python originaux, conservés sans conversion flottante |
| `shapeit_extras` | Types des sommets, types et signes des arêtes |

Pour un objet `Data` externe sans labels, les indices numériques sont utilisés comme identifiants. Sans information d'orientation, préciser `from_pyg_data(data, directed=True)` ou `directed=False`. Les poids absents prennent la valeur 1.

## 5. PyTorch Geometric — HeteroData

Les fonctions `to_heterodata()` et `from_heterodata()` permettent de représenter plusieurs types de sommets et de relations.

```python
from pdl_graph import Graph
from pdl_graph.converters import to_heterodata, from_heterodata

g = Graph(directed=True)
g.add_node("Alice", node_type="personne")
g.add_node("Google", node_type="entreprise")
g.add_edge("Alice", "Google", weight=2, edge_type="travaille_pour")
g.set_node_attribute("Alice", "age", 23)

data = to_heterodata(g)
new_graph = from_heterodata(data)

assert new_graph.get_node_type("Alice") == "personne"
assert new_graph.get_edge_type("Alice", "Google") == "travaille_pour"
```

### Organisation des données

Les sommets sont regroupés par type. Chaque type possède ses propres indices locaux. Une catégorie d'arêtes est identifiée par un triplet `(type_source, relation, type_destination)`.

Dans l'exemple :

```python
data["personne"].node_labels       # ["Alice"]
data["entreprise"].node_labels    # ["Google"]
data["personne", "travaille_pour", "entreprise"].edge_index
# tensor([[0], [0]])
```

Les deux indices 0 désignent des sommets différents, car ils appartiennent à deux types distincts. Lors de la conversion inverse, un dictionnaire associe chaque couple `(type, indice_local)` au sommet correspondant.

### Types et attributs

La conversion utilise l'attribut `type` du sommet et l'attribut `relation` de l'arête lorsqu'ils sont présents. Sinon, elle utilise `Graph.node_types` et `Graph.edge_types`. Dans un graphe ShapeIt standard, le type par défaut est `"default"`.

Les champs `shapeit_type_present` et `shapeit_relation_present` permettent de distinguer un type interne d'un attribut utilisateur explicitement présent. Les signes et les types sont également sauvegardés dans `shapeit_extras`.

Pour un `HeteroData` externe dépourvu de labels, ShapeIt génère des identifiants `(type, indice_local)` afin d'éviter les collisions entre types. Si l'orientation est absente, elle doit être précisée explicitement.

## 6. Conservation des données et limites

Une conversion aller-retour (round-trip) consiste à exporter un graphe puis à le réimporter. La conservation dépend du format choisi et des métadonnées disponibles.

| Format | Données conservées | Limites et conditions |
|---|---|---|
| NetworkX | Structure, orientation, poids, attributs, types et signes via `shapeit_extras`. | Arêtes parallèles refusées ; conflit avec un attribut utilisateur `weight`. |
| NumPy | Liste des sommets, matrice des poids ; masque et métadonnées optionnels. | Masque nécessaire pour les poids nuls ; métadonnées nécessaires pour les attributs, signes et types ; précision limitée par `float64`. |
| PyG `Data` | Structure, labels, orientation, poids originaux, attributs, signes et types via les métadonnées. | Attributs Python non transformés automatiquement en tenseurs de caractéristiques. |
| PyG `HeteroData` | Groupes de sommets et d'arêtes, indices locaux, labels, orientation, poids, attributs, signes et types. | Même limite sur les attributs Python ; plusieurs arêtes distinctes entre les mêmes sommets dans un même sens ne sont pas représentables par ShapeIt. |

### Arêtes parallèles

ShapeIt ne représente qu'une arête par paire de sommets dans un même sens. Les conversions NetworkX refusent les arêtes parallèles. Les conversions inverses PyG ignorent les entrées répétées de même poids et mêmes attributs, mais refusent les poids ou attributs contradictoires. Il ne faut donc pas considérer ces conversions comme une prise en charge complète des multigraphes, notamment lorsque plusieurs relations relient les mêmes sommets.

### Utilisation en apprentissage automatique

Les attributs personnalisés sont conservés comme métadonnées Python. Ils ne sont pas automatiquement transformés en caractéristiques numériques `x` ou `edge_attr` pour les modèles de machine learning. Un encodage adapté doit être réalisé séparément si nécessaire.

Les métadonnées ShapeIt servent à la reconstruction fidèle des graphes exportés. Si elles sont supprimées ou si les données PyG sont modifiées indépendamment de ces métadonnées, la reconstruction peut ne plus refléter les modifications attendues. En particulier, `shapeit_weights` est prioritaire sur `edge_weight` à l'importation.

## 7. Démonstration et tests

Depuis la racine du dépôt :

```bash
python examples/sprint4_integration_demo.py
```

La démonstration construit un graphe enrichi avec des sommets isolés, des poids, des signes, des types et des attributs. Elle illustre les algorithmes ShapeIt, un calcul matriciel NumPy et les conversions PyG `Data` / `HeteroData`. NetworkX est également utilisé pour calculer PageRank lorsqu'il est installé.

NumPy est nécessaire à la démonstration. Les étapes NetworkX et PyG sont ignorées lorsque les dépendances correspondantes ne sont pas disponibles.

Pour lancer les tests d'intégration :

```bash
python -m pytest tests/test_sprint4_integration.py -q
```

Pour lancer toute la suite de tests :

```bash
python -m pytest -q
```

Les tests PyG utilisent des doubles de test lorsque les dépendances facultatives sont absentes ; un test supplémentaire utilise les objets réels lorsqu'elles sont disponibles.

Voir également le [README du projet](../README.md) et la [documentation de visualisation](visualization.md).
