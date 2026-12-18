<div align="center">

# Graph Colouring Problem Solver

**Exact, evolutionary and hybrid AI search, compared side by side in one desktop application**

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![GUI](https://img.shields.io/badge/GUI-Tkinter-E82445)
![Library](https://img.shields.io/badge/Library-NetworkX-2C5F8A)
![Field](https://img.shields.io/badge/Field-Artificial%20Intelligence-555555)

</div>

---

## Table of Contents

- [Overview](#overview)
- [Problem Formulation](#problem-formulation)
- [Key Features](#key-features)
- [Algorithms](#algorithms)
- [System Architecture](#system-architecture)
- [Screenshots](#screenshots)
- [Getting Started](#getting-started)
- [Usage](#usage)
- [Predefined Graphs](#predefined-graphs)
- [Default Parameters](#default-parameters)
- [Experiments and Analysis](#experiments-and-analysis)
- [Project Structure](#project-structure)
- [Limitations and Future Work](#limitations-and-future-work)
- [Documentation](#documentation)
- [Teamwork](#teamwork)

## Overview

Given a graph of vertices and edges, the **Graph Colouring Problem** asks for a colour assignment in which no two adjacent vertices share a colour, using as few colours as possible. That minimum is the graph’s **chromatic number**.

The problem is NP-hard and underlies practical tasks such as timetabling, register allocation and frequency assignment.

This project implements three solving strategies and provides an interactive environment to run them, visualise their solutions and compare their behaviour on the same graph.

### Objectives

- Solve the problem with an **exact** method, an **evolutionary** method and a **hybrid** method.
- Study the trade-off between solution quality and execution time.
- Measure how genetic operators and parameters influence performance.
- Make the behaviour of each algorithm visible through an interactive interface.

## Problem Formulation

Let `G = (V, E)` be an undirected graph. A **k-colouring** is a function `c : V → {0, …, k−1}`. It is **valid** when:

```
c(u) ≠ c(v)   for every edge (u, v) ∈ E
```

The goal is to find the smallest `k` for which a valid colouring exists. All three solvers start at `k = 1` and increase it until they find a valid colouring.

| Element | Representation in this project |
|---|---|
| Graph | Vertex count and edge list (adjacency sets for backtracking) |
| Candidate solution | One colour index per vertex |
| Conflict | An edge whose two endpoints share a colour |
| Valid solution | A colouring with zero conflicts |

## Key Features

### Graph Construction
- Custom graphs of up to **100 vertices**, typed or pasted as an edge list.
- Three predefined graphs for quick testing.
- Instant preview with an automatic force-directed layout.
- Clear messages for invalid formats, out-of-range vertices, self-loops and duplicate edges.

### Solving and Visualisation
- A configuration page for every algorithm.
- Coloured graph, number of colours, execution time and algorithm statistics.
- Every successful result is checked for conflicts before it is displayed.

### Comparison and Analysis
- A comparison table that keeps each distinct run and avoids duplicate entries.
- The best solution is chosen by **fewest colours**, then **shortest execution time**.
- Execution-time chart and best-fitness-by-generation curves.
- Repeated-run experiments that execute in the background, with tables and plots.

## Algorithms

| Algorithm | Type | Optimality | Best suited for |
|---|---|---|---|
| Backtracking Search | Exact | Guaranteed | Small or well-structured graphs |
| Genetic Algorithm | Metaheuristic | Not guaranteed | Exploring large search spaces |
| Memetic Algorithm | Hybrid metaheuristic | Not guaranteed | Combining exploration with local refinement |

### Backtracking Search

A systematic depth-first search that is guaranteed to find the chromatic number.

```
for k = 1 to |V|:
    assign colours to vertices one at a time
    skip any colour already used by a neighbour
    if a vertex has no legal colour: backtrack
    if all vertices are coloured: return k
```

- **Vertex ordering:** *original*, or *degree* (most connected vertices first), which can expose dead ends earlier.
- **Statistic reported:** number of search nodes visited.
- **Cost:** exponential in the worst case, `O(k^|V|)` for each value of `k`.

### Genetic Algorithm

Evolves a population of candidate colourings. Fitness equals `1` only for a conflict-free solution:

```
fitness = 1 / (1 + conflicts)
```

```
for each k:
    repeat up to `retries` times:
        create a random population
        for each generation:
            evaluate fitness; stop if a valid colouring exists
            select parents → crossover → mutate
            form the next population
```

| Operator | Option | Behaviour |
|---|---|---|
| Selection | Tournament | Picks the fittest of three random individuals |
| | Roulette Wheel | Picks with probability proportional to fitness |
| Crossover | One / Two / Three-point | Exchanges segments between two parents |
| Mutation | Random reset | Reassigns a random different colour to selected vertices |
| | Conflict-directed | Recolours conflicting vertices with the least conflicting alternative |
| Survivors | Elitism | Keeps the best of parents and offspring combined |
| | Generational | Replaces parents with offspring |

### Memetic Algorithm

Combines the global exploration of evolution with the intensification of **local search**:

1. Generate a random population and improve every individual.
2. Select, cross over and mutate as in the Genetic Algorithm.
3. Apply local search to each offspring.
4. Form the next population using the chosen survivor strategy.

**Local search** visits conflicting vertices in random order and applies the first vertex recolouring that reduces conflicts. It stops at a valid colouring, a local optimum or the step limit. Setting the limit to `0` disables it.

> **Note:** For the Genetic and Memetic algorithms, the reported colour count is the best valid solution found. It is an upper bound on the chromatic number, not a proof of optimality.

## System Architecture

```mermaid
flowchart TD
    A[Graph Input] --> B[Algorithm Selection]
    B --> C[Parameter Configuration]
    C --> D{Solver}
    D --> E[Backtracking]
    D --> F[Genetic Algorithm]
    D --> G[Memetic Algorithm]
    E --> H[Validation and Results]
    F --> H
    G --> H
    H --> I[Comparison]
    I --> J[Performance Charts]
    I --> K[Experiments]
```

The application separates concerns into three layers: **algorithms** (solving logic), **core** (presets and metrics) and **GUI** (interaction and visualisation). `main.py` connects the solvers to the interface through a common result format.

## Screenshots

### Graph Configuration
Build or load a graph and preview it.

![Graph Configuration](Report%20%26%20Diagrams/Diagrams%20%26%20Screens/GUI%20Screens/40%20vertices%20test/Screenshot%202026-12-14%20001817.png)

### Algorithm Selection
Choose one of the three solvers.

![Algorithm Selection](Report%20%26%20Diagrams/Diagrams%20%26%20Screens/GUI%20Screens/60%20vertices%20test/Screenshot%202026-12-14%20000417.png)

### Parameter Tuning
Configure the algorithm before running it.

![Parameter Tuning](Report%20%26%20Diagrams/Diagrams%20%26%20Screens/GUI%20Screens/60%20vertices%20test/Screenshot%202026-12-14%20000509.png)

### Colouring Result
A Memetic Algorithm solution with its statistics.

![Colouring Result](Report%20%26%20Diagrams/Diagrams%20%26%20Screens/GUI%20Screens/40%20vertices%20test/Screenshot%202026-12-14%20001911.png)

### Algorithm Comparison
All recorded runs, with the best solution highlighted.

![Algorithm Comparison](Report%20%26%20Diagrams/Diagrams%20%26%20Screens/GUI%20Screens/60%20vertices%20test/Screenshot%202026-12-14%20000740.png)

### Execution Time
Execution time of each recorded run.

![Execution Time](Report%20%26%20Diagrams/Diagrams%20%26%20Screens/GUI%20Screens/60%20vertices%20test/Screenshot%202026-12-14%20000810.png)

### Genetic Algorithm Performance
Best fitness across generations.

![Genetic Algorithm Performance](Report%20%26%20Diagrams/Diagrams%20%26%20Screens/GUI%20Screens/60%20vertices%20test/Screenshot%202026-12-14%20000749.png)

### Memetic Algorithm Performance
Convergence with local search.

![Memetic Algorithm Performance](Report%20%26%20Diagrams/Diagrams%20%26%20Screens/GUI%20Screens/60%20vertices%20test/Screenshot%202026-12-14%20000800.png)

### Experiments
Repeated runs across different configurations.

![Experiments](Report%20%26%20Diagrams/Diagrams%20%26%20Screens/GUI%20Screens/60%20vertices%20test/Screenshot%202026-12-14%20000902.png)

## Getting Started

### Prerequisites

- Python 3
- Tkinter (included with most Python installations; on Debian/Ubuntu install `python3-tk`)
- [NetworkX](https://networkx.org/)

### Installation

```bash
git clone https://github.com/M7moudAbdallah01/Graph-Colouring-Problem-AI-Project-.git
cd Graph-Colouring-Problem-AI-Project-
pip install networkx
```

### Run

```bash
python main.py
```

## Usage

1. **Create a graph** by loading a preset, or enter the number of vertices and the edges. Vertices are numbered from `0`, for example `0-1, 0-2, 1-2, 2-3`.
2. **Choose an algorithm.**
3. **Set its parameters** and run it.
4. **Inspect the result:** the coloured graph and its statistics.
5. **Compare** by running other algorithms on the same graph, then explore the charts and experiments.

Self-loops and duplicate edges are rejected.

## Predefined Graphs

| Preset | Vertices | Edges | Structure |
|---|:---:|:---:|---|
| Small | 10 | 15 | Ring with additional chords |
| Medium | 40 | 120 | Circular graph; each vertex linked at offsets 1, 2 and 5 |
| Large | 60 | 240 | Circular graph; each vertex linked at offsets 1, 2, 4 and 7 |

## Default Parameters

| Parameter | Genetic | Memetic |
|---|:---:|:---:|
| Population size | 20 | 20 |
| Maximum generations | 100 | 100 |
| Mutation rate | 0.05 | 0.05 |
| Crossover rate | 0.8 | 0.8 |
| Retries per colour count | 5 | 5 |
| Local search steps | — | 35 |

## Experiments and Analysis

After running algorithms on a graph, open **GA Experiments** or **MA Experiments** from the comparison page.

| Experiment | Values compared |
|---|---|
| Population size | 10, 20, 50, 100 |
| Mutation rate | 0.01, 0.05, 0.1, 0.2 |
| Crossover rate | 0.6, 0.7, 0.8, 0.9 |
| Maximum generations | 50, 100, 150, 200 |
| Local search steps *(Memetic only)* | 0, 10, 25, 50 |
| Parent selection | Tournament, Roulette Wheel |
| Crossover type | One, Two, Three-point |
| Mutation type | Random reset, Conflict-directed |
| Survivor strategy | Elitism, Generational |

The numeric values are suggestions and can be edited in the interface, as can the number of runs per configuration.

**Metrics:** best number of colours, average number of colours, average number of generations and average execution time.

> Evolutionary algorithms are stochastic, so results differ between runs. Compare averages over several runs rather than a single result.

## Project Structure

```
├── main.py                          # Entry point; registers the solvers
├── Algorithms/
│   ├── Backtracking.py              # Exact solver
│   ├── genetic_algorithm.py         # Genetic operators and solver
│   ├── memetic_algorithm.py         # Hybrid solver
│   ├── local_search.py              # Conflict-reducing improvement
│   ├── genetic_experiments.py       # GA experiment runner
│   └── memetic_experiments.py       # MA experiment runner
├── Core/
│   ├── graph_presets.py             # Predefined graphs
│   └── metrics.py                   # Colouring validation and metrics
├── GUI/
│   ├── app.py                       # Navigation and execution control
│   ├── dashboard.py                 # Welcome page
│   ├── graph_input.py               # Graph creation
│   ├── graph_layout.py              # Vertex positioning
│   ├── choose_algorithm.py          # Algorithm selection
│   ├── parameter_tuning.py          # Algorithm configuration
│   ├── results.py                   # Result visualisation
│   ├── comparison.py                # Run comparison
│   ├── experiments_page.py          # Experiments interface
│   └── Performance/                 # Performance and timing charts
└── Report & Diagrams/               # Report, diagrams, screenshots, references
```

## Limitations and Future Work

**Current limitations**

- Backtracking may take a very long time on large or dense graphs.
- Evolutionary methods do not guarantee optimality.
- Graph size in the interface is limited to 100 vertices.
- The window can become unresponsive while a long single run is executing.

**Possible extensions**

- Stronger exact strategies, such as DSATUR ordering and symmetry breaking.
- Running single executions in a background thread, with progress and cancellation.
- Importing standard benchmark instances (for example DIMACS).
- Exporting results to CSV.

## Documentation

- [Project Report](Report%20%26%20Diagrams/Documentation.pdf)
- [Diagrams and Screenshots](Report%20%26%20Diagrams/Diagrams%20%26%20Screens)
- [Research Papers and References](Report%20%26%20Diagrams/papers)

## Teamwork

This project is the result of a genuinely collaborative effort. We worked together through every stage, from studying the problem and reviewing the literature to designing, implementing, testing and documenting the solution. Ideas were discussed openly, challenges were solved jointly and responsibility for the final result is shared by all of us.

---

<div align="center">

**Artificial Intelligence Project · 2026–2027**

</div>
