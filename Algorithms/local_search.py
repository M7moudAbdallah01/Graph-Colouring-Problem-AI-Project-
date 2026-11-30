import random
from .genetic_algorithm import calculate_conflicts

 
def local_search(chromosome, edges, k, max_iterations=100):
    current = chromosome[:]

    current_conflicts = calculate_conflicts(current, edges)

    for _ in range(max_iterations):
        if current_conflicts == 0:
            break

        conflicting_nodes = []

        for u, v in edges:
            if current[u] == current[v]:
                conflicting_nodes.append(u)
                conflicting_nodes.append(v)

        if not conflicting_nodes:
            break

        node = random.choice(conflicting_nodes)
        old_color = current[node]
        best_color = old_color
        best_conflicts = current_conflicts

        for color in range(k):

            if color == old_color:
                continue

            candidate = current[:]
            candidate[node] = color
            new_conflicts = calculate_conflicts(candidate, edges)

            if new_conflicts < best_conflicts:
                best_conflicts = new_conflicts
                best_color = color

        if best_color == old_color:
            break

        current[node] = best_color
        current_conflicts = best_conflicts

    return current
