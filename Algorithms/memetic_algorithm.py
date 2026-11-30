import time

from .genetic_algorithm import (
    POPULATION_SIZE, MAX_GENERATIONS, MUTATION_RATE,
    CROSSOVER_RATE, RETRIES, initialize_population,
    calculate_conflicts, tournament_selection, crossover, mutate
)

from .local_search import local_search


# Memetic Algorithm
def run_memetic_algorithm(num_nodes, edges, k, population_size,
                          max_generations, mutation_rate,
                          crossover_rate, max_local_iterations=100):

    population = initialize_population(num_nodes, k, population_size)

    # Apply Local Search to initial population
    population = [
        local_search(chromosome, edges, k, max_local_iterations)
        for chromosome in population
    ]

    best_solution = None
    best_score = float('inf')

    for generation in range(max_generations + 1):

        scores = []

        for chromosome in population:
            score = calculate_conflicts(chromosome, edges)
            scores.append(score)

            if score < best_score:
                best_score = score
                best_solution = chromosome[:]

        if best_score == 0 or generation == max_generations:
            break

        # Create New Generation
        new_population = [best_solution[:]]

        while len(new_population) < population_size:

            p1 = tournament_selection(population, scores)
            p2 = tournament_selection(population, scores)

            for child in crossover(p1, p2, crossover_rate):

                child = mutate(child, k, mutation_rate)

                # Local Search Improvement
                child = local_search(
                    child, edges, k, max_local_iterations
                )

                new_population.append(child)

        population = new_population[:population_size]

    return best_solution, population


# Find Minimum Colors
def find_min_colors(
    num_nodes,
    edges,
    population_size=POPULATION_SIZE,
    max_generations=MAX_GENERATIONS,
    mutation_rate=MUTATION_RATE,
    crossover_rate=CROSSOVER_RATE,
    retries=RETRIES,
    max_local_iterations=35
):
    start_time = time.time()

    for k in range(1, num_nodes + 1):

        for attempt in range(retries):

            solution, population = run_memetic_algorithm(
                num_nodes, edges, k,
                population_size,
                max_generations,
                mutation_rate,
                crossover_rate,
                max_local_iterations
            )

            if calculate_conflicts(solution, edges) == 0:
                total_time = time.time() - start_time

                return solution, population, k, total_time

    total_time = time.time() - start_time

    return None, None, None, total_time

