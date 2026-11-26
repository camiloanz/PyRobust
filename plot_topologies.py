import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import seaborn as sns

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
    scenarios = getattr(experiment, "fail_scenarios", [])
    failing_nodes = getattr(experiment, "failing_nodes", False)
    failing_edges = getattr(experiment, "failing_edges", False)

    labels = []
    for step_index, percentage in enumerate(failure_percentages):
        node_counts = []
        edge_counts = []

        for scenario in scenarios:
            failed_components = (
                scenario[step_index]
                if step_index < len(scenario)
                else []
            )

            if failing_nodes and failing_edges:
                node_counts.append(
                    sum(
                        component[0] == "node"
                        for component in failed_components
                        if isinstance(component, tuple)
                    )
                )
                edge_counts.append(
                    sum(
                        component[0] == "edge"
                        for component in failed_components
                        if isinstance(component, tuple)
                    )
                )
            elif failing_nodes:
                node_counts.append(len(failed_components))
                edge_counts.append(0)
            elif failing_edges:
                node_counts.append(0)
                edge_counts.append(len(failed_components))
            else:
                node_counts.append(0)
                edge_counts.append(0)

        node_count = round(float(np.mean(node_counts))) if node_counts else 0
        edge_count = round(float(np.mean(edge_counts))) if edge_counts else 0

        labels.append(
            f"{percentage}%\n({node_count},{edge_count})"
        )

    return labels


def plot_experiment_dashboard(experiment, metrics):
    if isinstance(metrics, str):
        metrics = [metrics]

    failure_percentages = [0] + list(experiment.fail_percent)
    failure_axis_labels = _failure_axis_labels(
        experiment,
        failure_percentages,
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

        # Surface / heatmap: use the same preprocessing as PyRobust.
        transposed_matrix = matrix.transpose()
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
            np.arange(len(failure_percentages)) + 0.5
        )
        surface_axis.set_yticklabels(
            [f"{percentage}%" for percentage in failure_percentages[::-1]],
            rotation=0,
        )

        # Mean line plot
        line_axis = axes[1, column]
        mean_curve = np.nanmean(matrix, axis=0)

        if matrix.shape[0] > 1:
            standard_deviation = np.nanstd(matrix, axis=0)

            line_axis.errorbar(
                failure_percentages,
                mean_curve,
                yerr=standard_deviation,
                marker="o",
                capsize=5,
            )
        else:
            line_axis.plot(
                failure_percentages,
                mean_curve,
                marker="o",
            )

        line_axis.set_title(f"{metric} — Line plot")
        line_axis.set_xlabel("Percentage of failures")
        line_axis.set_ylabel(metric)
        line_axis.set_xticks(failure_percentages)
        line_axis.set_xticklabels(
            failure_axis_labels,
            rotation=0,
            fontsize=8,
        )
        line_axis.grid(alpha=0.3)

    figure.suptitle("Robustness analysis", fontsize=16)
    figure.tight_layout()
    plt.show()
