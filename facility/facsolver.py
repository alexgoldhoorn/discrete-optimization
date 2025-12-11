from utils import length, total_cost, log
import numpy as np
import copy


class Problem:
    def __init__(self, customers, facilities):
        self.customers = customers
        self.facilities = facilities
        self._fc_dist = None
        self._calc_dist()

    def _calc_dist(self):
        # calc facility-customer cost
        self._fc_dist = np.zeros((self.n_facilities, self.n_customers))
        for i in range(self.n_facilities):
            for j in range(self.n_customers):
                self._fc_dist[i][j] = length(self.customers[j].location,
                                             self.facilities[i].location)

    @property
    def n_facilities(self):
        return len(self.facilities)

    @property
    def n_customers(self):
        return len(self.customers)

    def setup_cost_per_facility(self):
        return [f.setup_cost for f in self.facilities]

    def capacity_per_facility(self):
        return [f.capacity for f in self.facilities]

    def demand_per_customer(self):
        return [c.demand for c in self.customers]

    def setup_cost_for_facilities(self, facilities):
        return [self.facilities[f].setup_cost for f in facilities]

    def capacity_for_facilities(self, facilities):
        return [self.facilities[f].capacity for f in facilities]

    def demand_for_customers(self, customers):
        return [self.customers[c].demand for c in customers]

    def fc_dist(self, fi, ci):
        """ Returns the distance between facility fi and customer ci. """
        return self._fc_dist[fi, ci]

    def fc_dist_matrix(self):
        return copy.deepcopy(self._fc_dist)

    def fc_dist_matrix_for(self, facilities, customers):
        fc_dist = {(f, c): self._fc_dist[f, c] for f in facilities for c in customers}
        return fc_dist

    def cost(self, fi, ci):
        """ Calculate the cost for assigning facility fi to customer ci or np.nan if it does not has enough capacity. """
        if self.facilities[fi].capacity >= self.customers[ci].demand:
            return self.fc_dist(fi, ci) + self.facilities[fi].setup_cost_per_item * self.customers[
                ci].demand  # * fac_cost_w # fac_cost_w * f.setup_cost
        return np.nan

    def has_potential_capacity_for_customer(self, fi, ci):
        """ Faculty fi has potentially capacity for customer ci. """
        return self.facilities[fi].capacity >= self.customers[ci].demand

    def cost_per_facility_for_customer(self, ci):
        """ Return list of costs per (feasible) facility for a customer, for non-feasible it sets np.nan as cost. """
        return [self.cost(fi, ci) for fi in range(self.n_facilities)]

    def get_x_min_max(self):
        cust_x = [c.location.x for c in self.customers]
        fac_x = [f.location.x for f in self.facilities]
        return min([min(cust_x), min(fac_x)]), max([max(cust_x), max(fac_x)])

    def get_y_min_max(self):
        cust_y = [c.location.y for c in self.customers]
        fac_y = [f.location.y for f in self.facilities]
        return min([min(cust_y), min(fac_y)]), max([max(cust_y), max(fac_y)])

    @property
    def total_demand(self):
        """ Returns total demand of all customers. """
        return sum([c.demand for c in self.customers])


class Solution:
    def __init__(self, problem: Problem):
        self.problem = problem

        self._solution = [-1] * problem.n_customers
        self._fac_capacity_remaining = [f.capacity for f in problem.facilities]

    def capacity_remaining(self, fi):
        return self._fac_capacity_remaining[fi]

    def capacity_free_after_customer(self, fi, ci):
        """ Free faculty fi capacity after applying customer ci in current solution. """
        return self.capacity_remaining(fi) - self.problem.customers[ci].demand

    def has_capacity_free_for_customer(self, fi, ci):
        """ Faculty fi has capacity for customer ci in current solution. """
        return self.capacity_remaining(fi) >= self.problem.customers[ci].demand

    def set(self, fi, ci, check=True):
        """ Assign facility fi to customer ci. """
        if self._solution[ci] == fi:
            return

        demand = self.problem.customers[ci].demand

        # check if it had already a facility and free capacity
        # assert self._solution[ci] == -1
        old_fi = self._solution[ci]
        if old_fi != -1:
            self._fac_capacity_remaining[old_fi] += demand

        # assign new facility and reduce available capacity
        self._solution[ci] = fi
        assert not check or demand <= self._fac_capacity_remaining[fi]  # maybe return false?
        self._fac_capacity_remaining[fi] -= demand

    def get(self, ci):
        """ Get solution (facility) for customer ci. """
        return self._solution[ci]

    def to_array(self):
        """ Returns solution as list of facility index per customer (in order of customers). """
        return self._solution  # TODO: copy

    def cost_per_customer(self):
        """ Returns list of costs per customer for current solution. """
        return [self.problem.cost(self._solution[c], c) for c in range(self.problem.n_customers)]

    def current_cost(self):
        """ Calculates the current total solution cost. """
        return total_cost(self.problem.customers, self.problem.facilities, self._solution)

    def customers_per_facility(self, fi):
        """ Get all customers for facility fi. """
        return [ci for ci in range(self.problem.n_customers) if self._solution[ci] == fi]

    def facilities_of_customers(self, customers):
        return np.unique([self._solution[c] for c in customers])

    def is_set(self):
        return np.all(np.array(self._solution) >= 0)


class FSolver:
    def __init__(self, customers, facilities, debug=True):
        self.customers = customers
        self.facilities = facilities
        self.debug = debug

        self.problem = Problem(customers, facilities)
        self.solution = Solution(self.problem)

    def log(self, s):
        if self.debug:
            log(s)

    def greedy(self, start_i=0):
        self.log("Starting greedy")
        for ci in list(range(start_i, self.problem.n_customers)) + list(range(start_i)):
            facility_index = -1
            closest_dist = -1.0
            for f in self.problem.facilities:
                if self.solution.has_capacity_free_for_customer(f.index, ci):
                    d = self.problem.cost(f.index, ci)
                    if d < closest_dist or closest_dist == -1:
                        facility_index = f.index
                        closest_dist = d

            self.solution.set(facility_index, ci)
        self.log("Finished greedy")

    def try_switch(self, fi, old_fi, min_capacity, max_capacity, ci, old_cost_c, new_cost_c):
        # find customers q that have facility f:
        #   such that sum of their demands>= -capacity_left
        #   AND sum of their cost befor + cost_f[old_f] <= sum of their cost after + cost_f[f]
        # TODO HERE

        # Find current customers in facility
        cust_f = self.solution.customers_per_facility(fi)
        # Remove customers with too high demand
        cust_f = list(filter(lambda c: self.problem.customers[c].demand <= max_capacity, cust_f))

        # demand for all
        test_customers = [self.problem.customers[i] for i in cust_f]
        demand_oc = [c.demand for c in test_customers]

        if sum(demand_oc) < min_capacity:
            # not enough capacity even if removed all
            return False

        # calculate current cost
        old_cost_oc = [self.problem.cost(fi, c) for c in cust_f]
        # cost for new facility
        new_cost_oc = [self.problem.cost(old_fi, c) for c in cust_f]
        # order cost
        order_cost_oc = [(new_cost_oc[i] - old_cost_oc[i]) / test_customers[i].demand for i in
                         range(len(cust_f))]
        # order from low to high cost gain
        cust_order = np.argsort(order_cost_oc)

        # here try to get until min_capacity and < max_capacity
        capacity = 0
        in_change = []
        total_cost_new = new_cost_c
        total_cost_old = old_cost_c
        # TODO: can start again with next..
        for i in cust_order:
            if capacity + demand_oc[i] > max_capacity:
                # skip because does not fit
                continue
            if total_cost_new + new_cost_oc[i] > total_cost_old + old_cost_oc[i]:
                # skip because worse solution
                continue
            capacity += demand_oc[i]
            total_cost_new += new_cost_oc[i]
            total_cost_old += old_cost_oc[i]

            in_change.append(cust_f[i])
            if capacity >= min_capacity:
                break

        if capacity < min_capacity:
            # solution has not engouh capacity
            return False

        # found a better solution, doing switch
        for c in in_change:
            self.solution.set(old_fi, c, False)
        self.solution.set(fi, ci)

        return True

    def improved(self):
        if not self.solution.is_set():
            self.greedy()

        self.log("Starting improved")

        improved = True
        i = 0
        sol_cost = self.solution.current_cost()
        best_cost = sol_cost
        best_sol = copy.deepcopy(self.solution)
        best_sol_i = 0
        while improved and i <= 100:
            improved = False
            cost_pc = self.solution.cost_per_customer()

            # sort customers from high to low cost
            cust_order = np.argsort(cost_pc)[::-1]

            for c in cust_order:
                # get cheapest fac, switch with other customer of that fac and see if total cost is less
                customer = self.problem.customers[c]
                old_f = self.solution.get(c)
                old_cost = self.problem.cost(old_f, c)

                # get cost per facility
                cost_f = self.problem.cost_per_facility_for_customer(
                    c)  # [cost(c, f) for f in range(n_facilities)]
                # start looking from cheapest
                for f in np.argsort(cost_f):
                    if f == old_f:
                        # skip current
                        continue
                    if cost_f[f] > old_cost:
                        # only use lower cost, from now ony only more expensive
                        break

                    capacity_left = self.solution.capacity_free_after_customer(f, c)
                    if capacity_left >= 0:
                        self.solution.set(f, c)
                        break

                    # try swap
                    # find customers q that have facility f:
                    #   such that sum of their demands>= -capacity_left
                    #   AND sum of their cost befor + cost_f[old_f] <= sum of their cost after + cost_f[f]
                    # TODO HERE
                    # find customers that can be moved from new facility f
                    # to old_f with better cost
                    min_capacity = -capacity_left
                    max_capacity = customer.demand + self.solution.capacity_remaining(old_f)
                    if self.try_switch(f, old_f, min_capacity, max_capacity, c, old_cost,
                                       cost_f[f]):
                        improved = True
                        break

                    # # check if capacity enough
                    # left_capacity = facilities[f].capacity - n_used[f] - customer.demand
                    # if left_capacity < 0:
                    #     # TODO later: try to switch with other
                    #     continue
                    # # switch with cheaper one
                    # cost_new = cost_f[f]
                    # n_used[old_f] -= customer.demand
                    # n_used[f] += customer.demand
                    # solution[c] = f
                    # improved = True
                    # break
            i += 1
            new_sol_cost = self.solution.current_cost()
            if abs(new_sol_cost - sol_cost) < 1e-3:
                self.log("Stopping due to no improvement.")
                improved = False

            is_best = False
            if new_sol_cost < best_cost:
                best_sol = copy.deepcopy(self.solution)
                best_cost = new_sol_cost
                best_sol_i = i
                is_best = True
            else:
                self.solution = copy.deepcopy(best_sol)
            sol_cost = new_sol_cost

            self.log(f" {i}: {new_sol_cost} {'*' if is_best else ''}")

        self.solution = best_sol
        self.log(f"Finished improved | best solution ({best_cost}) found at it. {best_sol_i}.")

    def improved2(self):
        # get start solution
        if self.solution[0] == -1:
            self.greedy()

        self.log("Starting improved")

        # calc facility-customer cost
        # fc_cost = np.zeros((n_facilities, n_customers))
        # for i in range(n_facilities):
        #     for j in range(n_customers):
        #         fc_cost[i][j] = length(customers[j].location, facilities[i].location)
        # 
        # # keep track of how many left for 
        # n_used = [0]*n_facilities
        # for i in range(n_customers):
        #     n_used[solution[i]] += customers[i].demand

        # print('used:', n_used)

        # def cost(c, f):
        #     return fc_cost[f, c] + customers[c].demand * facilities[f].setup_cost_per_item

        # def cost_per_customer(solution):
        #     return [cost(c, solution[c]) for c in range(n_customers)]

        sol_cost = self.solution.current_cost()
        self.log(f"Initial cost: {sol_cost}")

        improved = True
        i = 0
        best_cost = sol_cost
        best_sol = copy.copy(solution)
        while improved and i <= 100:
            improved = False
            cost_pc = solution.cost_per_customer()
            # print('cost_per_cust:', cost_pc)
            # print('solution:', solution)

            # sort customers from high to low cost
            cust_order = np.argsort(cost_pc)[::-1]
            for c in cust_order:
                # get cheapest fac, switch with other customer of that fac and see if total cost is less
                customer = self.problem.customers[c]
                old_f = solution[c]
                old_cost = cost(c, old_f)
                # get cost per facility
                cost_f = [cost(c, f) for f in range(n_facilities)]
                # start looking from cheapest
                for f in np.argsort(cost_f):
                    # check if capacity enough
                    left_capacity = facilities[f].capacity - n_used[f] - customer.demand
                    if left_capacity < 0:
                        # TODO later: try to switch with other
                        continue
                    # switch with cheaper one
                    cost_new = cost_f[f]
                    n_used[old_f] -= customer.demand
                    n_used[f] += customer.demand
                    solution[c] = f
                    improved = True
                    break
            i += 1
            new_sol_cost, _, _ = calc_cost(customers, facilities, solution)
            if abs(new_sol_cost - sol_cost) < 1e-3:
                self.log("Stopping due to no improvement.")
                improved = False

            is_best = False
            if new_sol_cost < best_cost:
                best_sol = copy.copy(solution)
                best_cost = new_sol_cost
                is_best = True
            else:
                solution = copy.copy(best_sol)
            sol_cost = new_sol_cost

            self.log(f" {i}: {new_sol_cost} {'*' if is_best else ''}")

        self.log(f"Finished after {i} improvement cycles.")

        return solution

    def solve(self):
        self.greedy()
        self.improved()
        return self.solution.to_array()


def solve(facilities, solution):
    solution = FSolver(facilities, solution).solve()
    return solution
