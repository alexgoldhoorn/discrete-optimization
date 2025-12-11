# Knapsack Problem

## Problem Description

The knapsack problem is a classic optimization problem: given a set of items, each with a weight and a value, determine which items to include in a collection so that the total weight is less than or equal to a given limit and the total value is as large as possible.

## Algorithm

This implementation uses **Branch and Bound** (`branch_bound.py`) with the following optimizations:

### Key Techniques:
1. **Fractional Relaxation for Upper Bounds**: When branching, calculate an optimistic upper bound by allowing fractional items
2. **Best-First Search**: Explore the most promising branches first
3. **Pruning**: Discard branches that cannot possibly lead to better solutions than the current best

### Algorithm Flow:
```
1. Sort items by value/weight ratio (descending)
2. Create root node with no items selected
3. While nodes exist:
   a. Pop node with best upper bound
   b. If node is complete solution:
      - Update best solution if better
   c. Else:
      - Branch into two children:
        * Include next item (if feasible)
        * Exclude next item
   d. Calculate upper bounds for children
   e. Prune if bound <= current best value
   f. Add viable children to queue
```

## Files

- `solver.py`: Main entry point, parses input and calls the solver
- `branch_bound.py`: Branch and bound implementation
- `data/`: Test instances of varying sizes

## Usage

```bash
python solver.py data/ks_30_0
```

## Test Instances

| Instance | Items | Capacity | Description |
|----------|-------|----------|-------------|
| ks_30_0 | 30 | 100,000 | Small, fast to solve optimally |
| ks_50_0 | 50 | 341,045 | Medium, branch & bound works well |
| ks_200_0 | 200 | 100,000 | Larger, more challenging |
| ks_400_0 | 400 | 9,486,367 | Large, heuristic may be needed |
| ks_1000_0 | 1000 | 100,000 | Very large, requires good pruning |
| ks_10000_0 | 10000 | 1,000,000 | Extremely large, may timeout |

## Output Format

```
<total_value> <optimality_flag>
<item_0_taken> <item_1_taken> ... <item_n-1_taken>
```

Where:
- `total_value`: Sum of values of selected items
- `optimality_flag`: 0 if optimal, 1 if heuristic
- `item_i_taken`: 1 if item is in knapsack, 0 otherwise

## Performance

For small to medium instances (< 500 items), branch and bound typically finds optimal solutions quickly. For larger instances, the search space grows exponentially and heuristic approaches may be more practical.

## References

- [Knapsack Problem - Wikipedia](https://en.wikipedia.org/wiki/Knapsack_problem)
- [Branch and Bound - Wikipedia](https://en.wikipedia.org/wiki/Branch_and_bound)
