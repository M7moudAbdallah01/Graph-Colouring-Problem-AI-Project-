import math


# BASIC COLORING METRICS
def count_used_colors(coloring):

    if not isinstance(coloring, dict):
        raise TypeError("Coloring must be a dictionary.")

    return len(set(coloring.values()))


def calculate_conflicts(coloring, edges):

    if not isinstance(coloring, dict):
        raise TypeError("Coloring must be a dictionary.")

    conflicts = 0

    for u, v in edges:

        if u not in coloring or v not in coloring:
            conflicts += 1
            continue

        if coloring[u] == coloring[v]:
            conflicts += 1

    return conflicts


def validate_coloring(coloring, edges, num_vertices):

    if not isinstance(coloring, dict):
        return False

    if not isinstance(num_vertices, int) or num_vertices < 0:
        return False

    expected_vertices = set(range(num_vertices))

    if set(coloring.keys()) != expected_vertices:
        return False

    for color in coloring.values():

        if (
            not isinstance(color, int)
            or isinstance(color, bool)
            or color < 0
        ):
            return False

    return calculate_conflicts(coloring, edges) == 0


# RESULT METRICS
def calculate_result_metrics(result, edges, num_vertices):

    if not isinstance(result, dict):
        raise TypeError("Result must be a dictionary.")

    coloring = result.get("colors", {})

    conflicts = calculate_conflicts(coloring, edges)

    return {
        "success": result.get("success", False),
        "colors_used": count_used_colors(coloring),
        "conflicts": conflicts,
        "valid_coloring": validate_coloring(
            coloring,
            edges,
            num_vertices
        )
    }


# COMPARISON
def compare_algorithms(results):

    if not isinstance(results, dict):
        raise TypeError("Results must be a dictionary.")

    comparison = {}

    for algorithm, result in results.items():

        if not isinstance(result, dict):
            continue

        success = result.get("success", False)

        if not isinstance(success, bool):
            success = False

        chromatic_number = result.get("chromatic_number")
        execution_time = result.get("execution_time")

        valid_colors = (
            isinstance(chromatic_number, int)
            and not isinstance(chromatic_number, bool)
            and chromatic_number >= 0
        )

        valid_time = (
            isinstance(execution_time, (int, float))
            and not isinstance(execution_time, bool)
            and math.isfinite(execution_time)
            and execution_time >= 0
        )

        comparison[algorithm] = {
            "success": success,
            "pending": result.get("pending", False),

            "chromatic_number": (
                chromatic_number if valid_colors else None
            ),

            "execution_time": (
                float(execution_time) if valid_time else None
            ),

            "colors": result.get("colors", {}),
            "statistics": result.get("statistics", {})
        }

    return comparison



# BEST ALGORITHM
def get_best_algorithm(comparison):

    if not isinstance(comparison, dict):
        raise TypeError("Comparison must be a dictionary.")

    valid_results = []

    for algorithm, result in comparison.items():

        if not isinstance(result, dict):
            continue

        if not result.get("success", False):
            continue

        chromatic_number = result.get("chromatic_number")
        execution_time = result.get("execution_time")

        if chromatic_number is None or execution_time is None:
            continue

        valid_results.append(
            (algorithm, chromatic_number, execution_time)
        )

    if not valid_results:
        return None

    best = min(
        valid_results,
        key=lambda item: (item[1], item[2])
    )

    return {
        "algorithm": best[0],
        "chromatic_number": best[1],
        "execution_time": best[2]
    }


# COMPARISON SUMMARY
def get_comparison_summary(comparison):

    if not isinstance(comparison, dict):
        raise TypeError("Comparison must be a dictionary.")

    total = len(comparison)

    successful = sum(
        1
        for result in comparison.values()
        if isinstance(result, dict)
        and result.get("success", False)
    )

    best_algorithm = get_best_algorithm(comparison)

    return {
        "total_algorithms": total,
        "successful_algorithms": successful,
        "failed_algorithms": total - successful,
        "success_rate": (
            successful / total * 100
            if total > 0 else 0
        ),
        "best_algorithm": best_algorithm
    }


# MULTIPLE RUNS / BENCHMARK
def summarize_benchmark_runs(runs):

    if not isinstance(runs, list):
        raise TypeError("Runs must be a list.")

    total_runs = len(runs)

    successful_runs = [
        run for run in runs
        if isinstance(run, dict)
        and run.get("success", False)
    ]

    successful_times = [
        run["execution_time"]
        for run in successful_runs
        if isinstance(run.get("execution_time"), (int, float))
        and not isinstance(run.get("execution_time"), bool)
        and math.isfinite(run["execution_time"])
        and run["execution_time"] >= 0
    ]

    color_counts = [
        run["chromatic_number"]
        for run in successful_runs
        if isinstance(run.get("chromatic_number"), int)
        and not isinstance(run.get("chromatic_number"), bool)
        and run["chromatic_number"] >= 0
    ]

    return {
        "total_runs": total_runs,
        "successful_runs": len(successful_runs),
        "failed_runs": total_runs - len(successful_runs),

        "success_rate": (
            len(successful_runs) / total_runs * 100
            if total_runs > 0 else 0
        ),

        "average_execution_time": (
            sum(successful_times) / len(successful_times)
            if successful_times else None
        ),

        "best_execution_time": (
            min(successful_times)
            if successful_times else None
        ),

        "worst_execution_time": (
            max(successful_times)
            if successful_times else None
        ),

        "average_colors": (
            sum(color_counts) / len(color_counts)
            if color_counts else None
        ),

        "best_colors": (
            min(color_counts)
            if color_counts else None
        )
    }
