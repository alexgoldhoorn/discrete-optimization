#!/usr/bin/python
# -*- coding: utf-8 -*-

from collections import namedtuple
import os
import hashlib
import json
import facsolver as fs
import model_solver as ms
from utils import length, total_cost
import matplotlib.pyplot as plt

Point = namedtuple("Point", ['x', 'y'])
Facility = namedtuple("Facility",
                      ['index', 'setup_cost', 'capacity', 'location', 'setup_cost_per_item'])
Customer = namedtuple("Customer", ['index', 'demand', 'location'])


def trivial(customers, facilities):
    # pack the facilities one by one until all the customers are served
    solution = [-1] * len(customers)
    capacity_remaining = [f.capacity for f in facilities]

    facility_index = 0
    for customer in customers:
        if capacity_remaining[facility_index] >= customer.demand:
            solution[customer.index] = facility_index
            capacity_remaining[facility_index] -= customer.demand
        else:
            facility_index += 1
            assert capacity_remaining[facility_index] >= customer.demand
            solution[customer.index] = facility_index
            capacity_remaining[facility_index] -= customer.demand

    return solution


def create_problem_file(customers, facilities):
    problem_file = 'output.dat'

    n_customers = len(customers)
    n_facilities = len(facilities)
    print(f"Writing problem file {problem_file}...")
    with open(problem_file, 'w') as f:
        def writeline(s):
            f.write(s + os.linesep)

        writeline(f"param m := {n_customers};")
        writeline(f"param n := {n_facilities};")
        writeline("param c :=")
        for i in range(n_facilities):
            writeline(f"  {i} {facilities[i].setup_cost}")
        writeline("  ;")
        writeline("param p :=")
        for i in range(n_facilities):
            writeline(f"  {i} {facilities[i].capacity}")
        writeline("  ;")
        writeline("param d :=")
        for i in range(n_customers):
            writeline(f"  {i} {customers[i].demand}")
        writeline("  ;")
        writeline("param t :=")
        for i in range(n_facilities):
            for j in range(n_customers):
                writeline(f"  {i} {j} {length(customers[j].location, facilities[i].location)}")
        writeline("  ;")
    print("File written.")


# TODO:https://ampl.com/resources/the-ampl-book/example-files/ 
def create_problem_file_appl(customers, facilities, problem_file):
    n_customers = len(customers)
    n_facilities = len(facilities)
    print(f"Writing problem file {problem_file}...")
    with open(problem_file, 'w') as f:
        def writeline(s):
            f.write(s + os.linesep)

        writeline("data;")
        customers_s = ' '.join(map(str, range(n_customers)))
        facilities_s = ' '.join(map(str, range(n_facilities)))
        # writeline(f"set FACILITY := {facilities_s};")
        # writeline(f"set CUSTOMER := {customers_s};")
        writeline("param: FACILITY: cost capacity :=")
        for i in range(n_facilities):
            writeline(f"  {i} {facilities[i].setup_cost} {facilities[i].capacity}")
        writeline("  ;")
        writeline("param: CUSTOMER: demand :=")
        for i in range(n_customers):
            writeline(f"  {i} {customers[i].demand}" + (' ;' if i == n_customers - 1 else ''))
        # writeline("  ;")
        writeline(f"param distance (tr): {facilities_s} := ")
        for j in range(n_customers):
            line = f" {j} "
            for i in range(n_facilities):
                line += f"{length(customers[j].location, facilities[i].location)} "
            if j == n_customers - 1:
                line += ' ;'
            writeline(line)
        # writeline("  ;")
    print("File written.")


def read_solution(name, n_customers):
    print('Reading file', name)
    with open(name, 'r') as f:
        resjson = json.load(f)

    sol_block = resjson['Solution']
    num_sols = sol_block[0]['number of solutions']
    if num_sols == 0:
        print("No solution!")
        return []
    if num_sols > 1:
        print(f"More than 1 solution ({num_sols}) - using first.")

    sol = sol_block[1]['Variable']

    solution = [-1] * n_customers

    neg_values = 0
    total_count = 0
    zero_to_half_values = 0
    higher_than_1_values = 0
    for n, v in sol.items():
        if n[0] != 'y':
            continue
        if v['Value'] < 0:
            neg_values += 1
            continue
        if 0 <= v['Value'] < 0.5:
            zero_to_half_values += 1
            continue
        if v['Value'] > 1:
            higher_than_1_values += 1
        fac, cust = map(int, n[2:-1].split(','))
        solution[cust] = fac
        assert cust < n_customers
    if neg_values > 0:
        print(f'Warning: {neg_values} negative values found')
    if zero_to_half_values > 0:
        print(f'Warning: {zero_to_half_values} between 0 and 0.5')
    if higher_than_1_values > 0:
        print(f'Warning: {higher_than_1_values} higher than 1')

    return solution


def show_plot(customers, facilities):
    cust_x = [c.location.x for c in customers]
    cust_y = [c.location.y for c in customers]
    fac_x = [f.location.x for f in facilities]
    fac_y = [f.location.y for f in facilities]
    plt.scatter(cust_x, cust_y, c='r')
    plt.scatter(fac_x, fac_y, c='b')
    plt.show()


def solve_it(input_data):
    # Modify this code to run your optimization algorithm

    # parse the input
    lines = input_data.split('\n')

    parts = lines[0].split()
    facility_count = int(parts[0])
    customer_count = int(parts[1])
    print("# facilities:", facility_count)
    print("# customers:", customer_count)

    facilities = []
    for i in range(1, facility_count + 1):
        parts = lines[i].split()
        facilities.append(
            Facility(i - 1, float(parts[0]), int(parts[1]), Point(float(parts[2]), float(parts[3])),
                     float(parts[0]) / int(parts[1])))

    customers = []
    for i in range(facility_count + 1, facility_count + 1 + customer_count):
        parts = lines[i].split()
        customers.append(Customer(i - 1 - facility_count, int(parts[0]),
                                  Point(float(parts[1]), float(parts[2]))))

    # show_plot(customers, facilities)
    name = hashlib.sha256(str.encode(input_data)).hexdigest()

    problem_file = name + '.dat'
    res_file_name = problem_file + '_results.json'
    if os.path.exists(res_file_name):
        solution = read_solution(res_file_name, len(customers))
    else:
        # build a trivial solution
        # create_problem_file(customers, facilities)
        # solution = trivial(customers, facilities)
        # solution = fs.solve(customers, facilities)
        solution = ms.solve(customers, facilities)

    obj = total_cost(customers, facilities, solution)
    # prepare the solution in the specified output format
    output_data = '%.2f' % obj + ' ' + str(0) + '\n'
    output_data += ' '.join(map(str, solution))

    return output_data


import sys

if __name__ == '__main__':
    import sys

    if len(sys.argv) > 1:
        file_location = sys.argv[1].strip()
        with open(file_location, 'r') as input_data_file:
            input_data = input_data_file.read()
        print(solve_it(input_data))
    else:
        print(
            'This test requires an input file.  Please select one from the data directory. (i.e. python solver.py ./data/fl_16_2)')
