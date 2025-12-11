# import pyomo.environ as pyo
import pyomo.environ as pyo
from pyomo.opt import SolverFactory
import numpy as np

from utils import length, total_cost, log
from facsolver import Problem, FSolver


class FModelSolver:
    def __init__(self, customers, facilities, partial=True, debug=True):
        self.customers = customers
        self.facilities = facilities
        self.debug = debug
        self.partial = partial

        self.problem = Problem(customers, facilities)
        # self.solution = Solution(self.problem)
        self.model = None
        self.solution = None

    def create_model(self):
        assert self.model is None
        model = pyo.ConcreteModel()
        # model.dual = Suffix(direction=Suffix.IMPORT)

        facilities = list(range(self.problem.n_facilities))
        customers = list(range(self.problem.n_customers))
        cost_per_facility = self.problem.setup_cost_per_facility()
        capacity_per_facility = self.problem.capacity_per_facility()
        demand_per_customer = self.problem.demand_per_customer()
        dist_fc = self.problem.fc_dist_matrix()

        model.x = pyo.Var(facilities, domain=pyo.Binary)  # facility can be open or not
        model.y = pyo.Var(facilities, customers,
                      domain=pyo.Binary)  # customer can be supplied by customer or not

        model.Cost = pyo.Objective(
            expr=pyo.summation(cost_per_facility, model.x) + pyo.summation(dist_fc, model.y),
            sense=pyo.minimize
        )

        model.constraint_max_capacity_facility = pyo.ConstraintList()
        for f in facilities:
            model.constraint_max_capacity_facility.add(
                sum([model.y[f, c] * demand_per_customer[c] for c in customers])
                <= model.x[f] * capacity_per_facility[f]
            )
        model.constraint_one_fac_per_customer = pyo.ConstraintList()
        for c in customers:
            model.constraint_one_fac_per_customer.add(
                sum(model.y[f, c] for f in facilities) == 1
            )

        self.model = model

    def solve_model(self):
        # Create a solver
        self.create_model()
        solver = pyo.SolverFactory('cbc')  # glpk')
        solver.options["threads"] = 10
        # options="threads=4", tee=True)
        results = solver.solve(self.model)
        results.write()
        solution = [
            list(
                [self.model.y[f, c]() for f in range(self.problem.n_facilities)]
            ).index(1)
            for c in range(self.problem.n_customers)
        ]
        return solution

    def create_partial_model(self, customers, facilities):
        # assert self.model is None
        model = pyo.ConcreteModel()
        # model.dual = Suffix(direction=Suffix.IMPORT)
        #  cost_per_facility = self.problem.setup_cost_for_facilities(facilities)
        #  capacity_per_facility = self.problem.capacity_for_facilities(facilities)
        #  demand_per_customer = self.problem.demand_for_customers(customers)
        #  dist_fc = self.problem.fc_dist_matrix_for(facilities, customers)

        cost_per_facility = self.problem.setup_cost_per_facility()
        capacity_per_facility = self.problem.capacity_per_facility()
        demand_per_customer = self.problem.demand_per_customer()
        dist_fc = self.problem.fc_dist_matrix()

        model.x = pyo.Var(facilities, domain=pyo.Binary)  # facility can be open or not
        model.y = pyo.Var(facilities, customers,
                      domain=pyo.Binary)  # customer can be supplied by customer or not

        model.Cost = pyo.Objective(
            expr=pyo.summation(cost_per_facility, model.x) + pyo.summation(dist_fc, model.y),
            sense=pyo.minimize
        )

        model.constraint_max_capacity_facility = pyo.ConstraintList()
        for f in facilities:
            model.constraint_max_capacity_facility.add(
                sum([model.y[f, c] * demand_per_customer[c] for c in customers])
                <= model.x[f] * capacity_per_facility[f]
            )
        model.constraint_one_fac_per_customer = pyo.ConstraintList()
        for c in customers:
            model.constraint_one_fac_per_customer.add(
                sum(model.y[f, c] for f in facilities) == 1
            )

        self.model = model

    def customers_for_location(self, start_x, start_y, end_x, end_y):
        customers = [
            c.index for c in self.problem.customers
            if start_x <= c.location.x <= end_x and start_y <= c.location.y <= end_y
        ]
        return customers

    def solve_partial_cell(self, start_x, start_y, end_x, end_y):
        customers_in_loc = self.customers_for_location(start_x, start_y, end_x, end_y)
        if len(customers_in_loc) == 0:
            if self.debug:
                log("No customers in cell.")
            return False

        facilities = self.solution.facilities_of_customers(customers_in_loc)
        customers = set(customers_in_loc)
        for f in facilities:
            f_customers = self.solution.customers_per_facility(f)
            customers = customers.union(f_customers)

        customers = list(customers)

        if self.debug:
            log(f"Partial cell: #customers={len(customers)}, #facilities={len(facilities)}.")

        # Create a solver
        self.create_partial_model(customers, facilities)
        solver = pyo.SolverFactory('cbc')  # glpk')
        solver.options["threads"] = 10
        # options="threads=4", tee=True)
        results = solver.solve(self.model)
        #results.write()

        for c in customers:
            fi = list([self.model.y[f, c]() for f in facilities]).index(1)
            f = facilities[fi]
            self.solution.set(f, c, False)

        return True

    def solve_partial(self):
        fsolver = FSolver(self.problem.customers, self.problem.facilities)
        fsolver.greedy()
        self.solution = fsolver.solution
        log(f"Greedy solution: {self.solution.current_cost()}")

        min_x, max_x = self.problem.get_x_min_max()
        min_y, max_y = self.problem.get_y_min_max()

        x_cnt = 5
        y_cnt = 5
        start_x = min_x
        step_x = (max_x - min_x) / x_cnt
        step_y = (max_y - min_y) / y_cnt
        cell = 0

        for xi in range(x_cnt):
            end_x = start_x + step_x
            start_y = min_y
            for yi in range(y_cnt):
                end_y = start_y + step_y
                if self.solve_partial_cell(start_x, start_y, end_x, end_y):
                    log(f"Cell {cell}: {self.solution.current_cost()}")
                start_y = end_y
                cell += 1
            start_x = end_x

        return self.solution.to_array()

    def solve(self):
        # self.greedy()
        # return self.solve_model()
        return self.solve_partial()


def solve(facilities, solution):
    solution = FModelSolver(facilities, solution).solve()
    return solution
