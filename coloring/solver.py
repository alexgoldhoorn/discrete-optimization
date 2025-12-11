#!/usr/bin/python
# -*- coding: utf-8 -*-

class Node:
    def __init__(self, id):
        self.id = id
        self.neig = {}
        self._color = -1
        self.colors = {}

    def addn(self, node):
        if node.id not in self.neig:
            self.neig[node.id] = node

    def to_str(self):
        return f"{self.id}: c{self.color} N[{','.join([str(x) for x in self.neig.keys()])}]"

    def set_colors(self, nc):
        self.colors = set(range(nc))

    def remove_color(self, c):
        self.colors -= {c}

    def set_try_color(self):
        if self._color != -1:
            return
        self._color = self.colors.pop()
        for n in self.neig.values():
            n.remove_color(self._color)

    def set_try_color_lower(self):
        this_color = self.color
        assert this_color >= 0
        if this_color == 0:
            return False

        neig_colors = set([n.color for n in self.neig.values()])
        assert min(neig_colors) >= 0
        if this_color < min(neig_colors):
            return False

        poss_colors = set(range( min([this_color, max(neig_colors)]) ) ) - neig_colors
        sorted_poss_colors = sorted(poss_colors)
        if len(sorted_poss_colors) > 0:
            self._color = sorted_poss_colors[0]
            return True
        return False

    @property
    def color(self):
        if self._color >= 0:
            return self._color
        elif len(self.colors) > 0:
            self._color = self.colors.pop()
            return self._color
        else:
            return -1

    @property
    def num_neig(self):
        return len(self.neig)


class Nodes:
    def __init__(self):
        self.nodes = {}

    def get_or_create_node(self, id):
        if id not in self.nodes:
            self.nodes[id] = Node(id)
        return self.nodes[id]

    def create_nodes(self, edges):
        for a, b in edges:
            nodea = self.get_or_create_node(a)
            nodeb = self.get_or_create_node(b)
            nodea.addn(nodeb)
            nodeb.addn(nodea)

    def to_str(self):
        s = ''
        for n in self.nodes.values():
            s += n.to_str() + '\n'
        return s

    def max_neig(self):
        return max([len(n.neig) for n in self.nodes.values()])

    #def max_neig_node(self):
    #    mx = self.max_neig()
    #    return [n for n in self.nodes.values() if len(n.neig) == mx]

    def nodes_per_num_neig(self):
        return sorted(self.nodes.values(), key=lambda n: -n.num_neig)

    def nodes_per_color(self):
        return sorted(self.nodes.values(), key=lambda n: -n.color)
       
    def init_colors(self, nc):
        for n in self.nodes.values():
            n.set_colors(nc)
            n._color = -1

    @property 
    def num_nodes(self):
        return len(self.nodes)

    def get_colors(self):
        return [self.nodes[i].color for i in range(self.num_nodes)]


def test(edges, debug=False):
    nodes = Nodes()
    nodes.create_nodes(edges)

    if debug:
        print(nodes.to_str())

    mx = nodes.max_neig()

    if debug:
        print(f"max neig: {mx}")
        
    max_nn = nodes.nodes_per_num_neig() #max_neig_node()

    if debug:
        for n in max_nn:
            print(n.to_str())

    nodes.init_colors(mx)
    if debug:
        print("Iterations:")

    for n in max_nn:
        n.set_try_color()

    if debug:
        print(nodes.to_str())

    changed = False
    #for n in nodes.nodes.values():
    #for n in max_nn:
    nodes_per_color = nodes.nodes_per_color()
    for n in nodes_per_color:
        changed |= n.set_try_color_lower()
    if debug:
        print(f"Changed: {changed}")

    nodes.init_colors(mx)
    for n in nodes_per_color:
        n.set_try_color()

    colors = nodes.get_colors()
    assert min(colors) == 0
    return colors


def solve_it(input_data):
    # Modify this code to run your optimization algorithm

    # parse the input
    lines = input_data.split('\n')

    first_line = lines[0].split()
    node_count = int(first_line[0])
    edge_count = int(first_line[1])

    edges = []
    for i in range(1, edge_count + 1):
        line = lines[i]
        parts = line.split()
        edges.append((int(parts[0]), int(parts[1])))

    solution = test(edges, False)
    color_count = max(solution) + 1
    optimum = 0

    # build a trivial solution
    # every node has its own color
    #solution = range(0, node_count)

    # prepare the solution in the specified output format
    output_data = str(color_count) + ' ' + str(optimum) + '\n'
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
        print('This test requires an input file.  Please select one from the data directory. (i.e. python solver.py ./data/gc_4_1)')

