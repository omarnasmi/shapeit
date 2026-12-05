"""Demonstration of ShapeIt features from Sprints 1 to 4.

Run from the project root: python demo.py
"""

from pdl_graph import Graph, draw_graph


def titre(texte):
    print(f"\n{'=' * 55}\n{texte}\n{'=' * 55}")


def afficher_matrice(graph):
    sommets, matrice = graph.adjacency_matrix()

    if not sommets:
        print("Matrice vide")
        return

    largeur = max(
        5,
        *(len(str(s)) + 2 for s in sommets),
    )

    print(
        " " * largeur
        + "".join(
            f"{str(s):>{largeur}}"
            for s in sommets
        )
    )

    for sommet, ligne in zip(
        sommets,
        matrice,
    ):
        print(
            f"{str(sommet):>{largeur}}"
            + "".join(
                f"{valeur:>{largeur}}"
                for valeur in ligne
            )
        )


def main():

    # =========================================================
    # SPRINT 1
    # =========================================================

    titre(
        "SPRINT 1 - CRÉATION ET MANIPULATION DE GRAPHES"
    )

    base = Graph()

    base.add_node("A")
    base.add_node("B")
    base.add_edge("A", "B")
    base.add_edge("B", "C")

    print("Liste d'adjacence :")
    print(base)

    print(
        "Sommets :",
        list(base.adjacency),
    )

    print(
        "Arêtes :",
        base.edges(),
    )

    print(
        "Voisins de B :",
        base.neighbors("B"),
    )

    print(
        "Arête A-B présente :",
        base.has_edge("A", "B"),
    )

    print(
        "Arête A-C présente :",
        base.has_edge("A", "C"),
    )

    titre(
        "Manipulation : supprimer une arête et un sommet"
    )

    base.remove_edge(
        "A",
        "B",
    )

    print(
        "Après suppression de A-B :",
        base.edges(),
    )

    base.remove_node("C")

    print(
        "Après suppression de C :"
    )

    print(base)

    titre(
        "Graphe orienté - Sprint 1"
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

    print(
        "Arêtes orientées :",
        direction.edges(),
    )

    print(
        "A vers B :",
        direction.has_edge(
            "A",
            "B",
        ),
    )

    print(
        "B vers A :",
        direction.has_edge(
            "B",
            "A",
        ),
    )

    print(
        "\nAffichage du graphe orienté "
        "(fermer la fenêtre pour continuer)."
    )

    draw_graph(
        direction,
        show=True,
    )

    # =========================================================
    # SPRINT 2 - NON ORIENTÉ
    # =========================================================

    titre(
        "SPRINT 2 - ANALYSE D'UN GRAPHE NON ORIENTÉ"
    )

    graph = Graph()

    graph.add_edge("A", "B")
    graph.add_edge("A", "C")
    graph.add_edge("B", "D")

    titre(
        "1. Graphe utilisé pour les analyses"
    )

    print(
        "Liste d'adjacence :"
    )

    print(graph)

    print(
        "Arêtes :",
        graph.edges(),
    )

    titre(
        "2. Degré des sommets"
    )

    for sommet in graph.adjacency:
        print(
            f"Degré de {sommet} : "
            f"{graph.degree(sommet)}"
        )

    titre(
        "3. Densité du graphe"
    )

    n = len(
        graph.adjacency
    )

    m = len(
        graph.edges()
    )

    maximum = (
        n * (n - 1) // 2
    )

    print(
        f"Sommets : {n}, "
        f"arêtes : {m}, "
        f"maximum possible : {maximum}"
    )

    print(
        f"Densité = {m}/{maximum} = "
        f"{graph.density():.2f} "
        f"({graph.density() * 100:.1f} %)"
    )

    titre(
        "4. Matrice d'adjacence"
    )

    afficher_matrice(
        graph
    )

    print(
        "1 : arête présente ; "
        "0 : arête absente"
    )

    print(
        "\nVisualisation du graphe "
        "non orienté "
        "(fermer pour continuer)."
    )

    draw_graph(
        graph,
        layout="spring",
        show=True,
    )

    titre(
        "5. Composantes connexes"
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

    print(
        "Composantes :",
        [
            sorted(c)
            for c in composantes
        ],
    )

    print(
        "Nombre de composantes :",
        len(composantes),
    )

    print(
        "\nVisualisation des composantes "
        "(fermer pour continuer)."
    )

    draw_graph(
        groupes,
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
        show=True,
    )

    titre(
        "6. Cas particuliers"
    )

    vide = Graph()

    print(
        "Composantes d'un graphe vide :",
        vide.connected_components(),
    )

    print(
        "Densité d'un graphe vide :",
        vide.density(),
    )

    seul = Graph()

    seul.add_node(
        "X"
    )

    print(
        "Degré d'un sommet isolé :",
        seul.degree("X"),
    )

    # =========================================================
    # SPRINT 2 - ORIENTÉ
    # =========================================================

    titre(
        "SPRINT 2 - ANALYSE D'UN GRAPHE ORIENTÉ"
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

    titre(
        "7. Structure du graphe orienté"
    )

    print(
        "Liste d'adjacence :"
    )

    print(
        oriente
    )

    print(
        "Arêtes :",
        oriente.edges(),
    )

    titre(
        "8. Degrés entrants et sortants"
    )

    for sommet in oriente.adjacency:

        entrant = oriente.degree(
            sommet,
            mode="in",
        )

        sortant = oriente.degree(
            sommet,
            mode="out",
        )

        total = oriente.degree(
            sommet,
            mode="total",
        )

        print(
            f"{sommet} : "
            f"entrant = {entrant}, "
            f"sortant = {sortant}, "
            f"total = {total}"
        )

    titre(
        "9. Densité du graphe orienté"
    )

    n = len(
        oriente.adjacency
    )

    m = len(
        oriente.edges()
    )

    maximum = (
        n * (n - 1)
    )

    print(
        f"Sommets : {n}, "
        f"arcs : {m}, "
        f"maximum possible : {maximum}"
    )

    print(
        f"Densité = {m}/{maximum} = "
        f"{oriente.density():.2f} "
        f"({oriente.density() * 100:.1f} %)"
    )

    titre(
        "10. Matrice d'adjacence"
    )

    afficher_matrice(
        oriente
    )

    print(
        "Ligne : sommet de départ ; "
        "colonne : sommet d'arrivée"
    )

    titre(
        "11. Composantes faiblement connexes"
    )

    faibles = (
        oriente.connected_components()
    )

    print(
        "Composantes :",
        [
            sorted(c)
            for c in faibles
        ],
    )

    print(
        "Nombre de composantes :",
        len(faibles),
    )

    titre(
        "12. Composantes fortement connexes"
    )

    fortes = (
        oriente.strongly_connected_components()
    )

    print(
        "Composantes :",
        [
            sorted(c)
            for c in fortes
        ],
    )

    print(
        "Nombre de composantes :",
        len(fortes),
    )

    titre(
        "13. VISUALISATION FINALE DU GRAPHE ORIENTÉ"
    )

    print(
        "Arcs : A -> B, B -> C, "
        "C -> A, C -> D"
    )

    print(
        "Sommet isolé : E"
    )

    print(
        "Composantes fortes : "
        "{A, B, C}, {D}, {E}"
    )

    print(
        "\nLes couleurs distinguent "
        "les composantes fortes."
    )

    draw_graph(
        oriente,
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
        show=True,
    )

    # =========================================================
    # SPRINT 3
    # =========================================================

    titre(
        "SPRINT 3 - GRAPH TRAVERSAL ALGORITHMS"
    )

    graph3 = Graph()

    graph3.add_edge(
        "A",
        "B",
    )

    graph3.add_edge(
        "A",
        "C",
    )

    graph3.add_edge(
        "B",
        "D",
    )

    graph3.add_edge(
        "B",
        "E",
    )

    print(
        "Adjacency list:"
    )

    print(
        graph3
    )

    titre(
        "1. BREADTH-FIRST SEARCH (BFS)"
    )

    print(
        "BFS from A:",
        graph3.bfs("A"),
    )

    titre(
        "2. DEPTH-FIRST SEARCH (DFS)"
    )

    print(
        "DFS from A:",
        graph3.dfs("A"),
    )

    titre(
        "3. RANDOM WALK"
    )

    print(
        "Random walk from A:",
        graph3.random_walk(
            "A",
            5,
            seed=42,
        ),
    )

    print(
        "Same seed:",
        graph3.random_walk(
            "A",
            5,
            seed=42,
        ),
    )

    titre(
        "4. GRAPH VISUALIZATION"
    )

    draw_graph(
        graph3,
        layout="spring",
        show=True,
    )

    # =========================================================
    # SPRINT 4 - WEIGHTED GRAPHS / DIJKSTRA
    # =========================================================

    titre(
        "SPRINT 4 - GRAPHES PONDÉRÉS ET PLUS COURT CHEMIN"
    )

    g4 = Graph()

    g4.add_edge(
        "A",
        "B",
        4,
    )

    g4.add_edge(
        "A",
        "C",
        2,
    )

    g4.add_edge(
        "C",
        "B",
        1,
    )

    g4.add_edge(
        "B",
        "D",
        3,
    )

    g4.add_edge(
        "C",
        "D",
        7,
    )

    titre(
        "1. POIDS DES ARÊTES"
    )

    print(
        "Poids A-B :",
        g4.get_edge_weight(
            "A",
            "B",
        ),
    )

    print(
        "Poids A-C :",
        g4.get_edge_weight(
            "A",
            "C",
        ),
    )

    print(
        "Poids C-B :",
        g4.get_edge_weight(
            "C",
            "B",
        ),
    )

    print(
        "\nPoids par défaut :"
    )

    g4.add_edge(
        "D",
        "E",
    )

    print(
        "Poids D-E :",
        g4.get_edge_weight(
            "D",
            "E",
        ),
    )

    titre(
        "2. PLUS COURT CHEMIN - DIJKSTRA"
    )

    path, distance = (
        g4.shortest_path(
            "A",
            "D",
        )
    )

    print(
        "Chemin le plus court "
        "de A à D :",
        path,
    )

    print(
        "Distance totale :",
        distance,
    )

    titre(
        "3. GRAPHE ORIENTÉ"
    )

    directed_graph = Graph(
        directed=True
    )

    directed_graph.add_edge(
        "A",
        "B",
        2,
    )

    directed_graph.add_edge(
        "B",
        "C",
        3,
    )

    path, distance = (
        directed_graph.shortest_path(
            "A",
            "C",
        )
    )

    print(
        "Chemin A -> C :",
        path,
    )

    print(
        "Distance :",
        distance,
    )

    titre(
        "4. CAS PARTICULIER : MÊME SOMMET"
    )

    path, distance = (
        g4.shortest_path(
            "A",
            "A",
        )
    )

    print(
        "Chemin A -> A :",
        path,
    )

    print(
        "Distance :",
        distance,
    )

    # =========================================================
    # SPRINT 4 - SIGNED GRAPHS
    # =========================================================

    titre(
        "SPRINT 4 - GRAPHES SIGNÉS"
    )

    signed_graph = Graph()

    signed_graph.add_edge(
        "Alice",
        "Bob",
        weight=3,
        sign="+",
    )

    signed_graph.add_edge(
        "Alice",
        "Charlie",
        weight=5,
        sign="-",
    )

    signed_graph.add_edge(
        "Bob",
        "Charlie",
    )

    titre(
        "1. SIGNES DES ARÊTES"
    )

    print(
        "Alice - Bob :",
        signed_graph.get_edge_sign(
            "Alice",
            "Bob",
        ),
    )

    print(
        "Alice - Charlie :",
        signed_graph.get_edge_sign(
            "Alice",
            "Charlie",
        ),
    )

    print(
        "Bob - Charlie "
        "(signe par défaut) :",
        signed_graph.get_edge_sign(
            "Bob",
            "Charlie",
        ),
    )

    titre(
        "2. SIGNE ET POIDS SONT INDÉPENDANTS"
    )

    print(
        "Poids Alice-Charlie :",
        signed_graph.get_edge_weight(
            "Alice",
            "Charlie",
        ),
    )

    print(
        "Signe Alice-Charlie :",
        signed_graph.get_edge_sign(
            "Alice",
            "Charlie",
        ),
    )

    titre(
        "3. MODIFICATION D'UN SIGNE"
    )

    print(
        "Avant modification :",
        signed_graph.get_edge_sign(
            "Alice",
            "Bob",
        ),
    )

    signed_graph.set_edge_sign(
        "Alice",
        "Bob",
        "-",
    )

    print(
        "Après modification :",
        signed_graph.get_edge_sign(
            "Alice",
            "Bob",
        ),
    )

    print(
        "Sens inverse dans le "
        "graphe non orienté :",
        signed_graph.get_edge_sign(
            "Bob",
            "Alice",
        ),
    )

    titre(
        "4. GRAPHE SIGNÉ ORIENTÉ"
    )

    signed_directed = Graph(
        directed=True
    )

    signed_directed.add_edge(
        "A",
        "B",
        weight=2,
        sign="-",
    )

    print(
        "Signe A -> B :",
        signed_directed.get_edge_sign(
            "A",
            "B",
        ),
    )

    print(
        "Arête B -> A présente :",
        signed_directed.has_edge(
            "B",
            "A",
        ),
    )


if __name__ == "__main__":
    main()