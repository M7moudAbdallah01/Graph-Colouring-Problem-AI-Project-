import time
from GUI.app import GraphColoringApp
from Algorithms.Backtracking import find_chromatic_number
from Algorithms.genetic_algorithm import find_min_colors as find_ga_min_colors
from Algorithms.memetic_algorithm import find_min_colors as find_memetic_min_colors

def run_backtracking(graph_data, **params):

    graph = graph_data["adjacency"]

    # Get the selected vertex ordering
    ordering = params.get("ordering", "original")

    if ordering not in ("original", "degree"):
        ordering = "original"

    stats = {}

    start_time = time.perf_counter()

    chromatic_number, coloring = find_chromatic_number(
        graph,
        ordering=ordering,
        stats=stats
    )

    execution_time = time.perf_counter() - start_time

    success = coloring is not None

    return {
        "success": success,
        "colors": coloring if success else {},
        "chromatic_number": chromatic_number,
        "execution_time": execution_time,
        "statistics": {
            "nodes_visited": stats["nodes_visited"],
            "ordering": ordering
        }
    }


def run_genetic(graph_data, **params):

    num_nodes = graph_data["vertices"]
    edges = graph_data["edges"]

    population_size = params.get("population_size", 20)
    max_generations = params.get("max_generations", 100)
    mutation_rate = params.get("mutation_rate", 0.1)
    crossover_rate = params.get("crossover_rate", 0.8)
    retries = params.get("retries", 5)
    crossover_type = params.get("crossover_type", "one_point")
    selection_method = params.get("selection_method", "tournament")
    mutation_type = params.get("mutation_type", "random_reset")
    survivor_strategy = params.get("survivor_strategy", "elitism")
    elitism = params.get("elitism", True)

    solution, k, execution_time, history, population, total_gens = find_ga_min_colors(
        num_nodes=num_nodes,
        edges=edges,
        population_size=population_size,
        max_generations=max_generations,
        mutation_rate=mutation_rate,
        crossover_rate=crossover_rate,
        retries=retries,
        crossover_type=crossover_type,
        selection_method=selection_method,
        mutation_type=mutation_type,
        survivor_strategy=survivor_strategy,
        elitism=elitism,
    )

    success = solution is not None

    # Calculate the actual number of colors used
    if success:

        used_colors = sorted(set(solution))

        color_mapping = {
            old_color: new_color
            for new_color, old_color in enumerate(used_colors)
        }

        coloring = {
            node: color_mapping[solution[node]]
            for node in range(num_nodes)
        }

        actual_k = len(used_colors)

    else:
        coloring = {}
        actual_k = None

    return {
        "success": success,
        "colors": coloring,
        "chromatic_number": actual_k,
        "execution_time": execution_time,
        "statistics": {
            "population_size": population_size,
            "max_generations": max_generations,
            "mutation_rate": mutation_rate,
            "crossover_rate": crossover_rate,
            "retries": retries,
            "crossover_type": crossover_type,
            "selection_method": selection_method,
            "mutation_type": mutation_type,
            "survivor_strategy": survivor_strategy,
            "elitism": elitism,
        },
        "performance_history": list(history or [])
    }


def run_memetic(graph_data, **params):

    num_nodes = graph_data["vertices"]
    edges = graph_data["edges"]

    population_size = params.get("population_size", 70)
    max_generations = params.get("max_generations", 180)
    mutation_rate = params.get("mutation_rate", 0.07)
    crossover_rate = params.get("crossover_rate", 0.8)
    retries = params.get("retries", 5)
    local_steps = params.get("local_steps", 35)
    mutation_type = params.get("mutation_type", "random_reset")
    survivor_strategy = params.get("survivor_strategy", "elitism")
    elitism = params.get("elitism", True)
    selection_method = params.get("selection_method", "tournament")
    crossover_type = params.get("crossover_type", "one_point")

    solution, k, execution_time, history, population, total_generations = find_memetic_min_colors(
        num_nodes=num_nodes,
        edges=edges,
        population_size=population_size,
        max_generations=max_generations,
        mutation_rate=mutation_rate,
        crossover_rate=crossover_rate,
        retries=retries,
        max_local_iterations=local_steps,
        mutation_type=mutation_type,
        survivor_strategy=survivor_strategy,
        elitism=elitism,
        selection_method=selection_method,
        crossover_type=crossover_type,
    )

    success = solution is not None

    # Calculate the actual number of colors used
    if success:

        used_colors = sorted(set(solution))

        color_mapping = {
            old_color: new_color
            for new_color, old_color in enumerate(used_colors)
        }

        coloring = {
            node: color_mapping[solution[node]]
            for node in range(num_nodes)
        }

        actual_k = len(used_colors)

    else:
        coloring = {}
        actual_k = None

    return {
        "success": success,
        "colors": coloring,
        "chromatic_number": actual_k,
        "execution_time": execution_time,
        "statistics": {
            "population_size": population_size,
            "max_generations": max_generations,
            "mutation_rate": mutation_rate,
            "crossover_rate": crossover_rate,
            "retries": retries,
            "local_steps": local_steps,
            "mutation_type": mutation_type,
            "survivor_strategy": survivor_strategy,
            "elitism": elitism,
            "selection_method": selection_method,
            "crossover_type": crossover_type,
        },
        "performance_history": list(history or [])
    }

if __name__ == "__main__":

    app = GraphColoringApp()

    app.register_algorithm(
        "Backtracking Search",
        run_backtracking
    )

    app.register_algorithm(
        "Genetic Algorithm",
        run_genetic
    )

    app.register_algorithm(
        "Memetic Algorithm",
        run_memetic
    )

    app.mainloop()
