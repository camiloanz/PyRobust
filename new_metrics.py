from itertools import combinations
import networkx as nx
import matplotlib.pyplot as plt
import numpy as np
from rs_plotting.failure_labels import (
    failure_axis_data,
)

def print_longest_shortest_paths(G, n=5):
    results = []

    for source, target in combinations(G.nodes, 2):
        try:
            path = nx.shortest_path(G, source, target)
            length = len(path) - 1  # Number of hops

            results.append({
                "length": length,
                "source": source,
                "target": target,
                "path": path,
            })

        except nx.NetworkXNoPath:
            # Ignore disconnected node pairs
            continue

    # Sort by decreasing shortest-path length
    results.sort(key=lambda item: item["length"], reverse=True)

    for result in results[:n]:
        print(
            f"Length: {result['length']} hops | "
            f"{result['source']} -> {result['target']} | "
            f"Path: {result['path']}"
        )

    return results[:n]

def print_top_degree_centrality(G, n=5):
    scores = nx.degree_centrality(G)

    print("Top nodes by degree centrality:")
    for node, score in sorted(
        scores.items(),
        key=lambda item: item[1],
        reverse=True,
    )[:n]:
        print(
            f"Node: {node} | "
            f"Degree: {G.degree(node)} | "
            f"Centrality: {score:.4f}"
        )


def print_top_closeness_centrality(G, n=5):
    scores = nx.closeness_centrality(G)

    print("Top nodes by closeness centrality:")
    for node, score in sorted(
        scores.items(),
        key=lambda item: item[1],
        reverse=True,
    )[:n]:
        print(
            f"Node: {node} | "
            f"Centrality: {score:.4f}"
        )


def print_top_betweenness_centrality(G, n=5):
    scores = nx.betweenness_centrality(
        G,
        normalized=True,
    )

    print("Top nodes by betweenness centrality:")
    for node, score in sorted(
        scores.items(),
        key=lambda item: item[1],
        reverse=True,
    )[:n]:
        print(
            f"Node: {node} | "
            f"Centrality: {score:.4f}"
        )


def print_top_eigenvector_centrality(G, n=5, max_iter=1000, tol=1e-6):
    """Print the nodes with the highest eigenvector centrality."""
    scores = nx.eigenvector_centrality(
        G,
        max_iter=max_iter,
        tol=tol,
        weight=None,
    )

    print("Top nodes by eigenvector centrality:")
    for node, score in sorted(
        scores.items(),
        key=lambda item: item[1],
        reverse=True,
    )[:n]:
        print(
            f"Node: {node} | "
            f"Centrality: {score:.4f}"
        )


def print_structural_metrics(G):
    """Print topology-only structural robustness metrics for a NetworkX graph.

    Path statistics are calculated over reachable node pairs. This makes the
    function usable even after failures disconnect the graph.
    """
    n_nodes = G.number_of_nodes()
    components = list(nx.connected_components(G))

    distances = []
    for component in components:
        subgraph = G.subgraph(component)
        shortest_paths = dict(nx.all_pairs_shortest_path_length(subgraph))
        nodes = list(component)

        for i, source in enumerate(nodes):
            for target in nodes[i + 1:]:
                distances.append(shortest_paths[source][target])

    diameter = max(distances, default=0)
    average_path_length_in_hops = (
        sum(distances) / len(distances) if distances else 0
    )

    largest_component = max((len(component) for component in components), default=0)
    r_lcc = largest_component / n_nodes if n_nodes else 0

    total_pairs = n_nodes * (n_nodes - 1) / 2
    connected_pairs = sum(
        len(component) * (len(component) - 1) / 2
        for component in components
    )
    attr = connected_pairs / total_pairs if total_pairs else 0

    print(f"Diameter: {diameter:.4f}")
    print(
        "Average path length in hops: "
        f"{average_path_length_in_hops:.4f}"
    )
    print(f"rLCC: {r_lcc:.4f}")
    print(f"ATTR: {attr:.4f}")

    return {
        "diameter": diameter,
        "average_path_length_in_hops": average_path_length_in_hops,
        "rLCC": r_lcc,
        "ATTR": attr,
    }

def print_metric_means(experiment):
    for metric, values in experiment.metric_matrices.items():
        print(f"Mean {metric}: {values.mean():.4f}")





def plot_experiment_comparison(experiments, metrics, colors=None):
    """
    Compare robustness experiments and show error bars when
    multiple scenarios are available.
    """
    if isinstance(metrics, str):
        metrics = [metrics]

    colors = colors or {}

    for metric in metrics:
        plt.figure(figsize=(8, 5))
        comparison_ticks = []

        for label, experiment in experiments.items():
            values = np.asarray(experiment.metric_matrices[metric])

            line_x, line_indices, line_labels = failure_axis_data(
                experiment.fail_percent,
                getattr(experiment, "fail_scenarios", None),
                failing_nodes=getattr(experiment, "failing_nodes", False),
                failing_edges=getattr(experiment, "failing_edges", False),
                total_nodes=experiment.igraph_graph.vcount(),
                total_edges=experiment.igraph_graph.ecount(),
            )
            comparison_ticks.extend(zip(line_x, line_labels))

            values_for_plot = values[:, line_indices]
            mean_curve = values_for_plot.mean(axis=0)

            plot_options = {
                "color": colors.get(label),
                "marker": "o",
                "label": f"{label} — mean: {mean_curve.mean():.4f}",
            }

            if values_for_plot.shape[0] > 1:
                plt.errorbar(
                    line_x,
                    mean_curve,
                    yerr=values_for_plot.std(axis=0),
                    capsize=5,
                    **plot_options,
                )
            else:
                plt.plot(
                    line_x,
                    mean_curve,
                    **plot_options,
                )

        comparison_ticks.sort(key=lambda item: item[0])
        comparison_x = []
        comparison_labels = []
        for value, label in comparison_ticks:
            if not comparison_x or abs(value - comparison_x[-1]) > 1e-9:
                comparison_x.append(value)
                comparison_labels.append(label)
        if comparison_x:
            plt.xticks(
                comparison_x,
                comparison_labels,
                rotation=0,
                fontsize=8,
            )
        plt.xlabel("Percentage of failures")
        plt.ylabel(metric)
        plt.title(f"Experiment comparison — {metric}")
        plt.grid(alpha=0.3)
        plt.legend()
        plt.show()
