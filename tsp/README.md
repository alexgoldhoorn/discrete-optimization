# Traveling Salesman Problem (TSP)

## Problem Description

The Traveling Salesman Problem asks: Given a list of cities and the distances between each pair of cities, what is the shortest possible route that visits each city exactly once and returns to the origin city?

This is an NP-hard problem in combinatorial optimization, important in operations research and theoretical computer science.

## Algorithm

This implementation uses a **hybrid approach** combining construction heuristics with local search improvement:

### 1. Greedy Nearest Neighbor Construction
```
Start from a random city
While unvisited cities remain:
  Move to the nearest unvisited city
Return to starting city
```

### 2. Multi-Start Optimization
- Try greedy construction from multiple different starting cities
- Keep the best initial tour found

### 3. Local Search: 2-opt
The 2-opt algorithm improves a tour by removing two edges and reconnecting the tour in a different way:

```
For each pair of edges (i,i+1) and (j,j+1):
  If swapping these edges reduces tour length:
    Perform the swap
    Restart search
```

This continues until no improving swap can be found (local optimum).

### 4. Local Search: 3-opt (Optional)
Similar to 2-opt but considers removing three edges and reconnecting in all possible ways. More powerful but computationally expensive.

## Files

- `solver.py`: Main implementation with greedy, 2-opt, and 3-opt
- `data/`: TSP instances with varying numbers of cities

## Usage

```bash
python solver.py data/tsp_51_1
```

## Test Instances

| Instance | Cities | Description |
|----------|--------|-------------|
| tsp_51_1 | 51 | Small, good for testing |
| tsp_100_1 - tsp_100_4 | 100 | Medium size, 2-opt works well |
| tsp_200_1 | 200 | Larger, more challenging |
| tsp_574_1 | 574 | Large, requires efficient implementation |
| tsp_1889_1 | 1,889 | Very large, may need better heuristics |
| tsp_33810_1 | 33,810 | Extremely large, challenging |

## Output Format

```
<tour_length> <optimality_flag>
<city_0> <city_1> ... <city_n-1>
```

Where:
- `tour_length`: Total distance of the tour
- `optimality_flag`: 0 if optimal, 1 if heuristic
- `city_i`: Index of city at position i in the tour

## Algorithm Complexity

- **Greedy Nearest Neighbor**: O(n²)
- **2-opt**: O(n²) per iteration, may need many iterations
- **3-opt**: O(n³) per iteration

For large instances, the number of iterations becomes the limiting factor.

## Performance Tips

1. **For small instances (<200 cities)**: Run 2-opt to convergence from multiple starting points
2. **For medium instances (200-2000 cities)**: Use 2-opt with time limits
3. **For large instances (>2000 cities)**: Consider only a limited number of 2-opt moves or use more sophisticated heuristics

## Visualization

The solver can generate matplotlib plots of tours (optional, requires matplotlib):

```python
# Uncomment plot functions in solver.py to visualize
import matplotlib.pyplot as plt
# ... plotting code ...
```

## References

- [Traveling Salesman Problem - Wikipedia](https://en.wikipedia.org/wiki/Travelling_salesman_problem)
- [2-opt - Wikipedia](https://en.wikipedia.org/wiki/2-opt)
- [Lin-Kernighan Heuristic](https://en.wikipedia.org/wiki/Lin%E2%80%93Kernighan_heuristic)
