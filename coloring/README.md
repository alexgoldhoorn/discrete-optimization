# Graph Coloring Problem

## Problem Description

The graph coloring problem asks: Given an undirected graph, assign colors to each vertex such that no two adjacent vertices share the same color, using the minimum number of colors possible.

This problem has applications in:
- **Register allocation** in compilers
- **Scheduling problems** (exam scheduling, timetabling)
- **Frequency assignment** in mobile networks
- **Sudoku** puzzles (a special case of graph coloring)

## Algorithm

This implementation uses a **constraint satisfaction** approach with greedy heuristics:

### Key Techniques:

#### 1. Greedy Coloring by Degree
```
Sort vertices by degree (descending)
For each vertex v:
  Find the smallest color not used by neighbors
  Assign that color to v
```

Vertices with more neighbors (higher degree) are colored first, as they have more constraints.

#### 2. Node Class with Constraint Tracking
The `Node` class (`solver.py`) maintains:
- List of neighboring nodes
- Set of available colors
- Current color assignment

#### 3. Backtracking (Optional Enhancement)
When a vertex cannot be colored with available colors:
- Backtrack to previous decisions
- Try alternative color assignments
- Continue until solution found or search space exhausted

### Algorithm Flow:
```
1. Build graph from edge list
2. Calculate degree for each node
3. Sort nodes by degree (descending)
4. Initialize color set for each node
5. For each node in sorted order:
   a. Try to assign lowest available color
   b. Remove this color from neighbors' available colors
   c. If no color available, increase total colors
6. Optionally: try to reduce colors by swapping
```

## Files

- `solver.py`: Main implementation with Node and Nodes classes
- `data/`: Graph instances in edge list format

## Input Format

```
<num_nodes> <num_edges>
<node1> <node2>
<node1> <node3>
...
```

Each line after the first specifies an edge between two nodes.

## Usage

```bash
python solver.py data/gc_50_1
```

## Test Instances

| Instance | Nodes | Edges | Description |
|----------|-------|-------|-------------|
| gc_20_1 | 20 | ~40 | Small, easy |
| gc_50_1 | 50 | ~200 | Medium, greedy works well |
| gc_70_1 | 70 | ~300 | Larger graph |
| gc_100_1 | 100 | ~500 | Challenging |
| gc_250_1 | 250 | ~3000 | Large, dense graph |
| gc_500_1 | 500 | ~12000 | Very large |

## Output Format

```
<num_colors> <optimality_flag>
<color_node_0> <color_node_1> ... <color_node_n-1>
```

Where:
- `num_colors`: Total number of colors used
- `optimality_flag`: 0 if optimal, 1 if heuristic
- `color_node_i`: Color assigned to node i (0-indexed)

## Graph Theory Background

### Chromatic Number
The **chromatic number** χ(G) is the minimum number of colors needed to color graph G.

- **Complete graph K_n**: χ(K_n) = n (all vertices connected)
- **Bipartite graph**: χ = 2 (vertices can be split into two independent sets)
- **Planar graph**: χ ≤ 4 (Four Color Theorem)
- **General graph**: Finding χ(G) is NP-hard

### Greedy Upper Bound
The greedy algorithm guarantees at most Δ+1 colors, where Δ is the maximum degree.

### Welsh-Powell Algorithm
Sort vertices by degree and color greedily - often gives good results in practice.

## Performance

The greedy approach is fast (O(V + E)) but may not find the optimal coloring. For optimal solutions, more sophisticated techniques are needed:
- **Branch and bound**
- **Integer programming**
- **Constraint programming** solvers (CP-SAT, etc.)

## References

- [Graph Coloring - Wikipedia](https://en.wikipedia.org/wiki/Graph_coloring)
- [Greedy Coloring - Wikipedia](https://en.wikipedia.org/wiki/Greedy_coloring)
- [Welsh-Powell Algorithm](https://en.wikipedia.org/wiki/Greedy_coloring#Welsh%E2%80%93Powell_algorithm)
