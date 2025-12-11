# Vehicle Routing Problem (VRP)

## Problem Description

The Vehicle Routing Problem is a generalization of the Traveling Salesman Problem. Given:
- A fleet of vehicles with limited capacity
- A set of customers with demands
- A central depot

Find routes for vehicles that:
1. Start and end at the depot
2. Visit each customer exactly once
3. Respect vehicle capacity constraints
4. Minimize total distance traveled

## Applications

- Package delivery (UPS, FedEx, Amazon)
- Food delivery (DoorDash, Uber Eats)
- Waste collection
- School bus routing
- Maintenance service routing

## Status

This directory contains a basic implementation. For a more complete VRP solver, see the [CVRPTW project](https://github.com/alexgoldhoorn/cvrptw) which includes:
- Time windows
- Multiple solver approaches (OR-Tools)
- Visualization
- Extensive testing

## Files

- `solver.py`: Basic VRP implementation
- `data/`: VRP problem instances

## Usage

```bash
python solver.py data/<instance>
```

## Related Problems

- **TSP**: VRP with 1 vehicle, infinite capacity
- **CVRP**: Capacitated VRP (this problem)
- **VRPTW**: VRP with Time Windows (customers have time windows)
- **VRPPD**: VRP with Pickup and Delivery
- **MDVRP**: Multi-Depot VRP

## References

- [Vehicle Routing Problem - Wikipedia](https://en.wikipedia.org/wiki/Vehicle_routing_problem)
- [CVRPTW Solver Implementation](https://github.com/alexgoldhoorn/cvrptw)
- [Google OR-Tools VRP](https://developers.google.com/optimization/routing)
