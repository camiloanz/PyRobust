"""Utilities for displaying failure percentages together with real counts."""


def _failure_counts_at_step(
    fail_scenarios,
    step_index,
    failing_nodes,
    failing_edges,
):
    node_counts = []
    edge_counts = []
    total_counts = []

    for scenario in fail_scenarios or []:
        failed_components = (
            scenario[step_index]
            if step_index < len(scenario)
            else []
        )
        total_counts.append(len(failed_components))

        if failing_nodes and failing_edges:
            node_counts.append(
                sum(
                    isinstance(component, tuple)
                    and len(component) >= 2
                    and component[0] == "node"
                    for component in failed_components
                )
            )
            edge_counts.append(
                sum(
                    isinstance(component, tuple)
                    and len(component) >= 2
                    and component[0] == "edge"
                    for component in failed_components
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

    def average(values):
        return sum(values) / len(values) if values else 0.0

    return (
        average(node_counts),
        average(edge_counts),
        average(total_counts),
    )


def format_failure_percentage(value):
    """Format a real percentage compactly for a plot tick label."""
    if abs(value - round(value)) < 1e-9:
        return f"{int(round(value))}%"
    return f"{value:.1f}%"


def failure_axis_data(
    fail_percent,
    fail_scenarios=None,
    failing_nodes=False,
    failing_edges=False,
    total_nodes=None,
    total_edges=None,
):
    """Return real x values and unique columns for line plots."""
    percentages = [0] + list(fail_percent)
    if not fail_scenarios:
        x_values = [float(percentage) for percentage in percentages]
        return (
            x_values,
            list(range(len(x_values))),
            [format_failure_percentage(value) for value in x_values],
        )

    if failing_nodes and failing_edges:
        denominator = (total_nodes or 0) + (total_edges or 0)
    elif failing_nodes:
        denominator = total_nodes or 0
    elif failing_edges:
        denominator = total_edges or 0
    else:
        denominator = 0

    real_percentages = []
    real_counts = []
    for step_index, requested_percentage in enumerate(percentages):
        node_count, edge_count, _ = _failure_counts_at_step(
            fail_scenarios,
            step_index,
            failing_nodes,
            failing_edges,
        )
        if denominator:
            if failing_nodes and failing_edges:
                failed_count = node_count + edge_count
            elif failing_nodes:
                failed_count = node_count
            else:
                failed_count = edge_count
            real_percentage = 100.0 * failed_count / denominator
        else:
            real_percentage = float(requested_percentage)
        real_percentages.append(real_percentage)
        real_counts.append((round(node_count), round(edge_count)))

    keep_indices = []
    unique_percentages = []
    unique_counts = []
    for index, percentage in enumerate(real_percentages):
        if not unique_percentages or abs(percentage - unique_percentages[-1]) > 1e-9:
            keep_indices.append(index)
            unique_percentages.append(percentage)
            unique_counts.append(real_counts[index])

    return (
        unique_percentages,
        keep_indices,
        [
            f"{format_failure_percentage(percentage)}\n({node_count},{edge_count})"
            for percentage, (node_count, edge_count)
            in zip(unique_percentages, unique_counts)
        ],
    )


def failure_axis_labels(
    fail_percent,
    fail_scenarios=None,
    failing_nodes=False,
    failing_edges=False,
):
    """Return labels such as ``"60%\n(7,0)"`` for surface plots."""
    percentages = [0] + list(fail_percent)
    if not fail_scenarios:
        return [f"{percentage}%" for percentage in percentages]

    labels = []
    for step_index, percentage in enumerate(percentages):
        node_count, edge_count, _ = _failure_counts_at_step(
            fail_scenarios,
            step_index,
            failing_nodes,
            failing_edges,
        )
        labels.append(
            f"{percentage}%\n({round(node_count)},{round(edge_count)})"
        )

    return labels
