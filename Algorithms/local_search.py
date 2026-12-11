
import random
from .genetic_algorithm import calculate_conflicts


def local_search(chromosome, edges, k, max_iterations=100):
    current = chromosome[:]
    current_conflicts = calculate_conflicts(current, edges)

    for _ in range(max_iterations):

        if current_conflicts == 0:
            break

        # Get unique nodes that are involved in conflicts
        conflicting_nodes = set()

        for u, v in edges:
            if current[u] == current[v]:
                conflicting_nodes.add(u)
                conflicting_nodes.add(v)

        # Randomize the order of nodes to try
        conflicting_nodes = list(conflicting_nodes)
        random.shuffle(conflicting_nodes)

        improvement_found = False

        # Try each conflicting node until we find an improvement
        for node in conflicting_nodes:

            old_color = current[node]
            best_color = old_color
            best_conflicts = current_conflicts

            # Try all available colors
            for color in range(k):

                if color == old_color:
                    continue

                candidate = current[:]
                candidate[node] = color

                new_conflicts = calculate_conflicts(candidate, edges)

                if new_conflicts < best_conflicts:
                    best_conflicts = new_conflicts
                    best_color = color
                    
            if best_color != old_color:
                current[node] = best_color
                current_conflicts = best_conflicts
                improvement_found = True
                break

        # Stop only if no conflicting node can improve the solution
        if not improvement_found:
            break

    return current
