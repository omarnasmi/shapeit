"""Démonstration interactive de ShapeIt.

Lancer depuis la racine du dépôt :

    python demo.py

Une seule fenêtre Matplotlib permet de parcourir les démonstrations
avec les boutons Précédent / Suivant.
"""

import textwrap

import matplotlib.pyplot as plt
from matplotlib.widgets import Button

from pdl_graph import Graph, draw_graph


def page(
    sprint,
    titre,
    graphe,
    resultats,
    **options,
):
    """Préparer une page de démonstration."""
    return {
        "sprint": sprint,
        "titre": titre,
        "graphe": graphe,
        "resultats": resultats,
        "options": options,
    }


def construire_pages():
    """Construire toutes les démonstrations ShapeIt."""

    pages = []

    # =========================================================
    # SPRINT 1
    # =========================================================

    base = Graph()

    base.add_node("A")
    base.add_node("B")

    base.add_edge(
        "A",
        "B",
    )

    base.add_edge(
        "B",
        "C",
    )

    pages.append(
        page(
            1,
            "Création d'un graphe",
            base,
            [
                f"Liste d'adjacence : {base}",
                f"Sommets : {list(base.adjacency)}",
                f"Arêtes : {base.edges()}",
                f"Voisins de B : {base.neighbors('B')}",
                f"Arête A-B présente : {base.has_edge('A', 'B')}",
                f"Arête A-C présente : {base.has_edge('A', 'C')}",
            ],
            layout="spring",
        )
    )

    base_modifie = Graph()

    base_modifie.add_edge(
        "A",
        "B",
    )

    base_modifie.add_edge(
        "B",
        "C",
    )

    base_modifie.remove_edge(
        "A",
        "B",
    )

    base_modifie.remove_node(
        "C"
    )

    pages.append(
        page(
            1,
            "Suppression d'une arête et d'un sommet",
            base_modifie,
            [
                "Départ : arêtes A-B et B-C.",
                "Suppression de A-B puis du sommet C.",
                f"Liste finale : {base_modifie}",
            ],
            layout="spring",
        )
    )

    direction = Graph(
        directed=True
    )

    direction.add_edge(
        "A",
        "B",
    )

    direction.add_edge(
        "B",
        "C",
    )

    pages.append(
        page(
            1,
            "Graphe orienté",
            direction,
            [
                f"Arcs : {direction.edges()}",
                f"A vers B : {direction.has_edge('A', 'B')}",
                f"B vers A : {direction.has_edge('B', 'A')}",
                "Les flèches indiquent le sens des relations.",
            ],
            layout="spring",
        )
    )

    # =========================================================
    # SPRINT 2
    # =========================================================

    analyse = Graph()

    analyse.add_edge(
        "A",
        "B",
    )

    analyse.add_edge(
        "A",
        "C",
    )

    analyse.add_edge(
        "B",
        "D",
    )

    sommets, matrice = (
        analyse.adjacency_matrix()
    )

    pages.append(
        page(
            2,
            "Analyse du graphe",
            analyse,
            [
                f"Degré de A : {analyse.degree('A')}",
                f"Degré de B : {analyse.degree('B')}",
                f"Densité : {analyse.density():.2f}",
                f"Ordre de la matrice : {sommets}",
                *[
                    f"{sommet} : {ligne}"
                    for sommet, ligne
                    in zip(
                        sommets,
                        matrice,
                    )
                ],
            ],
            layout="spring",
        )
    )

    groupes = Graph()

    groupes.add_edge(
        "A",
        "B",
    )

    groupes.add_edge(
        "B",
        "C",
    )

    groupes.add_edge(
        "D",
        "E",
    )

    groupes.add_node(
        "F"
    )

    composantes = (
        groupes.connected_components()
    )

    pages.append(
        page(
            2,
            "Composantes connexes",
            groupes,
            [
                f"Nombre de composantes : {len(composantes)}",
                f"Composantes : {[sorted(c) for c in composantes]}",
                "Chaque couleur représente une composante.",
            ],
            layout="spring",
            highlight={
                "tab:blue": [
                    "A",
                    "B",
                    "C",
                ],
                "tab:orange": [
                    "D",
                    "E",
                ],
                "lightgray": [
                    "F",
                ],
            },
        )
    )

    oriente = Graph(
        directed=True
    )

    oriente.add_edge(
        "A",
        "B",
    )

    oriente.add_edge(
        "B",
        "C",
    )

    oriente.add_edge(
        "C",
        "A",
    )

    oriente.add_edge(
        "C",
        "D",
    )

    oriente.add_node(
        "E"
    )

    faibles = (
        oriente.connected_components()
    )

    fortes = (
        oriente.strongly_connected_components()
    )

    pages.append(
        page(
            2,
            "Analyse d'un graphe orienté",
            oriente,
            [
                f"Arcs : {oriente.edges()}",
                f"Densité : {oriente.density():.2f}",
                f"Composantes faibles : {[sorted(c) for c in faibles]}",
                f"Composantes fortes : {[sorted(c) for c in fortes]}",
            ],
            layout="spring",
            highlight={
                "tab:blue": [
                    "A",
                    "B",
                    "C",
                ],
                "tab:orange": [
                    "D",
                ],
                "lightgray": [
                    "E",
                ],
            },
        )
    )

    # =========================================================
    # SPRINT 3 - BFS / DFS / RANDOM WALK
    # =========================================================

    parcours = Graph()

    parcours.add_edge(
        "A",
        "B",
    )

    parcours.add_edge(
        "A",
        "C",
    )

    parcours.add_edge(
        "B",
        "D",
    )

    parcours.add_edge(
        "B",
        "E",
    )

    bfs = parcours.bfs(
        "A"
    )

    dfs = parcours.dfs(
        "A"
    )

    marche = parcours.random_walk(
        "A",
        5,
        seed=42,
    )

    pages.append(
        page(
            3,
            "Parcours en largeur - BFS",
            parcours,
            [
                "Sommet de départ : A",
                f"Ordre : {' -> '.join(map(str, bfs))}",
                "BFS explore le graphe niveau par niveau.",
            ],
            layout="spring",
            visit_order=bfs,
        )
    )

    pages.append(
        page(
            3,
            "Parcours en profondeur - DFS",
            parcours,
            [
                "Sommet de départ : A",
                f"Ordre : {' -> '.join(map(str, dfs))}",
                "DFS explore une branche en profondeur avant de revenir.",
            ],
            layout="spring",
            visit_order=dfs,
        )
    )

    pages.append(
        page(
            3,
            "Marche aléatoire",
            parcours,
            [
                "Départ : A",
                "Nombre de pas : 5",
                "Graine : 42",
                f"Trajet : {' -> '.join(map(str, marche))}",
            ],
            layout="spring",
            walk=marche,
        )
    )

    # =========================================================
    # SPRINT 3 - BELLMAN-FORD
    # =========================================================

    pondere = Graph()

    pondere.add_edge(
        "A",
        "B",
        4,
    )

    pondere.add_edge(
        "A",
        "C",
        2,
    )

    pondere.add_edge(
        "C",
        "B",
        1,
    )

    pondere.add_edge(
        "B",
        "D",
        3,
    )

    pondere.add_edge(
        "C",
        "D",
        7,
    )

    chemin, distance = (
        pondere.shortest_path(
            "A",
            "D",
        )
    )

    pages.append(
        page(
            3,
            "Bellman-Ford - plus court chemin",
            pondere,
            [
                "Départ : A",
                "Arrivée : D",
                f"Chemin : {' -> '.join(map(str, chemin))}",
                f"Distance totale : {distance}",
                "Les nombres indiquent les poids des arêtes.",
            ],
            layout="spring",
            show_weights=True,
            highlight_edges=list(
                zip(
                    chemin,
                    chemin[1:],
                )
            ),
            total_distance=distance,
        )
    )

    negatif = Graph(
        directed=True
    )

    negatif.add_edge(
        "A",
        "B",
        4,
    )

    negatif.add_edge(
        "A",
        "C",
        5,
    )

    negatif.add_edge(
        "B",
        "C",
        -2,
    )

    negatif.add_edge(
        "C",
        "D",
        3,
    )

    chemin_negatif, distance_negative = (
        negatif.shortest_path(
            "A",
            "D",
        )
    )

    pages.append(
        page(
            3,
            "Bellman-Ford - poids négatif",
            negatif,
            [
                "Le graphe contient l'arête B -> C de poids -2.",
                f"Chemin : {' -> '.join(map(str, chemin_negatif))}",
                f"Distance totale : {distance_negative}",
                "Bellman-Ford peut utiliser des poids négatifs.",
            ],
            layout="spring",
            show_weights=True,
            highlight_edges=list(
                zip(
                    chemin_negatif,
                    chemin_negatif[1:],
                )
            ),
            total_distance=distance_negative,
        )
    )

    # =========================================================
    # SPRINT 3 - COLORATION
    # =========================================================

    coloration = Graph()

    coloration.add_edge(
        "A",
        "B",
    )

    coloration.add_edge(
        "B",
        "C",
    )

    coloration.add_edge(
        "C",
        "A",
    )

    coloration.add_edge(
        "C",
        "D",
    )

    coloration.add_edge(
        "E",
        "F",
    )

    coloration.add_node(
        "G"
    )

    couleurs = (
        coloration.graph_coloring()
    )

    palette = [
        "tab:blue",
        "tab:orange",
        "tab:green",
        "tab:red",
        "tab:purple",
        "tab:brown",
    ]

    couleurs_visuelles = {
        sommet: palette[
            couleur
            % len(palette)
        ]
        for sommet, couleur
        in couleurs.items()
    }

    pages.append(
        page(
            3,
            "Coloration des sommets",
            coloration,
            [
                f"Coloration : {couleurs}",
                f"Nombre de couleurs : {len(set(couleurs.values()))}",
                "Deux sommets adjacents ont des couleurs différentes.",
            ],
            layout="spring",
            node_color=couleurs_visuelles,
        )
    )

    # =========================================================
    # SPRINT 4 - GRAPHES SIGNÉS
    # =========================================================

    signed = Graph()

    signed.add_edge(
    "Alice",
    "Bob",
    weight=3,
    sign="+",
)

    signed.add_edge(
    "Alice",
    "Charlie",
    weight=5,
    sign="-",
)

    signed.add_edge(
    "Bob",
    "Charlie",
)

    pages.append(
    page(
        4,
        "Graphes signés",
        signed,
        [
            "Un signe décrit la nature de la relation.",
            "",
            f"Alice - Bob : +  (poids = {signed.get_edge_weight('Alice', 'Bob')})",
            f"Alice - Charlie : -  (poids = {signed.get_edge_weight('Alice', 'Charlie')})",
            f"Bob - Charlie : +  (signe par défaut, poids = {signed.get_edge_weight('Bob', 'Charlie')})",
            "",
            "+ = relation positive",
            "- = relation négative",
            "",
            "Le signe et le poids sont deux informations indépendantes.",
        ],
        layout="spring",
        show_weights=True,
        highlight={
            "tab:green": [
                "Bob",
            ],
            "tab:red": [
                "Charlie",
            ],
            "tab:blue": [
                "Alice",
            ],
        },
    )
)

    # On modifie le signe Alice-Bob.
    signed_modifie = Graph()

    signed_modifie.add_edge(
    "Alice",
    "Bob",
    weight=3,
    sign="+",
)

    signed_modifie.add_edge(
    "Alice",
    "Charlie",
    weight=5,
    sign="-",
)

    signed_modifie.add_edge(
    "Bob",
    "Charlie",
)

    ancien_signe = signed_modifie.get_edge_sign(
    "Alice",
    "Bob",
)

    signed_modifie.set_edge_sign(
    "Alice",
    "Bob",
    "-",
)

    nouveau_signe = signed_modifie.get_edge_sign(
    "Alice",
    "Bob",
)

    pages.append(
    page(
        4,
        "Modification d'un signe",
        signed_modifie,
        [
            "Modification de la relation Alice - Bob.",
            "",
            f"Avant : {ancien_signe}",
            f"Après : {nouveau_signe}",
            "",
            f"Sens Alice -> Bob : {signed_modifie.get_edge_sign('Alice', 'Bob')}",
            f"Sens Bob -> Alice : {signed_modifie.get_edge_sign('Bob', 'Alice')}",
            "",
            "Dans un graphe non orienté, le signe reste identique dans les deux sens.",
            "",
            f"Le poids reste {signed_modifie.get_edge_weight('Alice', 'Bob')} : modifier le signe ne modifie pas le poids.",
        ],
        layout="spring",
        highlight={
            "tab:blue": [
                "Alice",
                "Bob",
            ],
            "lightgray": [
                "Charlie",
            ],
        },
    )
)

    # =========================================================
    # SPRINT 4 - GRAPHES HÉTÉROGÈNES
    # =========================================================

    hetero = Graph(
        directed=True
    )

    hetero.add_node(
        "Alice",
        node_type="student",
    )

    hetero.add_node(
        "Bob",
        node_type="student",
    )

    hetero.add_node(
        "Python",
        node_type="course",
    )

    hetero.add_node(
        "Virgile",
        node_type="teacher",
    )

    hetero.add_edge(
        "Alice",
        "Python",
        edge_type="follows",
    )

    hetero.add_edge(
        "Bob",
        "Python",
        edge_type="follows",
    )

    hetero.add_edge(
        "Virgile",
        "Python",
        edge_type="teaches",
    )

    hetero.add_edge(
        "Alice",
        "Bob",
        weight=3,
        sign="+",
        edge_type="knows",
    )

    couleurs_types = {
        "Alice": "tab:blue",
        "Bob": "tab:blue",
        "Python": "tab:orange",
        "Virgile": "tab:green",
    }

    pages.append(
        page(
            4,
            "Graphe hétérogène - types de sommets",
            hetero,
            [
                f"Alice : {hetero.get_node_type('Alice')}",
                f"Bob : {hetero.get_node_type('Bob')}",
                f"Python : {hetero.get_node_type('Python')}",
                f"Virgile : {hetero.get_node_type('Virgile')}",
                f"Étudiants : {hetero.nodes_by_type('student')}",
                "Bleu = étudiant, orange = cours, vert = enseignant.",
            ],
            layout="spring",
            node_color=couleurs_types,
            show_weights=True,
        )
    )

    pages.append(
        page(
            4,
            "Graphe hétérogène - types de relations",
            hetero,
            [
                f"Alice -> Python : {hetero.get_edge_type('Alice', 'Python')}",
                f"Bob -> Python : {hetero.get_edge_type('Bob', 'Python')}",
                f"Virgile -> Python : {hetero.get_edge_type('Virgile', 'Python')}",
                f"Alice -> Bob : {hetero.get_edge_type('Alice', 'Bob')}",
                f"Relations follows : {hetero.edges_by_type('follows')}",
            ],
            layout="spring",
            node_color=couleurs_types,
            show_weights=True,
        )
    )

    # Modification des types
    import copy
    hetero = copy.deepcopy(hetero)
    hetero.set_node_type(
        "Alice",
        "master_student",
    )

    hetero.set_edge_type(
        "Alice",
        "Bob",
        "friend",
    )

    pages.append(
        page(
            4,
            "Modification des types",
            hetero,
            [
                f"Nouveau type de Alice : {hetero.get_node_type('Alice')}",
                f"Nouveau type Alice -> Bob : {hetero.get_edge_type('Alice', 'Bob')}",
                f"Poids Alice -> Bob : {hetero.get_edge_weight('Alice', 'Bob')}",
                f"Signe Alice -> Bob : {hetero.get_edge_sign('Alice', 'Bob')}",
                "Le type, le poids et le signe sont indépendants.",
            ],
            layout="spring",
            node_color=couleurs_types,
            show_weights=True,
        )
    )


    # =========================================================
    # SPRINT 4 - ATTRIBUTS ET CONVERSIONS (ajout MAR-80 / MAR-65)
    # Les 17 pages précédentes, notamment celles du binôme, sont conservées.
    # =========================================================
    from pdl_graph.converters import (
        to_networkx, from_networkx, to_numpy, from_numpy,
        to_pyg_data, from_pyg_data, to_heterodata, from_heterodata,
    )

    attributs = Graph(directed=True)
    attributs.add_edge("Alice", "Google", weight=2)
    attributs.add_node("Bob")
    attributs.set_node_attribute("Alice", "type", "personne")
    attributs.set_node_attribute("Alice", "age", 22)
    attributs.set_node_attribute("Bob", "type", "personne")
    attributs.set_node_attribute("Google", "type", "entreprise")
    attributs.set_edge_attribute("Alice", "Google", "relation", "travaille_pour")
    attributs.set_edge_attribute("Alice", "Google", "depuis", 2024)

    pages.append(page(4, "Attributs des sommets et des arêtes", attributs, [
        "Les sommets et les arêtes portent des informations supplémentaires.",
        f"Alice : {attributs.node_attributes['Alice']}",
        f"Bob : {attributs.node_attributes['Bob']}",
        f"Google : {attributs.node_attributes['Google']}",
        f"Alice -> Google : {attributs.edge_attributes[('Alice', 'Google')]}",
        f"Poids de la relation : {attributs.get_edge_weight('Alice', 'Google')}",
    ], layout="spring", show_weights=True))

    def identiques(a, b):
        """Comparer les données de ShapeIt après l'aller-retour, sans résultat forcé."""
        if a.directed != b.directed or set(a.adjacency) != set(b.adjacency):
            return False
        if set(a.edges()) != set(b.edges()):
            return False
        for n in a.adjacency:
            if (set(a.neighbors(n)) != set(b.neighbors(n))
                    or a.node_attributes.get(n, {}) != b.node_attributes.get(n, {})
                    or a.node_types.get(n) != b.node_types.get(n)):
                return False
        for u, v in a.edges():
            if (a.get_edge_weight(u, v) != b.get_edge_weight(u, v)
                    or a.edge_attributes.get((u, v), {}) != b.edge_attributes.get((u, v), {})
                    or a.edge_types.get((u, v)) != b.edge_types.get((u, v))
                    or a.signs.get((u, v)) != b.signs.get((u, v))):
                return False
        return True

    def ajouter_conversion(titre, graphe, calcul, fonction_aller, fonction_retour, explication):
        """Exécuter une vraie conversion; afficher ce qu'elle renvoie réellement."""
        try:
            details, reconstruit = calcul()
            ok = identiques(graphe, reconstruit)
            verdict = ("DONNÉES CONSERVÉES" if ok else "DONNÉES DIFFÉRENTES")
        except (ImportError, ModuleNotFoundError) as err:
            details = ["Dépendance externe indisponible :", str(err)]
            verdict = "CONVERSION NON EXÉCUTÉE"
        except Exception as err:
            details = [f"Échec : {type(err).__name__}", str(err)]
            verdict = "CONVERSION EN ÉCHEC"
        element = page(4, titre, graphe, [], layout="spring", show_weights=True)
        element["conversion"] = {
            "aller": fonction_aller,
            "retour": fonction_retour,
            "explication": explication,
            "details": details,  # Toutes les valeurs viennent du résultat réel de calcul().
            "verdict": verdict,
        }
        pages.append(element)

    def exemple_networkx():
        nx = to_networkx(attributs)
        details = [
            f"Objet NetworkX : {type(nx).__name__}",
            f"Orienté : {nx.is_directed()}",
            f"Sommets : {list(nx.nodes)}",
            f"Alice : {dict(nx.nodes['Alice'])}",
            f"Arête Alice -> Google : {dict(nx.edges['Alice', 'Google'])}",
        ]
        return details, from_networkx(nx)

    ajouter_conversion(
        "Interopérabilité - NetworkX", attributs, exemple_networkx,
        "to_networkx(graphe)", "from_networkx(nx_graphe)",
        "Graph/DiGraph de NetworkX, avec sommets, arêtes et attributs.",
    )

    zero = Graph()
    zero.add_edge("A", "B", weight=0)
    zero.add_edge("B", "C", weight=3)
    zero.add_node("D")
    zero.set_node_attribute("A", "couleur", "rouge")
    zero.set_edge_attribute("A", "B", "relation", "ami")

    def exemple_numpy():
        noms, matrice, masque, metadata = to_numpy(
            zero, return_mask=True, return_metadata=True)
        details = [f"Ordre des sommets : {noms}", "Matrice des poids :"]
        details.extend("  " + str([int(x) if x.is_integer() else x for x in ligne])
                       for ligne in matrice.tolist())
        details.append("Masque (1 = arête existante) :")
        details.extend("  " + str([int(x) for x in ligne]) for ligne in masque.tolist())
        details.append(f"Attributs de A : {metadata['node_attributes']['A']}")
        reconstruit = from_numpy(noms, matrice, edge_mask=masque, metadata=metadata)
        return details, reconstruit

    ajouter_conversion(
        "Interopérabilité - NumPy", zero, exemple_numpy,
        "to_numpy(g, return_mask=True, return_metadata=True)",
        "from_numpy(noms, matrice, edge_mask=masque, metadata=meta)",
        "La matrice contient les poids ; le masque distingue poids 0 et absence d’arête.",
    )

    def exemple_pyg():
        data = to_pyg_data(zero)
        details = [
            f"Objet PyG : {type(data).__name__}",
            f"Noms : {data.node_labels}",
            f"Nombre de sommets : {data.num_nodes}",
            f"edge_index : {data.edge_index.tolist()}",
            f"edge_weight : {data.edge_weight.tolist()}",
            f"Attributs de A : {data.node_attributes[0]}",
        ]
        return details, from_pyg_data(data)

    ajouter_conversion(
        "Interopérabilité - PyG Data", zero, exemple_pyg,
        "to_pyg_data(graphe)", "from_pyg_data(data)",
        "edge_index relie les indices ; edge_weight donne les poids dans le même ordre.",
    )

    def exemple_heterodata():
        data = to_heterodata(attributs)
        details = [
            f"Objet PyG : {type(data).__name__}",
            f"Types de sommets : {data.node_types}",
        ]
        for node_type in data.node_types:
            details.append(f"{node_type} : {data[node_type].node_labels}")
        for kind in data.edge_types:
            store = data[kind]
            details.extend([
                f"Relation : {kind}",
                f"edge_index : {store.edge_index.tolist()}",
                f"poids : {store.edge_weight.tolist()}",
            ])
        return details, from_heterodata(data)

    ajouter_conversion(
        "Interopérabilité - PyG HeteroData", attributs, exemple_heterodata,
        "to_heterodata(graphe)", "from_heterodata(data)",
        "Types et relations regroupés ; chaque type possède ses indices locaux.",
    )

    # SPRINT 4 - VISUALISATION DES GRAPHES ENRICHIS (MAR-43)
    enrichi = Graph(directed=True)
    enrichi.add_node("Alice", node_type="student")
    enrichi.add_node("Bob", node_type="student")
    enrichi.add_node("Python", node_type="course")
    enrichi.add_node("Virgile", node_type="teacher")
    enrichi.add_node("Salle B", node_type="room")
    enrichi.set_node_attribute("Alice", "niveau", "M1")
    enrichi.set_node_attribute("Virgile", "dept", "Info")
    enrichi.add_edge("Alice", "Python", weight=2, sign="+", edge_type="follows")
    enrichi.add_edge("Bob", "Python", weight=1, sign="-", edge_type="drops")
    enrichi.add_edge("Virgile", "Python", weight=4, sign="+", edge_type="teaches")
    enrichi.add_edge("Alice", "Bob", weight=3, sign="+", edge_type="knows")
    enrichi.set_edge_attribute("Alice", "Bob", "depuis", 2024)

    pages.append(
        page(
            4,
            "Graphe enrichi (Sprint 4)",
            enrichi,
            [
                "Couleurs automatiques par type de sommet.",
                "Signes : vert plein (+) et rouge pointillé (-).",
                "Types de relations, poids et attributs affichés.",
                "Le sommet isolé (Salle B) reste affiché sans arête.",
            ],
            layout="spring",
            show_weights=True,
            show_attributes=True,
        )
    )

    return pages


def lancer_diaporama(
    pages,
):
    """Afficher les pages dans une seule fenêtre."""

    if not pages:
        return

    fig = plt.figure(
        figsize=(
            14,
            8.5,
        ),
        facecolor="#f8fafc",
    )

    if (
        getattr(
            fig.canvas,
            "manager",
            None,
        )
        is not None
    ):
        fig.canvas.manager.set_window_title(
            "ShapeIt - Démonstration"
        )

    graph_ax = fig.add_axes(
        [
            0.045,
            0.18,
            0.46,
            0.70,
        ]
    )

    explanation_ax = fig.add_axes(
        [
            0.535,
            0.18,
            0.425,
            0.70,
        ]
    )

    previous_ax = fig.add_axes(
        [
            0.32,
            0.04,
            0.15,
            0.065,
        ]
    )

    next_ax = fig.add_axes(
        [
            0.53,
            0.04,
            0.15,
            0.065,
        ]
    )

    previous_button = Button(
        previous_ax,
        "◀ Précédent",
    )

    next_button = Button(
        next_ax,
        "Suivant ▶",
    )

    state = {
        "index": 0
    }

    def nettoyer_panneau(
        ax,
    ):
        ax.clear()

        ax.set_facecolor(
            "#ffffff"
        )

        ax.set_xlim(
            0,
            1,
        )

        ax.set_ylim(
            0,
            1,
        )

        ax.set_xticks(
            []
        )

        ax.set_yticks(
            []
        )

    def afficher_conversion(item):
        """Expliquer l'aller-retour et montrer des données externes réellement lues."""
        nettoyer_panneau(explanation_ax)
        info = item["conversion"]

        def ecrire(y, texte, taille=9.0, couleur="#334155", gras=False,
                   largeur=61, pas=0.034):
            for ligne in (textwrap.wrap(str(texte), width=largeur,
                                          break_long_words=False,
                                          break_on_hyphens=False) or [""]):
                explanation_ax.text(
                    0.055, y, ligne, fontsize=taille, color=couleur,
                    va="top", transform=explanation_ax.transAxes,
                    fontweight="bold" if gras else "normal",
                )
                y -= pas
            return y

        ecrire(0.955, "SPRINT 4  •  INTEROPÉRABILITÉ", 10.5, "#1d4ed8", True)
        ecrire(0.889, item["titre"], 14.2, "#0f172a", True)

        ecrire(0.815, "1. CONVERTIR SHAPEIT", 10.4, "#1d4ed8", True)
        y = ecrire(0.769, info["aller"], 8.3, largeur=69, pas=0.031)
        y = ecrire(y - 0.008, info["explication"], 8.6, largeur=65, pas=0.031)

        y -= 0.016
        y = ecrire(y, "2. DONNÉES LUES DANS LA BIBLIOTHÈQUE EXTERNE",
                   9.5, "#1d4ed8", True, largeur=65, pas=0.034) - 0.007
        for detail in info["details"]:
            y = ecrire(y, detail, 8.0, largeur=76, pas=0.026) - 0.003

        # Le bloc de retour reste sous les données, sans jamais afficher
        # un succès inventé si une conversion n'a pas pu être effectuée.
        y -= 0.019
        if y < 0.112:
            y = 0.112
        y = ecrire(y, "3. RECONSTRUIRE DANS SHAPEIT", 10.4, "#1d4ed8", True)
        y = ecrire(y - 0.006, info["retour"], 8.2, largeur=73, pas=0.028)
        color = "#15803d" if info["verdict"] == "DONNÉES CONSERVÉES" else "#b91c1c"
        ecrire(y - 0.006, "Comparaison au graphe initial : " + info["verdict"],
               8.6, color, True, largeur=72, pas=0.03)

    def afficher_texte(
        item,
    ):
        nettoyer_panneau(
            explanation_ax
        )

        explanation_ax.text(
            0.06,
            0.94,
            f"SPRINT {item['sprint']}",
            fontsize=11,
            fontweight="bold",
            color="#1d4ed8",
            va="top",
        )

        explanation_ax.text(
            0.06,
            0.86,
            item["titre"],
            fontsize=15,
            fontweight="bold",
            color="#0f172a",
            va="top",
        )

        y = 0.73

        for resultat in (
            item["resultats"]
        ):
            lignes = textwrap.wrap(
                str(resultat),
                width=62 if item.get("conversion") else 48,
                break_long_words=False,
                break_on_hyphens=False,
            )

            for ligne in lignes:
                explanation_ax.text(
                    0.06,
                    y,
                    ligne,
                    fontsize=8.7 if item.get("conversion") else 10,
                    color="#334155",
                    va="top",
                )

                y -= 0.035 if item.get("conversion") else 0.047

            y -= 0.009 if item.get("conversion") else 0.025

    def afficher():
        index = state[
            "index"
        ]

        item = pages[
            index
        ]

        graph_ax.clear()

        graph_ax.set_xlim(
            -1.8,
            1.8,
        )

        graph_ax.set_ylim(
            -1.5,
            1.5,
        )

        graph_ax.set_facecolor(
            "#f8fafc"
        )

        draw_graph(
            item["graphe"],
            ax=graph_ax,
            show=False,
            **item["options"],
        )

        if isinstance(item.get("conversion"), dict):
            afficher_conversion(item)
        else:
            afficher_texte(item)

        fig.suptitle(
            (
                "ShapeIt - Démonstration"
                f"   •   {index + 1} / {len(pages)}"
            ),
            fontsize=16,
            fontweight="bold",
            color="#0f172a",
            y=0.97,
        )

        fig.canvas.draw_idle()

    def previous(
        _event,
    ):
        if state["index"] > 0:
            state[
                "index"
            ] -= 1

            afficher()

    def following(
        _event,
    ):
        if (
            state["index"]
            < len(pages) - 1
        ):
            state[
                "index"
            ] += 1

            afficher()

    def keyboard(
        event,
    ):
        if event.key in (
            "right",
            "space",
            "pagedown",
        ):
            following(
                event
            )

        elif event.key in (
            "left",
            "pageup",
        ):
            previous(
                event
            )

    previous_button.on_clicked(
        previous
    )

    next_button.on_clicked(
        following
    )

    fig.canvas.mpl_connect(
        "key_press_event",
        keyboard,
    )

    # Garde les références vivantes.
    fig._shapeit_ui = (
        previous_button,
        next_button,
        previous,
        following,
        afficher,
    )

    afficher()

    plt.show()


def main():
    pages = construire_pages()

    print(
        f"{len(pages)} démonstrations disponibles."
    )

    print(
        "Utilise Précédent / Suivant "
        "ou les flèches du clavier."
    )

    lancer_diaporama(
        pages
    )


if __name__ == "__main__":
    main()