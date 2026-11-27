import random
import networkx as nx


def generate_custom_graph(
    n_nodes,
    density=0.15,
    seed=42,
    distance_range=(1.0, 10.0),
    capacity_range=(10.0, 100.0),
):
    """
    Generate a connected undirected graph compatible with PyRobust.

    ``density`` is the standard undirected-graph density:

        density = 2 * number_of_edges / (n_nodes * (n_nodes - 1))

    The generated graph is connected, so for ``n_nodes > 1`` the minimum
    possible density is ``2 / n_nodes`` (a tree). The requested density is
    converted to an integer number of edges; therefore the actual density
    can differ slightly due to rounding.

    The topological diameter is calculated from the generated graph and
    stored in ``graph.graph["diameter"]``; it is not an input constraint.

    Edge attributes:
        - distance: positive edge weight
        - capacity: edge capacity

    Node positions depend only on ``n_nodes`` and ``seed``. Changing
    ``density`` therefore changes which edges are drawn, but not where the
    nodes are placed.
    """

    if n_nodes < 1:
        raise ValueError("n_nodes must be at least 1.")

    if not 0.0 <= density <= 1.0:
        raise ValueError("density must be between 0.0 and 1.0.")

    if n_nodes > 1 and density < 2.0 / n_nodes:
        minimum_density = 2.0 / n_nodes
        raise ValueError(
            f"A connected graph with {n_nodes} nodes requires "
            f"density >= {minimum_density:.4f}."
        )

    if distance_range[0] <= 0 or distance_range[0] > distance_range[1]:
        raise ValueError("distance_range must contain positive values.")

    if capacity_range[0] <= 0 or capacity_range[0] > capacity_range[1]:
        raise ValueError("capacity_range must contain positive values.")

    rng = random.Random(seed)
    graph = nx.Graph()
    graph.add_nodes_from(range(n_nodes))

    # Start with a random spanning tree. This guarantees connectivity and also
    # provides the fixed geometric structure used by the node layout.
    tree_edges = []
    for node in range(1, n_nodes):
        parent = rng.randrange(node)
        tree_edges.append((parent, node))
    graph.add_edges_from(tree_edges)

    max_edges = n_nodes * (n_nodes - 1) // 2
    n_edges = round(density * max_edges)
    n_edges = max(n_edges, n_nodes - 1)
    n_extra_edges = n_edges - (n_nodes - 1)

    # Add a density-controlled number of extra edges.
    candidates = list(nx.non_edges(graph))
    rng.shuffle(candidates)
    graph.add_edges_from(candidates[:n_extra_edges])

    # Generate positions from the fixed spanning tree. Using the generated
    # graph itself here would make spring_layout move nodes whenever density
    # changes, while the tree layout remains visually stable as extra edges
    # are added.
    position_graph = nx.Graph()
    position_graph.add_nodes_from(range(n_nodes))
    position_graph.add_edges_from(tree_edges)
    layout = nx.spring_layout(
        position_graph,
        seed=seed,
        weight=None,
    )

    for node, coordinates in layout.items():
        graph.nodes[node]["pos"] = (
            float(coordinates[0]),
            float(coordinates[1]),
        )

    # Add attributes required by PyRobust
    for source, target in graph.edges:
        graph.edges[source, target]["distance"] = rng.uniform(
            *distance_range
        )
        graph.edges[source, target]["capacity"] = rng.uniform(
            *capacity_range
        )

    # Store useful metadata
    graph.graph["n_nodes"] = graph.number_of_nodes()
    graph.graph["n_edges"] = graph.number_of_edges()
    actual_density = (
        graph.number_of_edges() / max_edges if max_edges else 0.0
    )
    graph.graph["requested_density"] = float(density)
    graph.graph["density"] = actual_density
    graph.graph["actual_edge_density"] = actual_density
    graph.graph["diameter"] = nx.diameter(graph) if n_nodes > 1 else 0

    return graph


if __name__ == "__main__":
    # Example custom topology
    G_custom = generate_custom_graph(
        n_nodes=17,
        density=0.15,
        seed=42,
        distance_range=(1.0, 10.0),
        capacity_range=(50.0, 200.0),
    )

    print("Nodes:", G_custom.number_of_nodes())
    print("Edges:", G_custom.number_of_edges())
    print(
        "Requested density:",
        round(G_custom.graph["requested_density"], 3),
    )
    print(
        "Actual density:",
        round(G_custom.graph["actual_edge_density"], 3),
    )
    print("Diameter:", G_custom.graph["diameter"])
