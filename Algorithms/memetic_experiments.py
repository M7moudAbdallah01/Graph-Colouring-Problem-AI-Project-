from .genetic_algorithm import POPULATION_SIZE, MAX_GENERATIONS, MUTATION_RATE, CROSSOVER_RATE, RETRIES
from .memetic_algorithm import find_min_colors as memetic_find_min_colors


def run_experiments(
    num_nodes, edges, runs=10, population_size=POPULATION_SIZE,
    max_generations=MAX_GENERATIONS, mutation_rate=MUTATION_RATE,
    crossover_rate=CROSSOVER_RATE, retries=RETRIES, max_local_iterations=35,
    mutation_type="random_reset", survivor_strategy="elitism", elitism=True,
    selection_method="tournament", crossover_type="one_point", verbose=False,
):
    if not isinstance(num_nodes, int) or num_nodes < 1:
        raise ValueError("num_nodes must be a positive integer.")
    if not isinstance(runs, int) or runs < 1:
        raise ValueError("runs must be a positive integer.")
    if population_size < 3:
        raise ValueError("population_size must be at least 3.")
    if max_generations < 1 or retries < 1:
        raise ValueError("max_generations and retries must be positive.")
    if max_local_iterations < 0:
        raise ValueError("max_local_iterations cannot be negative.")
    if not 0 <= mutation_rate <= 1 or not 0 <= crossover_rate <= 1:
        raise ValueError("Mutation and crossover rates must be between 0 and 1.")

    normalized_edges = [tuple(edge) for edge in edges]
    for edge in normalized_edges:
        if len(edge) != 2:
            raise ValueError("Every edge must contain exactly two vertices.")
        u, v = edge
        if not isinstance(u, int) or not isinstance(v, int):
            raise ValueError("Graph vertices must be integer indices.")
        if u < 0 or v < 0 or u >= num_nodes or v >= num_nodes:
            raise ValueError(f"Edge {edge} contains an unknown vertex.")

    colors, times, generations, details = [], [], [], []
    for run_number in range(1, runs + 1):
        solution, k, elapsed, history, population, total_gens = memetic_find_min_colors(
            num_nodes=num_nodes, edges=normalized_edges,
            population_size=population_size, max_generations=max_generations,
            mutation_rate=mutation_rate, crossover_rate=crossover_rate,
            retries=retries, max_local_iterations=max_local_iterations,
            mutation_type=mutation_type, survivor_strategy=survivor_strategy,
            elitism=elitism, selection_method=selection_method,
            crossover_type=crossover_type,
        )
        succeeded = solution is not None
        details.append({
            "run": run_number, "success": succeeded,
            "colors": k if succeeded else None,
            "execution_time": float(elapsed), "generations": int(total_gens),
        })
        if succeeded:
            colors.append(k)
            times.append(float(elapsed))
            generations.append(int(total_gens))
        if verbose:
            print(
                f"Run {run_number} | colors: {k if succeeded else 'N/A'} | "
                f"generations: {total_gens} | time: {elapsed:.3f}s"
            )

    if not colors:
        return {
            "requested_runs": runs, "successful_runs": 0, "failed_runs": runs,
            "best_colors": None, "avg_colors": None, "avg_time": None,
            "avg_generations": None, "run_details": details,
        }
    return {
        "requested_runs": runs, "successful_runs": len(colors),
        "failed_runs": runs - len(colors), "best_colors": min(colors),
        "avg_colors": sum(colors) / len(colors),
        "avg_time": sum(times) / len(times),
        "avg_generations": sum(generations) / len(generations),
        "run_details": details,
    }



def compare_selection_methods(num_nodes, edges, methods=("tournament", "roulette_wheel"), runs=10, **params):
    """Compare the two supported parent-selection methods for MA."""
    if set(methods) - {"tournament", "roulette_wheel"}:
        raise ValueError("Only tournament and roulette_wheel are supported.")
    return {
        method: run_experiments(
            num_nodes, edges, runs=runs, selection_method=method, **params
        )
        for method in methods
    }


def compare_crossover_types(num_nodes, edges, types=("one_point", "two_point", "three_point"), runs=10, **params):
    """Compare the existing one-, two- and three-point crossover operators."""
    allowed = {"one_point", "two_point", "three_point"}
    if set(types) - allowed:
        raise ValueError("Unsupported crossover type.")
    return {
        crossover_type: run_experiments(
            num_nodes, edges, runs=runs, crossover_type=crossover_type, **params
        )
        for crossover_type in types
    }

def compare_survivor_strategies(num_nodes, edges, strategies=("elitism", "generational"), runs=10, **params):
    if set(strategies) - {"elitism", "generational"}:
        raise ValueError("Strategies must be 'elitism' or 'generational'.")
    return {
        strategy: run_experiments(
            num_nodes, edges, runs=runs, survivor_strategy=strategy, elitism=True, **params
        )
        for strategy in strategies
    }


def compare_mutation_types(num_nodes, edges, types=("random_reset", "conflict_directed"), runs=10, **params):
    return {
        mutation_type: run_experiments(
            num_nodes, edges, runs=runs, mutation_type=mutation_type, **params
        )
        for mutation_type in types
    }


def run_parameter_experiment(num_nodes, edges, parameter, values, runs=3, base_params=None):
    supported = {
        "population_size", "mutation_rate", "crossover_rate",
        "max_generations", "max_local_iterations",
    }
    if parameter not in supported:
        raise ValueError(f"Unsupported experiment parameter: {parameter}")
    if not values:
        raise ValueError("At least one parameter value is required.")
    params = {
        "population_size": POPULATION_SIZE, "max_generations": MAX_GENERATIONS,
        "mutation_rate": MUTATION_RATE, "crossover_rate": CROSSOVER_RATE,
        "retries": RETRIES, "max_local_iterations": 35,
    }
    params.update(base_params or {})
    results = []
    for value in values:
        current = dict(params)
        current[parameter] = value
        results.append({
            "parameter": parameter, "value": value,
            **run_experiments(num_nodes, edges, runs=runs, **current),
        })
    return results


def tune_population(num_nodes, edges, sizes=(10, 20, 50, 100), runs=10, base_params=None):
    return run_parameter_experiment(num_nodes, edges, "population_size", sizes, runs, base_params)


def tune_mutation(num_nodes, edges, rates=(0.01, 0.05, 0.1, 0.2), runs=10, base_params=None):
    return run_parameter_experiment(num_nodes, edges, "mutation_rate", rates, runs, base_params)


def tune_crossover(num_nodes, edges, rates=(0.6, 0.7, 0.8, 0.9), runs=10, base_params=None):
    return run_parameter_experiment(num_nodes, edges, "crossover_rate", rates, runs, base_params)


def tune_local_iterations(num_nodes, edges, iterations=(0, 10, 20, 35, 50, 100), runs=10, base_params=None):
    """Compare disabled Local Search (0) against different iteration limits."""
    return run_parameter_experiment(num_nodes, edges, "max_local_iterations", iterations, runs, base_params)


def print_average(results):
    if not results or results.get("successful_runs", 0) == 0:
        print("No valid solution found in any run")
        return
    print("Successful runs:", results["successful_runs"])
    print("Failed runs:", results["failed_runs"])
    print("Best colors:", results["best_colors"])
    print("Average colors:", round(results["avg_colors"], 2))
    print("Average generations:", round(results["avg_generations"], 1))
    print("Average time:", round(results["avg_time"], 3), "seconds")
