#!/usr/bin/python
# -*- coding: utf-8 -*-

import math
from collections import namedtuple
from matplotlib import pyplot as plt
import numpy as np
from multiprocessing import Pool 

import time
import pickle
import os


Point = namedtuple("Point", ['x', 'y', 'i'])


def length(point1, point2):
    return math.sqrt((point1.x - point2.x)**2 + (point1.y - point2.y)**2)


def tour_length(points, solution):
    nodeCount = len(points)
    obj = length(points[solution[-1]], points[solution[0]])
    for index in range(0, nodeCount-1):
        obj += length(points[solution[index]], points[solution[index+1]])
    return obj


def dist_to(X, y):
    """ Eucledian distance between all rows of X to y. """
    return np.sqrt( (X[:,0] - y[0])**2 + (X[:,1] - y[1])**2 )


def find_closest_point_index(points, i):
    min_d = None
    min_i = None
    for j in range(len(points)):
        if i==j:
            continue
        d = length(points[i], points[j])
        if min_d is None or d < min_d:
            min_d = d
            min_i = j
    return min_i, min_d


def to_np_matrix(points):
    return np.array([[p.x, p.y] for p in points])


def min_index(dist_vec, i_list):
    return np.array(i_list)[dist_vec==min(dist_vec)][0]


def calc_edge_distance(points, solution, i1, i2):
    p1 = points[solution[i1]]
    p2 = points[solution[i2]]
    d = length(p1, p2)
    print(f" {i1}: [{solution[i1]}] {p1} - [{solution[i2]}] {p2}: {d}") 
    return d


def calc_edge_distances(points, solution):
    dist = []
    print("Edges:")
    for i in range(1, len(solution)):
        dist.append(calc_edge_distance(points, solution, i-1, i))

    dist.append(calc_edge_distance(points, solution, i, 0))
    return dist


def greedy(points, start_i=0):
    P = to_np_matrix(points)
    fil = list(range(len(points)))
    i = start_i
    solution = [i]
    while len(fil) > 1:
        # remove since used
        fil.remove(i)
        # calculate distance from i to all others
        dist = dist_to(P[fil,:], P[i, :])
        # get new min_index
        i = min_index(dist, fil)
        solution.append(i)

    return solution


def greedy_diff_starts(points):
    best_i = None
    best_l = None
    best_tour = None
    for i in range(len(points)):
        solution = greedy(points, i)
        l = tour_length(points, solution)
        if best_l is None or l < best_l:
            best_l = l
            best_i = i
            best_tour = solution
        print(f" {i}: {l}")
    print(f'best_tour: index {best_i} - distance {best_l}')
    return best_tour


def greedy_p(args):
    return greedy(*args)


def tour_length_p(args):
    return tour_length(*args)


def greedy_diff_starts_parallel(points):
    best_i = None
    best_l = None
    best_tour = None

    params = [[points, i] for i in range(len(points))]
    p = Pool(10, maxtasksperchild=1)
    solutions_res = p.map(greedy_p, params)
    p.close()
    
    p = Pool(10, maxtasksperchild=1)
    params = [[points, s] for s in solutions_res]
    len_res = p.map(tour_length_p, params)
    p.close()
    
    best_l = min(len_res)
    best_i = len_res.index(best_l)
    best_tour = solutions_res[best_i]

    print(f'best_tour: index {best_i} - distance {best_l}')
    return best_tour


def tsp1(points):
    #solution = greedy(points)
    #solution2 = improve(points, solution)
    start_t = time.perf_counter()
    solution = greedy_diff_starts_parallel(points)
    #solution = greedy_diff_starts(points)
    dur_t = time.perf_counter() - start_t
    print(f'Duration: {dur_t} s')

    return solution


def opt_improve(points, solution, i1, i2):
    p1 = points[solution[i1]]
    p2 = points[solution[i2]]
    d1 = length(p1, p2)
    # find p3 such that |p2-p3| < |p2-p1|
    i3, d3 = find_closest_point_index(points, i2)
    i4 = i3-1 if i3>=0 else len(solution)-1
    p4 = points[solution[i4]]
    print(f"opt improve: for {i1} and {i2} with distance {d1} chosen {i3} with distance {d3} and {i4}")
    
    # Now en theory:
    # - remove p1-p2
    # - remove p4-p3
    # - connect p2-p3
    # - connect p4-p1
    #if d3 > d1:
    #    return None

    # now i4 is one before i3
    #remove i3-i4
    # create i2
    return solution




def improve(points, solution):
    sol_d = calc_edge_distances(points, solution)
    max_len = max(sol_d)
    i = sol_d.index(max_len)
    i2 = i+1 if i < len(solution)-1 else 0
    print(f"Longest edge: {max_len} - index {i} - points {solution[i]} - {solution[i2]}.")

    solution2 = opt_improve(points, solution, i, i2)
    return solution2


def tsp2(points):
    start_t = time.perf_counter()
    solution = greedy(points)
    solution2 = improve(points, solution)
    dur_t = time.perf_counter() - start_t
    print(f'Duration: {dur_t} s')
    return solution2


#old:
# [0..i-1] + [i..k] + [k+1 ...]
# o_d =  io_d=i-1 to i   +  ko_d=k to k+1
#  
#
#new:
# [0..i-1] + [k..i] + [k+1 ...]
# n_d =  in_d=i-1 to k   +  kn_d=i to k+1
#
# if k+1==n:
#    old=[0..i-1] + [i..k]; o_d=io_d + k to 0
#    new=[0..i-1] + [k..i]; n_d=in_d + i to 0
# if k==n:
#    old=[0..i-1] + [i..k-1]; o_d=io_d + k-1 to 0
#    new=[0..i-1] + [k-1..i]; n_d=i-1 to k-1 + i to 0
#

def two_opt_swap(solution, i, k):
    new_solution = solution[:i] + solution[k:i-1:-1] + solution[k+1:]
    return new_solution


def two_opt_swap_cost_reduction(points, solution, i, k):
    #assert len(points)==len(solution)
    n = len(points)

    cost_b = length(points[solution[i-1]], points[solution[i]])
    if k+1 == n:
        cost_b += length(points[solution[k]], points[solution[0]])
        cost_n = length(points[solution[i-1]], points[solution[k]]) + \
                    length(points[solution[i]], points[solution[0]])
    elif k == n:
        cost_b += length(points[solution[k-1]], points[solution[0]])
        cost_n = length(points[solution[i-1]], points[solution[k-1]]) + \
                    length(points[solution[i]], points[solution[0]])
    else:
        cost_b += length(points[solution[k]], points[solution[k+1]])
        cost_n = length(points[solution[i-1]], points[solution[k]]) + \
                    length(points[solution[i]], points[solution[k+1]])

    return cost_b - cost_n


def two_opt_swap_cost_reduction_old(points, solution, i, k):
    #assert len(points)==len(solution)
    n = len(points)
    cost_b = length(points[solution[i-1]], points[solution[i]])
    if k == n:
        cost_n = length(points[solution[i-1]], points[solution[k-1]])
    else:
        cost_n = length(points[solution[i-1]], points[solution[k]])
    if k+1 < n:
        cost_b += length(points[solution[k]], points[solution[k+1]])
        cost_n += length(points[solution[i]], points[solution[k+1]])

    return cost_b - cost_n


def two_opt(points, solution, max_it=1000):
    best_solution = solution
    best_dist = tour_length(points, solution)
    n = len(points)
    improved = True
    it = 0
    file_name = f"two_opt_{n}"
    print(f"Start distance: {best_dist}")
    print(f"{n} nodes, {max_it} maximum iterations")
    print(f"Solutions will be saved to: {file_name}")
    avg_dur_t = 0

    while improved and it < max_it:
        improved = False

        start_t = time.perf_counter()

        for i in range(1, n):
            for j in range(i+1, n+1):
                red = two_opt_swap_cost_reduction(points, solution, i, j)
                if red <= 0:
                    continue

                new_solution = two_opt_swap(solution, i, j)
                new_dist = best_dist - red 

                best_dist = new_dist
                best_solution = new_solution 
                solution = best_solution
                improved = True

        dur_t = time.perf_counter() - start_t

        it += 1
        avg_dur_t = avg_dur_t * (it-1)/it + dur_t/it
        left_t = avg_dur_t * (max_it-it)
        max_left = f"{round(left_t,1)} s" if left_t < 600 else f"{round(left_t/3600,2)} h" 
        print(f" - {it} - distance: {best_dist} - duration: {round(dur_t,1)} s - max left: {max_left}")
        save_solution(file_name, best_solution)

    converged = not improved #it<max_it
    print(f"Best distance after {it} iterations: {best_dist} - {'' if converged else 'NOT '}converged")
    return best_solution


def two_opt_old(points, solution, max_it=1000):
    best_solution = solution
    best_dist = tour_length(points, solution)
    n = len(points)
    improved = True
    it = 0
    file_name = f"two_opt_{n}"
    print(f"Start distance: {best_dist}")
    print(f"{n} nodes, {max_it} maximum iterations")
    print(f"Solutions will be saved to: {file_name}")
    avg_dur_t = 0

    while improved and it < max_it:
        improved = False

        start_t = time.perf_counter()

        for i in range(1, n):
            for j in range(i+1, n+1):
                #red = two_opt_swap_cost_reduction(points, solution, i, j)
                #if red <= 0:
                #    continue

                new_solution = two_opt_swap(solution, i, j)
                #new_dist = best_dist - red #  tour_length(points, new_solution)
                new_dist = tour_length(points, new_solution)
                if new_dist < best_dist:
                    best_dist = new_dist
                    best_solution = new_solution 
                    solution = best_solution
                    improved = True

        dur_t = time.perf_counter() - start_t

        it += 1
        avg_dur_t = avg_dur_t * (it-1)/it + dur_t/it
        left_t = avg_dur_t * (max_it-it)
        max_left = f"{round(left_t,1)} s" if left_t < 600 else f"{round(left_t/3600,2)} h" 
        print(f" - {it} - distance: {best_dist} - duration: {round(dur_t,1)} s - max left: {max_left}")
        save_solution(file_name, best_solution)

    converged = not improved #it<max_it
    print(f"Best distance after {it} iterations: {best_dist} - {'' if converged else 'NOT '}converged")
    return best_solution


def check_saved_solution(name):
    fname = f"{name}_solution.txt"
    if os.path.isfile(fname):
        with open(fname, 'r') as f:
            res = f.read()
        res_list = [int(x) for x in res.split(',')]
        return res_list
    return None


def save_solution(name, solution):
    fname = f"{name}_solution.txt"
    with open(fname, 'w') as f:
        f.write(','.join([str(x) for x in solution]))


def tsp3(points):
    print(f"Starting tsp search for {len(points)} nodes...")
    name = f"tsp3_{len(points)}"
    solution = check_saved_solution(name)

    if solution is None:
        start_t = time.perf_counter()
        solution = greedy(points)
        solution = two_opt(points, solution)
        dur_t = time.perf_counter() - start_t
        print(f"Duration: {round(dur_t,1)} s ({round(dur_t/3600,2)} h)")

        save_solution(name, solution)
        print(f"Saving to {name}.")
    else:
        print(f"Returned saved solution: {name}.")

    return solution


def show_plot(points, solution):
    x = [points[i].x for i in solution]
    y = [points[i].y for i in solution]
    ind = [points[i].i for i in solution]
    xl = x + [x[0]]
    yl = y + [y[0]]
    plt.plot(xl,yl)
    plt.scatter(x,y)
    plt.scatter(x[0],y[0], color='g')
    plt.scatter(x[-1],y[-1], color='r')
    for i in range(len(solution)):
        plt.text(x[i], y[i], ind[i], color='gray')
    plt.show()


def solve_it(input_data, do_show_plot=False):
    # Modify this code to run your optimization algorithm

    # parse the input
    lines = input_data.split('\n')

    nodeCount = int(lines[0])

    points = []
    for i in range(1, nodeCount+1):
        line = lines[i]
        parts = line.split()
        points.append(Point(float(parts[0]), float(parts[1]), i))

    solution = tsp3(points)
    if do_show_plot:
        show_plot(points, solution)

    # calculate the length of the tour
    obj = tour_length(points, solution)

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
        print(solve_it(input_data, True))
    else:
        print('This test requires an input file.  Please select one from the data directory. (i.e. python solver.py ./data/tsp_51_1)')

