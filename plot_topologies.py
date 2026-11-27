import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import seaborn as sns
from rs_plotting.failure_labels import (
    failure_axis_data,
    failure_axis_labels as _make_failure_axis_labels,
)

def plot_topology(G):
    # Read node positions stored in the graph
    pos = nx.get_node_attributes(G, "pos")

    # Fallback layout if positions are unavailable
    if len(pos) != len(G.nodes):
        pos = nx.spring_layout(G, seed=42)

    plt.figure(figsize=(12, 8))

    nx.draw_networkx_edges(
        G,
        pos,
        edge_color="gray",
        width=1.5,
        alpha=0.8,
    )

    nx.draw_networkx_nodes(
        G,
        pos,
        node_color="skyblue",
        edgecolors="black",
        node_size=700,
    )

    nx.draw_networkx_labels(
        G,
        pos,
        font_size=8,
        font_weight="bold",
    )

    # plt.title("Custom Network Topology")
    plt.axis("equal")
    plt.axis("off")
    plt.tight_layout()
    plt.show()


def _failure_axis_labels(experiment, failure_percentages):
    return _make_failure_axis_labels(
        failure_percentages[1:],
        getattr(experiment, "fail_scenarios", None),
        failing_nodes=getattr(experiment, "failing_nodes", False),
        failing_edges=getattr(experiment, "failing_edges", False),
    )


def plot_experiment_dashboard(experiment, metrics):
    if isinstance(metrics, str):
        metrics = [metrics]

    line_x, line_indices, line_labels = failure_axis_data(
        experiment.fail_percent,
        getattr(experiment, "fail_scenarios", None),
        failing_nodes=getattr(experiment, "failing_nodes", False),
        failing_edges=getattr(experiment, "failing_edges", False),
        total_nodes=experiment.igraph_graph.vcount(),
        total_edges=experiment.igraph_graph.ecount(),
    )
    n_metrics = len(metrics)

    figure, axes = plt.subplots(
        2,
        n_metrics,
        figsize=(7 * n_metrics, 10),
        squeeze=False,
    )

    for column, metric in enumerate(metrics):
        matrix = np.asarray(
            experiment.metric_matrices[metric],
            dtype=float,
        )

        # Surface / heatmap: use the same unique real levels as the line plot.
        surface_matrix = matrix[:, line_indices]
        transposed_matrix = surface_matrix.transpose()
        sorted_matrix = np.array(
            [np.sort(row) for row in transposed_matrix]
        )
        surface_matrix = sorted_matrix[::-1]

        surface_axis = axes[0, column]
        sns.heatmap(
            surface_matrix,
            annot=False,
            fmt=".2f",
            cmap="viridis_r",
            linewidths=0.5,
            ax=surface_axis,
        )

        surface_axis.set_title(f"{metric} — Robustness surface")
        surface_axis.set_xlabel("Failure Scenarios")
        surface_axis.set_ylabel("Percentage of Failures")
        surface_axis.set_xticks([])
        surface_axis.set_yticks(
            np.arange(len(line_labels)) + 0.5
        )
        surface_axis.set_yticklabels(
            line_labels[::-1],
            rotation=0,
        )

        # Mean line plot
        line_axis = axes[1, column]
        line_matrix = matrix[:, line_indices]
        mean_curve = np.nanmean(line_matrix, axis=0)

        if matrix.shape[0] > 1:
            standard_deviation = np.nanstd(line_matrix, axis=0)

            line_axis.errorbar(
                line_x,
                mean_curve,
                yerr=standard_deviation,
                marker="o",
                capsize=5,
            )
        else:
            line_axis.plot(
                line_x,
                mean_curve,
                marker="o",
            )

        line_axis.set_title(f"{metric} — Line plot")
        line_axis.set_xlabel("Percentage of failures")
        line_axis.set_ylabel(metric)
        line_axis.set_xticks(line_x)
        line_axis.set_xticklabels(
            line_labels,
            rotation=0,
            fontsize=8,
        )
        line_axis.grid(alpha=0.3)

    figure.suptitle("Robustness analysis", fontsize=16)
    figure.tight_layout()
    plt.show()
