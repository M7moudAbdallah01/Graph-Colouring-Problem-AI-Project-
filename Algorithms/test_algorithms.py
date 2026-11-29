num_nodes = 12

edges = [
    (0, 1), (0, 2), (0, 3), (0, 4),
    (1, 2), (1, 5), (1, 6),
    (2, 3), (2, 6), (2, 7),
    (3, 4), (3, 7), (3, 8),
    (4, 8), (4, 9),
    (5, 6), (5, 10),
    (6, 7), (6, 10), (6, 11),
    (7, 8), (7, 11),
    (8, 9), (8, 11),
    (9, 10), (10, 11)
]

from genetic_algorithm import (
    find_min_colors,
    calculate_conflicts
)

print("===== GENETIC ALGORITHM =====")

solution, population, k, total_time = find_min_colors(
    num_nodes, edges
)

print("Solution:", solution)
print("Colors:", k)
print("Conflicts:", calculate_conflicts(solution, edges))
print("Time:", total_time)

#################################################################
import random
from local_search import local_search
from genetic_algorithm import create_chromosome

print("\n===== LOCAL SEARCH =====")

k = 3

random.seed(42)

chromosome = create_chromosome(num_nodes, k)

print("Before:", chromosome)
print("Conflicts Before:", calculate_conflicts(chromosome, edges))

improved = local_search(
    chromosome, edges, k, max_iterations=100
)

print("After:", improved)
print("Conflicts After:", calculate_conflicts(improved, edges))

######################################################################
from memetic_algorithm import find_min_colors as find_memetic_colors

print("\n===== MEMETIC ALGORITHM =====")

solution, population, k, total_time = find_memetic_colors(
    num_nodes, edges
)

print("Solution:", solution)
print("Colors:", k)
print("Conflicts:", calculate_conflicts(solution, edges))
print("Time:", total_time)
