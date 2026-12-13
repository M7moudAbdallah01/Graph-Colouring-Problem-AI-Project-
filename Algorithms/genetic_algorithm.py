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
    selected = random.sample(range(len(population)), 3)
    best_index = selected[0]
    for i in selected:
        if scores[i] > scores[best_index]:
            best_index = i
    return population[best_index][:]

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

# mutate function
def mutate(chromosome, k, rate):
    chromosome = chromosome[:]
    if k < 2:
        return chromosome
    for i in range(len(chromosome)):
        if random.random() < rate:
            options = [c for c in range(k) if c != chromosome[i]]
            chromosome[i] = random.choice(options)
    return chromosome

# next_generation function
def next_generation(population, scores, best, k, pop_size,mutation_rate, crossover_rate, select, crossover_method):
    new_population = [best[:]]
    while len(new_population) < pop_size:
        p1 = select(population, scores)
        p2 = select(population, scores)
        for child in crossover_method(p1, p2, crossover_rate):
            child = mutate(child, k, mutation_rate)
            new_population.append(child)
    return new_population[:pop_size]

# Genetic Algorithm
def run_genetic_algorithm(num_nodes, edges, k, population_size,max_generations, mutation_rate, crossover_rate,crossover_type="one_point"):
    if crossover_type == "one_point":
        crossover_method = one_point_crossover

    elif crossover_type == "two_point":
        crossover_method = two_point_crossover

    elif crossover_type == "three_point":
        crossover_method = three_point_crossover

    else:
        raise ValueError("Invalid crossover type")

    population = initialize_population(num_nodes, k, population_size)
    best_solution = None
    best_fitness = -1
    history = []
    for generation in range(max_generations):
        scores = []
        for chromosome in population:
            score = calculate_fitness(chromosome, edges)
            scores.append(score)
            if score > best_fitness:
                best_fitness = score
                best_solution = chromosome[:]
        history.append(best_fitness)
        if best_fitness == 1:
            break
        population = next_generation(population, scores, best_solution, k, population_size,mutation_rate, crossover_rate, tournament_selection,crossover_method)
    return best_solution, history, population

def find_min_colors(num_nodes, edges, population_size=POPULATION_SIZE, max_generations=MAX_GENERATIONS, mutation_rate=MUTATION_RATE, crossover_rate=CROSSOVER_RATE, retries=RETRIES,crossover_type="one_point"):
    start_time = time.time()
    total_generations = 0
    for k in range(1, num_nodes + 1):
        for attempt in range(retries):
            solution, history, population = run_genetic_algorithm(num_nodes, edges, k, population_size, max_generations, mutation_rate, crossover_rate,crossover_type)
            total_generations += len(history)
            if solution is not None and is_valid_coloring(solution, edges, k):
                total_time = time.time() - start_time
                return solution, k, total_time, history, population, total_generations
    total_time = time.time() - start_time
    return None, None, total_time, None, None, total_generations

