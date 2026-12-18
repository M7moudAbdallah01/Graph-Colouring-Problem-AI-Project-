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
- [Key Features](#key-features)
- [Algorithms](#algorithms)
- [Screenshots](#screenshots)
- [Getting Started](#getting-started)
- [Usage](#usage)
- [Default Parameters](#default-parameters)
- [Project Structure](#project-structure)
- [Documentation](#documentation)
- [Teamwork](#teamwork)

## Overview

Given a graph of vertices and edges, the **Graph Colouring Problem** asks for a colour assignment in which no two adjacent vertices share a colour, using as few colours as possible. That minimum is the graph’s **chromatic number**.

The problem is NP-hard and underlies practical tasks such as timetabling, register allocation and frequency assignment.

This project implements three solving strategies and provides an interactive environment to run them, visualise their solutions and compare their behaviour on the same graph.

## Key Features

- **Flexible graph input:** define a custom graph of up to 100 vertices, or load a predefined graph with 10, 40 or 60 vertices.
- **Visual results:** view the coloured graph together with the number of colours, execution time and search statistics.
- **Parameter tuning:** configure each algorithm before running it.
- **Side-by-side comparison:** compare runs, highlight the best solution and chart execution times.
- **Convergence analysis:** plot best fitness across generations for the evolutionary algorithms.
- **Experiments:** repeat runs while varying parameters, selection, crossover, mutation or survivor strategy.

## Algorithms

| Algorithm | Type | Optimality | Best suited for |
|---|---|---|---|
| Backtracking Search | Exact | Guaranteed | Small or well-structured graphs |
| Genetic Algorithm | Metaheuristic | Not guaranteed | Exploring large search spaces |
| Memetic Algorithm | Hybrid metaheuristic | Not guaranteed | Combining exploration with local refinement |

### Backtracking Search

Tries `k = 1, 2, 3, …` colours until a valid colouring is found, undoing assignments that lead to conflicts. Vertices can be processed in their **original** order or in descending **degree** order. Its worst-case running time grows exponentially with graph size.

### Genetic Algorithm

Each chromosome is a list holding one colour per vertex. Fitness rewards fewer conflicting edges:

```
fitness = 1 / (1 + conflicts)
```

| Operator | Options |
|---|---|
| Selection | Tournament, Roulette Wheel |
| Crossover | One-point, Two-point, Three-point |
| Mutation | Random reset, Conflict-directed |
| Survivor strategy | Elitism, Generational |

### Memetic Algorithm

Extends the Genetic Algorithm with **local search**. The initial population and every offspring are refined by recolouring conflicting vertices whenever this reduces the number of conflicts.

> **Note:** For the Genetic and Memetic algorithms, the reported colour count is the best valid solution found. It is an upper bound on the chromatic number, not a proof of optimality.

## Screenshots

### Graph Configuration
![Graph configuration](Report%20%26%20Diagrams/Diagrams%20%26%20Screens/GUI%20Screens/40%20vertices%20test/Screenshot%202026-12-14%20001817.png)

### Colouring Result
![Memetic Algorithm result](Report%20%26%20Diagrams/Diagrams%20%26%20Screens/GUI%20Screens/40%20vertices%20test/Screenshot%202026-12-14%20001911.png)

### Algorithm Comparison
![Algorithm comparison](Report%20%26%20Diagrams/Diagrams%20%26%20Screens/GUI%20Screens/60%20vertices%20test/Screenshot%202026-12-14%20000740.png)

### Experiments
![Genetic Algorithm experiments](Report%20%26%20Diagrams/Diagrams%20%26%20Screens/GUI%20Screens/60%20vertices%20test/Screenshot%202026-12-14%20000902.png)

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

## Default Parameters

| Parameter | Genetic | Memetic |
|---|:---:|:---:|
| Population size | 20 | 20 |
| Maximum generations | 100 | 100 |
| Mutation rate | 0.05 | 0.05 |
| Crossover rate | 0.8 | 0.8 |
| Retries per colour count | 5 | 5 |
| Local search steps | — | 35 |

## Project Structure

```
├── main.py                  # Application entry point
├── Algorithms/              # Backtracking, Genetic, Memetic, local search, experiments
├── Core/                    # Graph presets and metrics
├── GUI/                     # Application pages and graph layout
│   └── Performance/         # Performance and comparison charts
└── Report & Diagrams/       # Documentation, diagrams, screenshots and references
```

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