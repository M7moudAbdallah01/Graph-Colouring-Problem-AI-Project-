import time

from .genetic_algorithm import (
    POPULATION_SIZE, MAX_GENERATIONS, MUTATION_RATE, CROSSOVER_RATE, RETRIES,
    initialize_population, calculate_conflicts, calculate_fitness,
    get_selection_method, crossover, mutate,
)
from .local_search import local_search


def run_memetic_algorithm(
    num_nodes, edges, k, population_size, max_generations,
    mutation_rate, crossover_rate, max_local_iterations=100,
    mutation_type="random_reset", survivor_strategy="elitism", elitism=True,
    selection_method="tournament", crossover_type="one_point",
):
    select = get_selection_method(selection_method)
    population = initialize_population(num_nodes, k, population_size)
    if max_local_iterations > 0:
        population = [
            local_search(chromosome, edges, k, max_local_iterations)
            for chromosome in population
        ]

    best_solution = None
    best_conflicts = float("inf")
    history = []

    for generation in range(max_generations):
        scores = []
        for chromosome in population:
            conflicts = calculate_conflicts(chromosome, edges)
            scores.append(1 / (1 + conflicts))
            if conflicts < best_conflicts:
                best_conflicts = conflicts
                best_solution = chromosome[:]

        history.append(1 / (1 + best_conflicts))
        if best_conflicts == 0 or generation == max_generations - 1:
            break

        offspring = []
        while len(offspring) < population_size:
            p1 = select(population, scores)
            p2 = select(population, scores)
            for child in crossover(p1, p2, crossover_rate, crossover_type):
                child = mutate(child, k, mutation_rate, mutation_type, edges)
                if max_local_iterations > 0:
                    child = local_search(child, edges, k, max_local_iterations)
                offspring.append(child)
                if len(offspring) >= population_size:
                    break

        if not elitism:
            survivor_strategy = "generational"
        if survivor_strategy == "elitism":
            candidates = population + offspring
            candidates.sort(
                key=lambda chromosome: calculate_fitness(chromosome, edges),
                reverse=True,
            )
            population = [chromosome[:] for chromosome in candidates[:population_size]]
        elif survivor_strategy == "generational":
            population = offspring[:population_size]
        else:
            raise ValueError("survivor_strategy must be 'elitism' or 'generational'")

    return best_solution, history, population


def find_min_colors(
    num_nodes, edges, population_size=POPULATION_SIZE,
    max_generations=MAX_GENERATIONS, mutation_rate=MUTATION_RATE,
    crossover_rate=CROSSOVER_RATE, retries=RETRIES, max_local_iterations=35,
    mutation_type="random_reset", survivor_strategy="elitism", elitism=True,
    selection_method="tournament", crossover_type="one_point",
):
    start_time = time.time()
    total_generations = 0
    for k in range(1, num_nodes + 1):
        for _ in range(retries):
            solution, history, population = run_memetic_algorithm(
                num_nodes, edges, k, population_size, max_generations,
                mutation_rate, crossover_rate, max_local_iterations,
                mutation_type, survivor_strategy, elitism,
                selection_method, crossover_type,
            )
            total_generations += len(history)
            if solution is not None and calculate_conflicts(solution, edges) == 0:
                return solution, k, time.time() - start_time, history, population, total_generations
    return None, None, time.time() - start_time, None, None, total_generations
