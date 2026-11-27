def generate_failure_percentages(
    total_components,
    number_of_points=10,
    max_failure_percentage=90,
):
    """Generate unique real percentages from a number of plotted levels.

    ``number_of_points`` includes the baseline at 0%. The remaining levels
    are spaced uniformly up to ``max_failure_percentage``. Candidate
    percentages are converted to integer component counts using floor
    rounding. Duplicate counts and an empty-graph state are discarded.
    """
    if total_components < 0:
        raise ValueError("total_components must be non-negative.")
    if number_of_points < 2:
        raise ValueError("number_of_points must be at least 2.")
    if not 0 <= max_failure_percentage <= 100:
        raise ValueError("max_failure_percentage must be between 0 and 100.")

    if total_components <= 1:
        return []

    percentages = []
    seen_counts = set()
    for point_index in range(1, number_of_points):
        requested_percentage = (
            max_failure_percentage * point_index / (number_of_points - 1)
        )
        failure_count = int(
            total_components * requested_percentage / 100
        )

        # Never evaluate an empty graph.
        if 1 <= failure_count < total_components and failure_count not in seen_counts:
            real_percentage = 100 * failure_count / total_components
            if real_percentage <= max_failure_percentage + 1e-9:
                percentages.append(real_percentage)
                seen_counts.add(failure_count)

    return percentages


def cumulative_failure_batch_sizes(total_components, failure_percentages):
    """Return incremental batch sizes for cumulative failure percentages."""
    if total_components < 0:
        raise ValueError("total_components must be non-negative.")

    target_counts = []
    for percentage in failure_percentages:
        if not 0 <= percentage <= 100:
            raise ValueError("Failure percentages must be between 0 and 100.")

        target_count = int(total_components * percentage / 100 + 0.5)
        target_counts.append(
            min(total_components, max(0, target_count))
        )

    batch_sizes = []
    previous_count = 0
    for target_count in target_counts:
        batch_sizes.append(max(0, target_count - previous_count))
        previous_count = target_count

    return batch_sizes
