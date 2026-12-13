import random
import time

POPULATION_SIZE = 20
MAX_GENERATIONS = 100
MUTATION_RATE = 0.05
CROSSOVER_RATE = 0.8
RETRIES = 5

# Initialize Population
def initialize_population(num_nodes, k, population_size):
    population = []
    for i in range(population_size):
        chromosome = create_chromosome(num_nodes, k)
        population.append(chromosome)
    return population

def create_chromosome(num_nodes, k):
    chromosome = []
    for i in range(num_nodes):
        color = random.randint(0, k - 1)
        chromosome.append(color)
    return chromosome

# calculate_conflicts
def calculate_conflicts(chromosome, edges):
    conflicts = 0
    for u, v in edges:
        if chromosome[u] == chromosome[v]:
            conflicts += 1
    return conflicts

# calculate_fitness
def calculate_fitness(chromosome, edges):
    conflicts = calculate_conflicts(chromosome, edges)
    return 1 / (1 + conflicts)

#valid_coloring
def is_valid_coloring(chromosome, edges, k):
    for color in chromosome:
        if color < 0 or color >= k:
            return False
    for u, v in edges:
        if chromosome[u] == chromosome[v]:
            return False
    return True

# Selection
def tournament_selection(population, scores):
    selected = random.sample(range(len(population)), min(3, len(population)))
    best_index = selected[0]
    for i in selected:
        if scores[i] > scores[best_index]:
            best_index = i
    return population[best_index][:]


def roulette_wheel_selection(population, scores):
    """Select one chromosome with probability proportional to fitness."""
    total = sum(max(0.0, score) for score in scores)
    if total <= 0:
        return random.choice(population)[:]
    return random.choices(population, weights=[max(0.0, s) for s in scores], k=1)[0][:]


def get_selection_method(selection_method="tournament"):
    methods = {
        "tournament": tournament_selection,
        "roulette_wheel": roulette_wheel_selection,
    }
    if selection_method not in methods:
        raise ValueError("selection_method must be 'tournament' or 'roulette_wheel'")
    return methods[selection_method]


# One-Point Crossover
def one_point_crossover(parent1, parent2, rate):
    if len(parent1) < 2 or random.random() > rate:
        return parent1[:], parent2[:]
    point = random.randint(1, len(parent1) - 1)
    child1 = parent1[:point] + parent2[point:]
    child2 = parent2[:point] + parent1[point:]
    return child1, child2

# Two-Point Crossover
def two_point_crossover(parent1, parent2, rate):
    if len(parent1) < 3 or random.random() > rate:
        return parent1[:], parent2[:]
    point1, point2 = sorted(random.sample(range(1, len(parent1)), 2))
    child1 = parent1[:point1] + parent2[point1:point2] + parent1[point2:]
    child2 = parent2[:point1] + parent1[point1:point2] + parent2[point2:]
    return child1, child2

# Three-Point Crossover
def three_point_crossover(parent1, parent2, rate):
    n = len(parent1)
    if n < 4 or random.random() > rate:
        return parent1[:], parent2[:]
    points = sorted(random.sample(range(1, n), 3))
    p1, p2, p3 = points
    child1 = parent1[:p1] + parent2[p1:p2] + parent1[p2:p3] + parent2[p3:]
    child2 = parent2[:p1] + parent1[p1:p2] + parent2[p2:p3] + parent1[p3:]
    return child1, child2

# Mutation approaches
def mutate(chromosome, k, rate, mutation_type="random_reset", edges=None):
    chromosome = chromosome[:]
    if k < 2:
        return chromosome

    if mutation_type == "random_reset":
        for i in range(len(chromosome)):
            if random.random() < rate:
                chromosome[i] = random.choice([c for c in range(k) if c != chromosome[i]])
        return chromosome

    if mutation_type == "conflict_directed":
        if edges is None:
            raise ValueError("edges are required for conflict_directed mutation")
        conflicting_nodes = {
            node for u, v in edges if chromosome[u] == chromosome[v]
            for node in (u, v)
        }
        for node in conflicting_nodes:
            if random.random() < rate:
                old_color = chromosome[node]
                choices = [c for c in range(k) if c != old_color]
                random.shuffle(choices)
                chromosome[node] = min(
                    choices,
                    key=lambda color: sum(
                        1 for u, v in edges
                        if (u == node and chromosome[v] == color)
                        or (v == node and chromosome[u] == color)
                    ),
                )
        return chromosome

    raise ValueError("mutation_type must be 'random_reset' or 'conflict_directed'")


def crossover(parent1, parent2, rate, crossover_type="one_point"):
    """Compatibility wrapper used by the Memetic Algorithm."""
    methods = {
        "one_point": one_point_crossover,
        "two_point": two_point_crossover,
        "three_point": three_point_crossover,
    }
    if crossover_type not in methods:
        raise ValueError("Invalid crossover type")
    return methods[crossover_type](parent1, parent2, rate)


def next_generation(population, scores, best, k, pop_size, mutation_rate,
                    crossover_rate, select, crossover_method, edges,
                    mutation_type="random_reset", survivor_strategy="elitism",
                    elitism=True):
    offspring = []
    while len(offspring) < pop_size:
        p1 = select(population, scores)
        p2 = select(population, scores)
        for child in crossover_method(p1, p2, crossover_rate):
            offspring.append(mutate(child, k, mutation_rate, mutation_type, edges))
            if len(offspring) >= pop_size:
                break

    if not elitism:
        survivor_strategy = "generational"
    if survivor_strategy == "elitism":
        combined = population + offspring
        combined_scores = [calculate_fitness(ch, edges) for ch in combined]
        ranked = sorted(zip(combined, combined_scores), key=lambda item: item[1], reverse=True)
        return [item[0][:] for item in ranked[:pop_size]]
    if survivor_strategy == "generational":
        return offspring[:pop_size]
    raise ValueError("survivor_strategy must be 'elitism' or 'generational'")

# Genetic Algorithm
def run_genetic_algorithm(
    num_nodes, edges, k, population_size, max_generations, mutation_rate,
    crossover_rate, crossover_type="one_point", selection_method="tournament",
    mutation_type="random_reset", survivor_strategy="elitism", elitism=True,
):
    crossover_method = {
        "one_point": one_point_crossover,
        "two_point": two_point_crossover,
        "three_point": three_point_crossover,
    }.get(crossover_type)
    if crossover_method is None:
        raise ValueError("Invalid crossover type")
    select = get_selection_method(selection_method)

    population = initialize_population(num_nodes, k, population_size)
    best_solution = None
    best_fitness = -1
    history = []

    for _ in range(max_generations):
        scores = [calculate_fitness(chromosome, edges) for chromosome in population]
        for chromosome, score in zip(population, scores):
            if score > best_fitness:
                best_fitness = score
                best_solution = chromosome[:]
        history.append(best_fitness)
        if best_fitness == 1:
            break
        population = next_generation(
            population, scores, best_solution, k, population_size,
            mutation_rate, crossover_rate, select, crossover_method, edges,
            mutation_type, survivor_strategy, elitism,
        )
    return best_solution, history, population


def find_min_colors(
    num_nodes, edges, population_size=POPULATION_SIZE,
    max_generations=MAX_GENERATIONS, mutation_rate=MUTATION_RATE,
    crossover_rate=CROSSOVER_RATE, retries=RETRIES,
    crossover_type="one_point", selection_method="tournament",
    mutation_type="random_reset", survivor_strategy="elitism", elitism=True,
):
    start_time = time.time()
    total_generations = 0
    for k in range(1, num_nodes + 1):
        for _ in range(retries):
            solution, history, population = run_genetic_algorithm(
                num_nodes, edges, k, population_size, max_generations,
                mutation_rate, crossover_rate, crossover_type, selection_method,
                mutation_type, survivor_strategy, elitism,
            )
            total_generations += len(history)
            if solution is not None and is_valid_coloring(solution, edges, k):
                return solution, k, time.time() - start_time, history, population, total_generations
    return None, None, time.time() - start_time, None, None, total_generations
