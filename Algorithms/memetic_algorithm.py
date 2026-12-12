import time

from .genetic_algorithm import (
    POPULATION_SIZE, MAX_GENERATIONS, MUTATION_RATE, CROSSOVER_RATE, RETRIES,
    initialize_population, calculate_conflicts, calculate_fitness, tournament_selection, crossover, mutate
)

from .local_search import local_search


# Memetic Algorithm
def run_memetic_algorithm(
    num_nodes, edges, k, population_size, max_generations,
    mutation_rate, crossover_rate, max_local_iterations=100
):
    # Initialize Population & Apply Local Search
    population = initialize_population(num_nodes, k, population_size)
    population = [local_search(chromosome, edges, k, max_local_iterations) for chromosome in population]

    best_solution = None
    best_conflicts = float('inf')
    history = []

    # Evolution Process
    for generation in range(max_generations):
        scores = []

        # Evaluate Population
        for chromosome in population:
            conflicts = calculate_conflicts(chromosome, edges)
            score = calculate_fitness(chromosome, edges)
            scores.append(score)

            if conflicts < best_conflicts:
                best_conflicts = conflicts
                best_solution = chromosome[:]

        # Save Best Fitness
        history.append(1 / (1 + best_conflicts))

        # Stop if a valid solution is found or at Maximum Generations
        if best_conflicts == 0 or generation == max_generations - 1:
            break

        # Create New Generation
        new_population = [best_solution[:]]

        while len(new_population) < population_size:
            p1 = tournament_selection(population, scores)
            p2 = tournament_selection(population, scores)
            children = crossover(p1, p2, crossover_rate)

            for child in children:
                child = mutate(child, k, mutation_rate)
                child = local_search(child, edges, k, max_local_iterations)
                new_population.append(child)

        population = new_population[:population_size]

    return best_solution, history, population


# Find Minimum Colors
def find_min_colors(
    num_nodes, edges,
    population_size=POPULATION_SIZE, max_generations=MAX_GENERATIONS,
    mutation_rate=MUTATION_RATE, crossover_rate=CROSSOVER_RATE,
    retries=RETRIES, max_local_iterations=35
):
    start_time = time.time()
    total_generations = 0

    # Try Different Numbers of Colors
    for k in range(1, num_nodes + 1):
        # Retry Each Number of Colors
        for attempt in range(retries):
            solution, history, population = run_memetic_algorithm(
                num_nodes, edges, k, population_size, max_generations,
                mutation_rate, crossover_rate, max_local_iterations
            )
            total_generations += len(history)

            # Check if Solution is Valid
            if solution is not None and calculate_conflicts(solution, edges) == 0:
                total_time = time.time() - start_time
                return solution, k, total_time, history, population, total_generations

    total_time = time.time() - start_time
    return None, None, total_time, None, None, total_generations
