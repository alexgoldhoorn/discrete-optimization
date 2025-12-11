# Discrete Optimization

Solutions to classic discrete optimization problems from the Coursera [Discrete Optimization](https://www.coursera.org/learn/discrete-optimization) course. Each problem demonstrates different optimization techniques including greedy algorithms, constraint programming, branch-and-bound, and local search heuristics.

## Problems Solved

### 1. [Knapsack Problem](./knapsack)
**Problem:** Select items to maximize value while staying within weight capacity.

**Techniques Used:**
- Greedy algorithm (value/weight ratio)
- Branch and bound with pruning
- Dynamic programming

**Example:** `python knapsack/solver.py knapsack/data/ks_100_0`

---

### 2. [Traveling Salesman Problem (TSP)](./tsp)
**Problem:** Find the shortest route visiting all cities exactly once.

**Techniques Used:**
- Greedy nearest-neighbor heuristic
- 2-opt local search improvement
- 3-opt optimization
- Multiple starting points

**Example:** `python tsp/solver.py tsp/data/tsp_100_1`

---

### 3. [Graph Coloring](./coloring)
**Problem:** Color graph nodes so no adjacent nodes share the same color, minimizing total colors used.

**Techniques Used:**
- Greedy coloring by degree
- Backtracking search
- Constraint satisfaction

**Example:** `python coloring/solver.py coloring/data/gc_50_1`

---

### 4. [Facility Location](./facility)
**Problem:** Determine which facilities to open and assign customers to minimize setup and transportation costs.

**Techniques Used:**
- Trivial greedy algorithm
- Mixed Integer Programming (MIP) using Pyomo
- NEOS Server for solving large instances
- Result caching and visualization

**Example:** `python facility/solver.py facility/data/fl_25_2`

**Note:** The facility location solver can generate AMPL-format files and submit to NEOS server for optimal solutions on larger instances.

---

### 5. [Vehicle Routing Problem (VRP)](./vrp)
**Problem:** Plan routes for multiple vehicles to serve customers with minimum total distance.

**Status:** Basic implementation (see directory for details)

---

## Project Structure

```
discrete-optimization/
├── knapsack/          # Knapsack problem solver
│   ├── solver.py      # Main solver
│   ├── branch_bound.py # Branch & bound implementation
│   └── data/          # Test instances
├── tsp/               # Traveling Salesman Problem
│   ├── solver.py      # Greedy + local search
│   └── data/          # TSP instances
├── coloring/          # Graph coloring problem
│   ├── solver.py      # Constraint-based solver
│   └── data/          # Graph instances
├── facility/          # Facility location problem
│   ├── solver.py      # Main solver interface
│   ├── facsolver.py   # Custom heuristics
│   ├── model_solver.py # Pyomo MIP model
│   └── data/          # Problem instances
└── vrp/               # Vehicle routing (basic)
    ├── solver.py
    └── data/
```

## Requirements

```bash
# Basic requirements
pip install numpy matplotlib

# For facility location MIP solver (optional)
pip install pyomo

# Note: Pyomo requires a solver backend like GLPK, CPLEX, or Gurobi
# Or use NEOS server for remote solving (free, requires internet)
```

## Usage

Each problem follows the same interface:

```bash
python <problem>/solver.py <problem>/data/<instance_file>
```

### Examples

```bash
# Knapsack with 100 items
python knapsack/solver.py knapsack/data/ks_100_0

# TSP with 100 cities
python tsp/solver.py tsp/data/tsp_100_1

# Graph coloring with 50 nodes
python coloring/solver.py coloring/data/gc_50_1

# Facility location with 25 facilities
python facility/solver.py facility/data/fl_25_2
```

## Key Implementation Highlights

### Knapsack - Branch & Bound
The branch-and-bound implementation (`knapsack/branch_bound.py`) uses:
- Upper bound estimation via fractional relaxation
- Best-first search strategy
- Pruning of suboptimal branches

### TSP - Local Search Improvements
Multiple optimization passes (`tsp/solver.py`):
1. Greedy construction from different starting points
2. 2-opt edge swapping for local improvements
3. 3-opt for more complex neighborhood exploration

### Facility Location - Hybrid Approach
Combines multiple strategies (`facility/solver.py`, `facility/model_solver.py`):
- Greedy heuristic for quick solutions
- MIP formulation for optimal solutions
- Result caching to avoid re-solving
- Partial problem solving for large instances

### Graph Coloring - Constraint Satisfaction
Uses graph structure properties (`coloring/solver.py`):
- Node ordering by degree (most constrained first)
- Greedy color assignment with backtracking
- Color reduction heuristics

## Performance Notes

| Problem | Small Instances | Large Instances | Approach |
|---------|----------------|-----------------|----------|
| Knapsack | Optimal (B&B) | Good (B&B with pruning) | Branch & Bound |
| TSP | Good (2-opt) | Heuristic (greedy+2-opt) | Local Search |
| Coloring | Good | Heuristic | Greedy + Backtrack |
| Facility | Optimal (MIP) | Good (partial solving) | Mixed approaches |

## Course Information

These implementations were created as part of the Coursera course:
- **Course:** [Discrete Optimization](https://www.coursera.org/learn/discrete-optimization)
- **Institution:** The University of Melbourne
- **Instructor:** Professor Pascal Van Hentenryck

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Course materials and problem instances from the Discrete Optimization course
- NEOS Server for computational optimization resources
- Pyomo framework for mathematical programming
