# Facility Location Problem

## Problem Description

The facility location problem determines:
1. **Which facilities to open** from a set of potential locations (each with a setup cost)
2. **How to assign customers** to open facilities (considering transportation costs)

The goal is to minimize the total cost = setup costs + transportation costs.

This is a classic problem in operations research with applications in:
- **Warehouse placement** for distribution networks
- **Data center location** for cloud services
- **Hospital/school placement** in urban planning
- **Cell tower placement** in telecommunications

## Algorithm

This implementation provides **multiple solving approaches**:

### 1. Trivial Greedy (`facsolver.py`)
```
Open facilities sequentially
Assign customers to nearest open facility with capacity
Continue until all customers served
```

Fast but often suboptimal.

### 2. Mixed Integer Programming (`model_solver.py`)
Formulates as a MIP problem using **Pyomo**:

**Decision Variables:**
- `x[i]` = 1 if facility i is opened, 0 otherwise
- `y[i,j]` = 1 if customer j is assigned to facility i, 0 otherwise

**Objective:**
```
minimize: Σ(setup_cost[i] * x[i]) + Σ(distance[i,j] * y[i,j])
```

**Constraints:**
- Each customer assigned to exactly one facility
- Customer only assigned to open facilities
- Facility capacity not exceeded

Can be solved with:
- **Local solvers**: GLPK, CPLEX, Gurobi (if installed)
- **NEOS Server**: Free remote solving service

### 3. Hybrid Approach (`solver.py`)
The main solver combines:
- Quick greedy solution for upper bound
- MIP optimization for better solutions
- Result caching (avoids re-solving)
- Partial problem solving for large instances

### 4. Advanced: Partial Problem Decomposition
For very large instances:
- Solve subproblems independently
- Merge solutions
- Refine with local search

## Files

- `solver.py`: Main entry point with hybrid approach
- `facsolver.py`: Greedy heuristics
- `model_solver.py`: Pyomo MIP formulation
- `utils.py`: Helper functions (distance, cost calculation)
- `submit.py`: Coursera submission script
- `data/`: Problem instances

## Input Format

```
<num_facilities> <num_customers>
<setup_cost_0> <capacity_0> <x_0> <y_0>
<setup_cost_1> <capacity_1> <x_1> <y_1>
...
<demand_0> <x_0> <y_0>
<demand_1> <x_1> <y_1>
...
```

First `num_facilities` lines: facility data (setup cost, capacity, location)
Next `num_customers` lines: customer data (demand, location)

## Usage

### Basic Usage
```bash
python solver.py data/fl_25_2
```

### With Pyomo and Local Solver
```bash
# Requires: pip install pyomo
# And a solver like GLPK: sudo apt-get install glpk-utils
python solver.py data/fl_25_2
```

### With NEOS Server (for optimal solutions)
The solver can automatically submit large problems to NEOS:
```python
# Edit model_solver.py to enable NEOS
solver_manager = SolverManagerFactory('neos')
```

## Test Instances

| Instance | Facilities | Customers | Difficulty |
|----------|-----------|-----------|------------|
| fl_25_2 | 25 | 50 | Small, MIP solves quickly |
| fl_50_6 | 50 | 100 | Medium |
| fl_100_7 | 100 | 100 | Larger, MIP may be slow |
| fl_100_1 | 100 | 1000 | Many customers |
| fl_200_7 | 200 | 800 | Large |
| fl_2000_2 | 2000 | 2000 | Very large, partial solving needed |

## Output Format

```
<total_cost> <optimality_flag>
<facility_customer_0> <facility_customer_1> ... <facility_customer_n-1>
```

Where:
- `total_cost`: Total setup + transportation cost
- `optimality_flag`: 0 if optimal, 1 if heuristic
- `facility_customer_i`: Index of facility serving customer i

## Result Caching

The solver caches results in JSON files (`<hash>.dat_results.json`):
- Avoids re-solving same instances
- Stores best known solutions
- Tracks solution quality over time

## Visualization

The solver can generate plots showing:
- Facility locations (circles, size = capacity)
- Customer locations (dots)
- Assignments (lines connecting customers to facilities)

```python
# Uncomment in solver.py to enable
show_plot(customers, facilities)
```

## MIP Formulation Details

The facility location problem is a **capacitated facility location problem (CFLP)**.

### Complexity:
- **NP-hard** to solve optimally
- **Fixed-charge problem**: setup costs create discontinuities
- **Capacity constraints**: make it harder than uncapacitated version

### Solution Approaches:
1. **Exact**: Branch and bound, MIP solvers
2. **Heuristic**: Greedy, local search, genetic algorithms
3. **Approximation**: Algorithms with proven bounds

For small/medium instances, modern MIP solvers (CPLEX, Gurobi) can find optimal solutions quickly.

## Requirements

```bash
# Basic (greedy only)
pip install numpy matplotlib

# For MIP solving
pip install pyomo

# For local solving (optional)
sudo apt-get install glpk-utils  # or install CPLEX/Gurobi

# For NEOS server (optional, requires internet)
# No additional install needed, uses web API
```

## References

- [Facility Location Problem - Wikipedia](https://en.wikipedia.org/wiki/Facility_location_problem)
- [Pyomo Documentation](https://pyomo.readthedocs.io/)
- [NEOS Server](https://neos-server.org/)
