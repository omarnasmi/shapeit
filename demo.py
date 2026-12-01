"""Démonstration interactive de ShapeIt — Sprints 1, 2, 3 et 4.

Lancer depuis la racine du dépôt : python3 demo.py
Une seule fenêtre Matplotlib avec les boutons Précédent / Suivant.
"""

import textwrap

import matplotlib.pyplot as plt
from matplotlib.widgets import Button

from pdl_graph import Graph, draw_graph
from pdl_graph.converters import (
    to_networkx, from_networkx, to_numpy, from_numpy,
    to_pyg_data, from_pyg_data, to_heterodata, from_heterodata,
)


def meme_graphe(original, reconstruit):
    """Comparer la structure, les poids et les attributs d'un aller-retour."""
    if original.directed != reconstruit.directed:
        return False
    if set(original.adjacency) != set(reconstruit.adjacency):
        return False
    for node in original.adjacency:
        if original.node_attributes.get(node, {}) != reconstruit.node_attributes.get(node, {}):
            return False
        if set(original.neighbors(node)) != set(reconstruit.neighbors(node)):
            return False
        for voisin in original.neighbors(node):
            if original.get_edge_weight(node, voisin) != reconstruit.get_edge_weight(node, voisin):
                return False
            if original.edge_attributes.get((node, voisin), {}) != reconstruit.edge_attributes.get((node, voisin), {}):
                return False
    return True


def ajouter_conversion(pages, titre, graphe, convertir, formatter, utilisation):
    """Exécuter la conversion et enregistrer exclusivement les résultats obtenus."""
    erreur = None
    externe = None
    reconstruit = None
    informations = []
    utilisation_reelle = None
    identique = False
    try:
        externe, reconstruit = convertir()
        informations = formatter(externe)
        utilisation_reelle = utilisation(externe)
        identique = meme_graphe(graphe, reconstruit)
    except Exception as exc:
        # Une erreur doit être visible, jamais présentée comme un succès.
        erreur = f"{type(exc).__name__} : {exc}"

    if "Alice" in graphe.adjacency:
        positions = {"Alice": (-1.05, 0.50), "Google": (1.05, 0.50), "Bob": (0.0, -0.75)}
    else:
        positions = {"A": (-1.15, 0.45), "B": (0.0, 0.45),
                     "C": (1.15, 0.45), "D": (0.0, -0.85)}

    item = page(4, titre, graphe, [], positions=positions,
                show_weights=True,
                node_size={"Alice": 47, "Google": 53, "Bob": 42}
                if "Alice" in graphe.adjacency else 38)
    item["technique"] = informations
    item["utilisation"] = utilisation_reelle
    item["conversion_ok"] = identique and erreur is None
    item["erreur_conversion"] = erreur
    pages.append(item)


def page(sprint, titre, graphe, resultats, **options):
    """Décrire une vue sans lancer immédiatement une fenêtre."""
    return {
        "sprint": sprint,
        "titre": titre,
        "graphe": graphe,
        "resultats": resultats,
        "options": options,
    }


def construire_pages():
    """Préparer les exemples et calculer les résultats avec ShapeIt."""
    pages = []

    # SPRINT 1 — Création et manipulation
    base = Graph()
    base.add_node("A")
    base.add_node("B")
    base.add_edge("A", "B")
    base.add_edge("B", "C")
    pages.append(page(
        1, "Création d'un graphe", base,
        [
            f"Liste d'adjacence : {base}",
            f"Sommets : {list(base.adjacency)}",
            f"Arêtes : {base.edges()}",
            f"Voisins de B : {base.neighbors('B')}",
            f"Arête A–B présente : {base.has_edge('A', 'B')}",
            f"Arête A–C présente : {base.has_edge('A', 'C')}",
        ],
    ))

    base_modifie = Graph()
    base_modifie.add_edge("A", "B")
    base_modifie.add_edge("B", "C")
    base_modifie.remove_edge("A", "B")
    base_modifie.remove_node("C")
    pages.append(page(
        1, "Suppression d'une arête et d'un sommet", base_modifie,
        [
            "Départ : arêtes A–B et B–C.",
            "Suppression de A–B, puis du sommet C.",
            f"Liste d'adjacence finale : {base_modifie}",
        ],
    ))

    direction = Graph(directed=True)
    direction.add_edge("A", "B")
    direction.add_edge("B", "C")
    pages.append(page(
        1, "Graphe orienté", direction,
        [
            f"Arcs : {direction.edges()}",
            f"A vers B : {direction.has_edge('A', 'B')}",
            f"B vers A : {direction.has_edge('B', 'A')}",
            "Les flèches indiquent le sens des connexions.",
        ],
    ))

    # SPRINT 2 — Analyse
    analyse = Graph()
    analyse.add_edge("A", "B")
    analyse.add_edge("A", "C")
    analyse.add_edge("B", "D")
    sommets, matrice = analyse.adjacency_matrix()
    degres = [f"Degré de {n} : {analyse.degree(n)}" for n in sommets]
    pages.append(page(
        2, "Degrés, densité et matrice d'adjacence", analyse,
        [
            f"Sommets : {len(sommets)} ; arêtes : {len(analyse.edges())}",
            *degres,
            f"Densité : {analyse.density():.2f}",
            f"Ordre de la matrice : {sommets}",
            *[f"{n} : {ligne}" for n, ligne in zip(sommets, matrice)],
        ],
        layout="spring",
    ))

    groupes = Graph()
    groupes.add_edge("A", "B")
    groupes.add_edge("B", "C")
    groupes.add_edge("D", "E")
    groupes.add_node("F")
    composantes = groupes.connected_components()
    pages.append(page(
        2, "Composantes connexes", groupes,
        [
            f"Nombre de composantes : {len(composantes)}",
            f"Composantes : {[sorted(c) for c in composantes]}",
            "Chaque composante est représentée par une couleur.",
        ],
        layout="spring",
        highlight={
            "tab:blue": ["A", "B", "C"],
            "tab:orange": ["D", "E"],
            "lightgray": ["F"],
        },
    ))

    oriente = Graph(directed=True)
    oriente.add_edge("A", "B")
    oriente.add_edge("B", "C")
    oriente.add_edge("C", "A")
    oriente.add_edge("C", "D")
    oriente.add_node("E")
    fortes = oriente.strongly_connected_components()
    faibles = oriente.connected_components()
    pages.append(page(
        2, "Analyse d'un graphe orienté", oriente,
        [
            f"Arcs : {oriente.edges()}",
            f"Densité : {oriente.density():.2f}",
            f"Composantes faibles : {[sorted(c) for c in faibles]}",
            f"Composantes fortes : {[sorted(c) for c in fortes]}",
            "Les couleurs distinguent les composantes fortes.",
        ],
        layout="spring",
        highlight={
            "tab:blue": ["A", "B", "C"],
            "tab:orange": ["D"],
            "lightgray": ["E"],
        },
    ))

    vide = Graph()
    isole = Graph()
    isole.add_node("X")
    pages.append(page(
        2, "Cas particuliers", isole,
        [
            f"Composantes d'un graphe vide : {vide.connected_components()}",
            f"Densité d'un graphe vide : {vide.density()}",
            f"Degré d'un sommet isolé : {isole.degree('X')}",
            "Le dessin représente ici un sommet sans arête.",
        ],
    ))

    # SPRINT 3 — Parcours et plus court chemin
    parcours = Graph()
    parcours.add_edge("A", "B")
    parcours.add_edge("A", "C")
    parcours.add_edge("B", "D")
    parcours.add_edge("B", "E")
    ordre_bfs = parcours.bfs("A")
    ordre_dfs = parcours.dfs("A")
    marche = parcours.random_walk("A", 5, seed=42)

    pages.append(page(
        3, "Parcours en largeur (BFS)", parcours,
        [
            "Départ : A",
            f"Ordre de visite : {' → '.join(map(str, ordre_bfs))}",
            "Les numéros indiquent l'ordre de découverte.",
            "Il ne s'agit pas nécessairement d'un chemin continu.",
        ],
        layout="spring",
        visit_order=ordre_bfs,
    ))

    pages.append(page(
        3, "Parcours en profondeur (DFS)", parcours,
        [
            "Départ : A",
            f"Ordre de visite : {' → '.join(map(str, ordre_dfs))}",
            "Les numéros indiquent l'ordre de visite.",
        ],
        layout="spring",
        visit_order=ordre_dfs,
    ))

    pages.append(page(
        3, "Marche aléatoire", parcours,
        [
            "Départ : A ; nombre de pas demandé : 5",
            "Graine aléatoire : 42",
            f"Trajet : {' → '.join(map(str, marche))}",
            "Les passages répétés sont conservés.",
            "Les arêtes parcourues sont mises en évidence.",
        ],
        layout="spring",
        walk=marche,
    ))

    pondere = Graph()
    pondere.add_edge("A", "B", 4)
    pondere.add_edge("A", "C", 2)
    pondere.add_edge("C", "B", 1)
    pondere.add_edge("B", "D", 3)
    pondere.add_edge("C", "D", 7)
    pondere.add_edge("D", "E")
    chemin, distance = pondere.shortest_path("A", "D")
    pages.append(page(
        3, "Bellman-Ford — plus court chemin", pondere,
        [
            "Départ : A ; arrivée : D",
            f"Chemin : {' → '.join(map(str, chemin))}",
            f"Distance totale : {distance}",
            "Les nombres indiquent les poids des arêtes.",
            "Le chemin choisi est mis en évidence en vert.",
            "Poids par défaut de D–E : 1",
        ],
        layout="spring",
        show_weights=True,
        highlight_edges=list(zip(chemin, chemin[1:])),
        total_distance=distance,
    ))

    negatif = Graph(directed=True)
    negatif.add_edge("A", "B", 4)
    negatif.add_edge("A", "C", 5)
    negatif.add_edge("B", "C", -2)
    chemin_negatif, distance_negative = negatif.shortest_path("A", "C")
    pages.append(page(
        3, "Bellman-Ford — poids négatif", negatif,
        [
            "Départ : A ; arrivée : C",
            f"Chemin : {' → '.join(map(str, chemin_negatif))}",
            f"Distance totale : {distance_negative}",
            "Le poids B→C vaut −2.",
            "Bellman-Ford peut prendre en charge ce poids négatif.",
        ],
        layout="spring",
        show_weights=True,
        highlight_edges=list(zip(chemin_negatif, chemin_negatif[1:])),
        total_distance=distance_negative,
    ))

    cycle = Graph(directed=True)
    cycle.add_edge("A", "B", 2)
    cycle.add_edge("B", "C", -4)
    cycle.add_edge("C", "A", 1)
    try:
        cycle.shortest_path("A", "C")
    except ValueError as erreur:
        if "negative-weight cycle" in str(erreur):
            constat = "Cycle négatif accessible détecté."
        else:
            constat = f"Erreur : {erreur}"
    else:
        constat = "Le cycle négatif n'a pas été détecté."
    pages.append(page(
        3, "Bellman-Ford — cycle négatif", cycle,
        [
            "Cycle A → B → C → A",
            "Coût du cycle : 2 − 4 + 1 = −1",
            constat,
            "Il n'existe pas de plus court chemin fini.",
        ],
        layout="spring",
        show_weights=True,
    ))

    pages.append(page(
        3, "Cas particulier : même sommet", pondere,
        [
            "Départ : A ; arrivée : A",
            f"Résultat : {pondere.shortest_path('A', 'A')}",
            "En l'absence de cycle négatif accessible,",
            "la distance d'un sommet vers lui-même vaut 0.",
        ],
        layout="spring",
        show_weights=True,
    ))

    coloration_graphe = Graph()
    coloration_graphe.add_edge("A", "B")
    coloration_graphe.add_edge("B", "C")
    coloration_graphe.add_edge("C", "A")
    coloration_graphe.add_edge("C", "D")
    coloration_graphe.add_edge("E", "F")
    coloration_graphe.add_node("G")
    couleurs = coloration_graphe.graph_coloring()
    palette = [
        "tab:blue",
        "tab:orange",
        "tab:green",
        "tab:red",
        "tab:purple",
        "tab:brown",
    ]
    couleurs_visuelles = {
        sommet: palette[indice % len(palette)]
        for sommet, indice in couleurs.items()
    }
    nb_couleurs = len(set(couleurs.values()))
    pages.append(page(
        3, "Coloration gloutonne des sommets", coloration_graphe,
        [
            f"Coloration : {couleurs}",
            f"Nombre de couleurs utilisées : {nb_couleurs}",
            "Deux sommets adjacents ont toujours des couleurs différentes.",
            "Composante séparée (E–F) et sommet isolé (G) pris en charge.",
        ],
        layout="spring",
        node_color=couleurs_visuelles,
    ))

    # SPRINT 4 — Attributs et interopérabilité
    attributs = Graph(directed=True)
    attributs.add_edge("Alice", "Google", weight=2)
    attributs.add_node("Bob")
    attributs.set_node_attribute("Alice", "type", "personne")
    attributs.set_node_attribute("Alice", "age", 22)
    attributs.set_node_attribute("Bob", "type", "personne")
    attributs.set_node_attribute("Google", "type", "entreprise")
    attributs.set_edge_attribute("Alice", "Google", "relation", "travaille_pour")
    attributs.set_edge_attribute("Alice", "Google", "depuis", 2024)
    pages.append(page(
        4, "Attributs des sommets et des arêtes", attributs,
        [
            "Alice : une personne de 22 ans.",
            "Google : une entreprise.",
            "Alice travaille pour Google depuis 2024.",
            "La relation a un poids de 2.",
            "Bob : personne sans connexion (sommet isolé).",
            "ShapeIt stocke ces informations sur les sommets et les arêtes.",
        ], positions={"Alice": (-1.05, 0.50), "Google": (1.05, 0.50),
                      "Bob": (0.0, -0.75)}, show_weights=True,
                      node_size={"Alice": 47, "Google": 53, "Bob": 42},
    ))

    # Chaque page exécute les vrais convertisseurs et affiche un extrait
    # de la représentation obtenue, pas seulement un dessin ShapeIt.
    def executer_networkx():
        externe = to_networkx(attributs)
        return externe, from_networkx(externe)

    ajouter_conversion(
        pages, "Interopérabilité — NetworkX", attributs,
        executer_networkx,
        lambda nx_graph: [
            f"Type : {type(nx_graph).__name__} ; orienté : {nx_graph.is_directed()}",
            f"Sommets ({nx_graph.number_of_nodes()}) : {list(nx_graph.nodes)}",
            *[f"Sommet {n} : {dict(attrs)}"
              for n, attrs in nx_graph.nodes(data=True) if attrs],
            f"Arêtes ({nx_graph.number_of_edges()}) :",
            *[f"{source} → {target} : poids={attrs.get('weight', 1)} ; "
              f"attributs={{{', '.join(f'{k}: {v!r}' for k, v in attrs.items() if k != 'weight')}}}"
              for source, target, attrs in nx_graph.edges(data=True)],
        ],
        lambda nx_graph: (
            "Calcul d'un chemin avec NetworkX",
            f"Chemin calculé : {__import__('networkx').shortest_path(nx_graph, 'Alice', 'Google')}"
        ),
    )

    zero = Graph()
    zero.add_edge("A", "B", weight=0)
    zero.add_edge("B", "C", weight=3)
    zero.add_node("D")
    zero.set_node_attribute("A", "age", 22)
    zero.set_edge_attribute("A", "B", "relation", "ami")

    def executer_numpy():
        sommets, matrice, masque, metadonnees = to_numpy(
            zero, return_mask=True, return_metadata=True
        )
        reconstruit = from_numpy(
            sommets, matrice, edge_mask=masque, metadata=metadonnees
        )
        return (sommets, matrice, masque, metadonnees), reconstruit

    def details_numpy(externe):
        noms, matrice, masque, meta = externe
        # Présentation condensée pour rester lisible dans une fenêtre.
        return [
            f"Ordre des sommets : {noms}",
            "Matrice NumPy des poids :",
            *["  " + str(list(ligne)) for ligne in matrice.tolist()],
            "Masque de présence (1 = arête) :",
            *["  " + str([int(v) for v in ligne]) for ligne in masque.tolist()],
            f"Métadonnées du sommet A : {meta['node_attributes']['A']}",
        ]

    ajouter_conversion(
        pages, "Interopérabilité — NumPy", zero,
        executer_numpy,
        details_numpy,
        lambda externe: ("NumPy compte les connexions grâce au masque",
                         f"Connexions orientées : {int(externe[2].sum())} ; arêtes ShapeIt : {len(zero.edges())}"),
    )

    def executer_pyg():
        externe = to_pyg_data(zero)
        return externe, from_pyg_data(externe)

    ajouter_conversion(
        pages, "Interopérabilité — PyG Data", zero,
        executer_pyg,
        lambda data: [
            f"Type : {type(data).__name__}",
            f"Sommets ({data.num_nodes}) : {list(data.node_labels)}",
            f"Connexions (edge_index) : {data.edge_index.tolist()}",
            f"Poids (edge_weight) : {data.edge_weight.tolist()}",
            *[f"Attributs de {name} : {attrs}"
              for name, attrs in zip(data.node_labels, data.node_attributes) if attrs],
        ],
        lambda data: (
            "Lecture des tenseurs avec PyTorch Geometric",
            f"{data.edge_index.shape[1]} connexions orientées pour "
            f"{data.num_nodes} sommets (une arête non orientée apparaît dans les deux sens)."
        ),
    )

    def executer_hetero():
        externe = to_heterodata(attributs)
        return externe, from_heterodata(externe)

    def details_hetero(data):
        lignes = [f"Type : {type(data).__name__}",
                  f"Types de sommets : {list(data.node_types)}"]
        for node_type in data.node_types:
            store = data[node_type]
            lignes.append(f"{node_type} ({store.num_nodes}) : {list(store.node_labels)}")
        for relation in data.edge_types:
            store = data[relation]
            lignes.append(f"Relation : {relation}")
            lignes.append(f"  edge_index : {store.edge_index.tolist()}")
            lignes.append(f"  poids : {store.edge_weight.tolist()}")
        return lignes

    ajouter_conversion(
        pages, "Interopérabilité — PyG HeteroData", attributs,
        executer_hetero,
        details_hetero,
        lambda data: (
            "Répartition des sommets par type dans PyG",
            "; ".join(f"{node_type} : {data[node_type].num_nodes} sommets"
                      for node_type in data.node_types)
            + f" ; {len(data.edge_types)} type(s) de relation"
        ),
    )

    return pages


def lancer_diaporama(pages):
    """Démonstration autonome : une page explique sa conversion sans commentaire oral."""
    if not pages:
        return

    fig = plt.figure(figsize=(14, 8.5), facecolor="#f8fafc")
    if getattr(fig.canvas, "manager", None) is not None:
        fig.canvas.manager.set_window_title("ShapeIt — Démonstration")

    graph_ax = fig.add_axes([0.045, 0.19, 0.435, 0.69])
    explanation_ax = fig.add_axes([0.515, 0.19, 0.445, 0.69])
    # Zone défilante à l’intérieur du panneau droit ; le titre reste visible.
    content_ax = fig.add_axes([0.515, 0.205, 0.445, 0.565])
    verdict_ax = fig.add_axes([0.055, 0.125, 0.89, 0.058])
    previous_ax = fig.add_axes([0.32, 0.035, 0.15, 0.064])
    next_ax = fig.add_axes([0.53, 0.035, 0.15, 0.064])
    previous_button = Button(previous_ax, "◀  Précédent", color="#e2e8f0", hovercolor="#cbd5e1")
    next_button = Button(next_ax, "Suivant  ▶", color="#dbeafe", hovercolor="#bfdbfe")
    state = {"index": 0, "scroll": 0.0, "scroll_max": 0.0, "scroll_positions": []}

    def clean_panel(ax):
        ax.clear()
        ax.set_facecolor("#ffffff")
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_color("#dbe3ee")

    def paragraph(ax, text, y, size=10, color="#334155", width=49, dy=0.038):
        """Texte lisible sans chevauchement, retourne le y de la prochaine ligne."""
        for line in textwrap.wrap(str(text), width=width,
                                  break_long_words=False, break_on_hyphens=False) or [""]:
            ax.text(0.055, y, line, fontsize=size, color=color,
                    va="top", transform=ax.transAxes, clip_on=True)
            y -= dy
        return y

    def titre_section(ax, number, title, y):
        ax.text(0.055, y, f"{number}. {title}", va="top", fontsize=11,
                color="#1d4ed8", fontweight="bold", transform=ax.transAxes)
        return y - 0.055

    def appliquer_defilement():
        """Décaler les textes sans couper les lignes ni recréer les pages."""
        offset = state["scroll"]
        for artist, (x, original_y) in state["scroll_positions"]:
            artist.set_position((x, original_y + offset))

    def faire_defiler(event):
        """La molette défile seulement dans la partie droite du Sprint 4."""
        if event.inaxes is not content_ax or state["scroll_max"] <= 0:
            return
        nouveau = max(0.0, min(state["scroll_max"],
                               state["scroll"] - event.step * 0.075))
        if nouveau != state["scroll"]:
            state["scroll"] = nouveau
            appliquer_defilement()
            fig.canvas.draw_idle()

    def render_external(item):
        """Afficher des explications fixes et des résultats obtenus réellement."""
        clean_panel(explanation_ax)
        clean_panel(content_ax)
        content_ax.set_visible(True)
        for spine in content_ax.spines.values():
            spine.set_visible(False)
        lib = item["titre"].split("—")[-1].strip()
        explanation_ax.text(0.055, 0.97, "SPRINT 4  •  INTEROPÉRABILITÉ",
                            fontsize=10.5, color="#1d4ed8", fontweight="bold", va="top")
        explanation_ax.text(0.055, 0.91, lib, fontsize=15.5,
                            color="#0f172a", fontweight="bold", va="top")

        descriptions = {
            "NetworkX": (
                "to_networkx(graphe)",
                "Le graphe ShapeIt devient un graphe NetworkX : sommets, arêtes, poids et attributs sont transmis.",
                "from_networkx(graphe_networkx)",
            ),
            "NumPy": (
                "to_numpy(graphe, return_mask=True, return_metadata=True)",
                "Les poids deviennent une matrice NumPy. Un masque distingue une arête de poids 0 d'une absence d'arête.",
                "from_numpy(sommets, matrice, edge_mask=masque, metadata=metadonnees)",
            ),
            "PyG Data": (
                "to_pyg_data(graphe)",
                "Les arêtes deviennent des indices dans edge_index et leurs poids sont stockés dans edge_weight.",
                "from_pyg_data(data)",
            ),
            "PyG HeteroData": (
                "to_heterodata(graphe)",
                "Les sommets et les relations sont regroupés par types dans un objet HeteroData.",
                "from_heterodata(data)",
            ),
        }
        conversion, description, retour = descriptions[lib]
        y = 0.975

        def section(title, body, current_y):
            content_ax.text(0.055, current_y, title, fontsize=10.3,
                                fontweight="bold", color="#1d4ed8", va="top", clip_on=True)
            current_y -= 0.041
            current_y = paragraph(content_ax, body, current_y,
                                  size=9.4, width=52, dy=0.034)
            return current_y - 0.020

        y = section("1. CONVERTIR SHAPEIT", description, y)
        # These strings identify actual functions; do not claim they are computed values.
        y = paragraph(content_ax, conversion, y, size=8.0,
                      width=60, color="#475569", dy=0.031) - 0.018

        utilisation = item.get("utilisation")
        if utilisation is not None:
            action, valeur = utilisation
            y = section("2. UTILISER LA BIBLIOTHÈQUE EXTERNE", action, y)
            y = paragraph(content_ax, valeur, y, size=9.3,
                          width=52, color="#166534", dy=0.034) - 0.017
        else:
            y = section("2. UTILISER LA BIBLIOTHÈQUE EXTERNE",
                        "Impossible : la conversion ou l'utilisation a rencontré une erreur.", y)

        y = section("3. RECONSTRUIRE DANS SHAPEIT",
                    "Le résultat externe est reconverti en graphe ShapeIt, puis comparé au graphe initial.", y)
        y = paragraph(content_ax, retour, y, size=8.0,
                      width=60, color="#475569", dy=0.031) - 0.018

        content_ax.text(0.055, y, "DONNÉES LUES DANS LA BIBLIOTHÈQUE EXTERNE",
                            fontsize=9.0, fontweight="bold", color="#475569", va="top", clip_on=True)
        y -= 0.040

        # IMPORTANT : cette section utilise UNIQUEMENT les résultats du formatter
        # exécuté sur l'objet externe. Aucune valeur d'exemple n'est recopiée ici.
        if item.get("erreur_conversion"):
            lignes = [f"Échec : {item['erreur_conversion']}"]
        else:
            lignes = item.get("technique", [])
        for raw in lignes:
            for line in textwrap.wrap(str(raw), width=58,
                                      break_long_words=False,
                                      break_on_hyphens=False) or [""]:
                content_ax.text(0.055, y, line, fontsize=8.0,
                                family="monospace", color="#475569", va="top", clip_on=True)
                y -= 0.025

        # Conserver TOUS les résultats, même au-delà de la hauteur visible.
        # La molette déplace uniquement les textes, sans recalculer le graphe.
        state["scroll_max"] = max(0.0, 0.06 - y)
        state["scroll_positions"] = [
            (artist, artist.get_position()) for artist in content_ax.texts
        ]
        appliquer_defilement()

        clean_panel(verdict_ax)
        success = item.get("conversion_ok", False)
        if item.get("erreur_conversion"):
            message = "ÉCHEC : la conversion n'a pas pu être vérifiée"
        elif success:
            message = "Comparaison avec le graphe initial : données conservées"
        else:
            message = "ATTENTION : différences détectées après reconstruction"
        verdict_ax.text(0.025, 0.5, message, fontsize=10.5,
                        fontweight="bold", color="#15803d" if success else "#b91c1c",
                        va="center")
        verdict_ax.set_visible(True)

    def render_regular(item):
        content_ax.set_visible(False)
        state["scroll_max"] = 0.0
        state["scroll_positions"] = []
        clean_panel(explanation_ax)
        explanation_ax.text(0.055, 0.95, f"SPRINT {item['sprint']}",
                            fontsize=11, fontweight="bold", color="#1d4ed8", va="top")
        explanation_ax.text(0.055, 0.87, item["titre"],
                            fontsize=14, fontweight="bold", color="#0f172a", va="top")
        y = 0.73
        for line in item["resultats"]:
            y = paragraph(explanation_ax, line, y, size=10, width=47, dy=0.039) - 0.032
        verdict_ax.set_visible(False)  # pas d'encadré de navigation inutile

    def afficher():
        state["scroll"] = 0.0
        index = state["index"]
        item = pages[index]
        external = "technique" in item
        graph_ax.clear()
        # Initialize non-singular coordinates before drawing directed arrows.
        graph_ax.set_xlim(-1.8, 1.8)
        graph_ax.set_ylim(-1.5, 1.5)
        graph_ax.set_facecolor("#f8fafc")
        draw_graph(item["graphe"], ax=graph_ax, show=False, **item["options"])
        if external:
            graph_ax.set_title("GRAPHE INITIAL — SHAPEIT", fontsize=11,
                               fontweight="bold", color="#1d4ed8", pad=13)
            render_external(item)
        else:
            graph_ax.set_title("")
            render_regular(item)

        fig.suptitle(f"ShapeIt — Démonstration  •  {index + 1} / {len(pages)}",
                     fontsize=16, fontweight="bold", color="#0f172a", y=0.975)
        previous_button.label.set_color("#334155" if index > 0 else "#94a3b8")
        next_button.label.set_color("#334155" if index < len(pages) - 1 else "#94a3b8")
        fig.canvas.draw_idle()

    def previous(_event):
        if state["index"] > 0:
            state["index"] -= 1
            afficher()

    def following(_event):
        if state["index"] < len(pages) - 1:
            state["index"] += 1
            afficher()

    def keyboard(event):
        if event.key in ("right", "space", "pagedown"):
            following(event)
        elif event.key in ("left", "pageup"):
            previous(event)

    fig._shapeit_ui = (previous_button, next_button, previous, following, keyboard,
                       afficher, faire_defiler, content_ax)
    previous_button.on_clicked(previous)
    next_button.on_clicked(following)
    fig.canvas.mpl_connect("key_press_event", keyboard)
    fig.canvas.mpl_connect("scroll_event", faire_defiler)
    afficher()
    plt.show()


def main():
    pages = construire_pages()
    print(f"{len(pages)} démonstrations disponibles dans la fenêtre ShapeIt.")
    print("Utilise les boutons Précédent et Suivant pour changer de vue.")
    lancer_diaporama(pages)


if __name__ == "__main__":
    main()
