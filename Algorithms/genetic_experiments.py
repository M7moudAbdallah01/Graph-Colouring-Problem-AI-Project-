
from genetic_algorithm import (
    POPULATION_SIZE,
    MAX_GENERATIONS,
    MUTATION_RATE,
    CROSSOVER_RATE,
    RETRIES,
    find_min_colors,
)


def run_experiments(
    num_nodes,
    edges,
    runs=10,
    population_size=POPULATION_SIZE,
    max_generations=MAX_GENERATIONS,
    mutation_rate=MUTATION_RATE,
    crossover_rate=CROSSOVER_RATE,
    retries=RETRIES,
    crossover_type="one_point",
    verbose=False,
):
    if not isinstance(num_nodes, int) or num_nodes < 1:
        raise ValueError("num_nodes must be a positive integer.")

    if not isinstance(runs, int) or runs < 1:
        raise ValueError("runs must be a positive integer.")

    if population_size < 3:
        raise ValueError("population_size must be at least 3.")

    if max_generations < 1 or retries < 1:
        raise ValueError("max_generations and retries must be positive.")

    if not 0 <= mutation_rate <= 1 or not 0 <= crossover_rate <= 1:
        raise ValueError(
            "Mutation and crossover rates must be between 0 and 1."
        )

    normalized_edges = [tuple(edge) for edge in edges]

    for edge in normalized_edges:
        if len(edge) != 2:
            raise ValueError("Every edge must contain exactly two vertices.")

        u, v = edge

        if not isinstance(u, int) or not isinstance(v, int):
            raise ValueError("Graph vertices must be integer indices.")

        if u < 0 or v < 0 or u >= num_nodes or v >= num_nodes:
            raise ValueError(f"Edge {edge} contains an unknown vertex.")

    colors_list = []
    times_list = []
    generations_list = []
    run_details = []

    for run_number in range(1, runs + 1):

        solution, k, total_time, history, population, total_gens = (
            find_min_colors(
                num_nodes=num_nodes,
                edges=normalized_edges,
                population_size=population_size,
                max_generations=max_generations,
                mutation_rate=mutation_rate,
                crossover_rate=crossover_rate,
                retries=retries,
                crossover_type=crossover_type,
            )
        )

        succeeded = solution is not None

        run_details.append({
            "run": run_number,
            "success": succeeded,
            "colors": k if succeeded else None,
            "execution_time": float(total_time),
            "generations": int(total_gens),
        })

        if succeeded:
            colors_list.append(k)
            times_list.append(float(total_time))
            generations_list.append(int(total_gens))

        if verbose:
            if succeeded:
                print(
                    f"Run {run_number} | colors: {k} | "
                    f"generations: {total_gens} | "
                    f"time: {total_time:.3f}s"
                )
            else:
                print(f"Run {run_number} | no valid coloring found")

    if not colors_list:
        return {
            "requested_runs": runs,
            "successful_runs": 0,
            "failed_runs": runs,
            "best_colors": None,
            "avg_colors": None,
            "avg_time": None,
            "avg_generations": None,
            "run_details": run_details,
        }

    return {
        "requested_runs": runs,
        "successful_runs": len(colors_list),
        "failed_runs": runs - len(colors_list),
        "best_colors": min(colors_list),
        "avg_colors": sum(colors_list) / len(colors_list),
        "avg_time": sum(times_list) / len(times_list),
        "avg_generations": sum(generations_list) / len(generations_list),
        "run_details": run_details,
    }

def compare_crossover_types(
    num_nodes,
    edges,
    types=("one_point", "two_point", "three_point"),
    runs=10,
):
    results = {}
    for crossover_type in types:
        print("\n" + "=" * 40)
        print(f"Testing {crossover_type}")
        print("=" * 40)
        summary = run_experiments(
            num_nodes=num_nodes,
            edges=edges,
            runs=runs,
            crossover_type=crossover_type,
            verbose=True,
        )
        results[crossover_type] = summary
        print("\nSummary:")
        print_average(summary)
    return results

def run_parameter_experiment(
    num_nodes,
    edges,
    parameter,
    values,
    runs=3,
    base_params=None,
):
    """Compare values of one GA parameter on the same supplied graph."""

    supported = {
        "population_size",
        "mutation_rate",
        "crossover_rate",
        "max_generations",
    }

    if parameter not in supported:
        raise ValueError(
            f"Unsupported experiment parameter: {parameter}"
        )

    if not values:
        raise ValueError("At least one parameter value is required.")

    params = {
        "population_size": POPULATION_SIZE,
        "max_generations": MAX_GENERATIONS,
        "mutation_rate": MUTATION_RATE,
        "crossover_rate": CROSSOVER_RATE,
        "retries": RETRIES,
    }

    params.update(base_params or {})

    results = []

    for value in values:
        current_params = dict(params)
        current_params[parameter] = value

        summary = run_experiments(
            num_nodes=num_nodes,
            edges=edges,
            runs=runs,
            **current_params,
        )

        results.append({
            "parameter": parameter,
            "value": value,
            **summary,
        })

    return results


def tune_population(
    num_nodes,
    edges,
    sizes=(10, 20, 50, 100),
    runs=10,
    base_params=None,
):
    return run_parameter_experiment(
        num_nodes, edges, "population_size",
        sizes, runs, base_params
    )


def tune_mutation(
    num_nodes,
    edges,
    rates=(0.01, 0.05, 0.1, 0.2),
    runs=10,
    base_params=None,
):
    return run_parameter_experiment(
        num_nodes, edges, "mutation_rate",
        rates, runs, base_params
    )


def tune_crossover(
    num_nodes,
    edges,
    rates=(0.6, 0.7, 0.8, 0.9),
    runs=10,
    base_params=None,
):
    return run_parameter_experiment(
        num_nodes, edges, "crossover_rate",
        rates, runs, base_params
    )


def print_average(results):
    if not results or results.get("successful_runs", 0) == 0:
        print("No valid solution found in any run")
        return

    print("Successful runs:", results["successful_runs"])
    print("Best colors:", results["best_colors"])
    print("Average colors:", round(results["avg_colors"], 2))
    print("Average generations:", round(results["avg_generations"], 1))
    print("Average time:", round(results["avg_time"], 3), "seconds")
