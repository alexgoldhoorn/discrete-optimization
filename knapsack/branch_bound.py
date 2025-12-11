import psutil
import os
import pickle


def mem_ok():
    mu = psutil.virtual_memory()
    MIN_MEM = 2*(1024**3)
    return mu.available > MIN_MEM


class Node:
    def __init__(self, item, taken, parent, left_items, capacity):
        self.item = item
        self.taken = taken
        self.parent = parent
        self.capacity = capacity
        self.value = (parent.value if parent else 0) + \
                     (item.value if taken and item else 0)
        self.weight = (parent.weight if parent else 0) + \
                      (item.weight if taken and item else 0)
        self.left_items = left_items
        self._expected = None
        self.next = {}

    @property
    def expected(self):
        if self._expected is None:
            v = self.value
            w = self.weight
            for item in self.left_items:
                # note: assume left_items is still sorted
                if w + item.weight <= self.capacity:
                    v += item.value
                    w += item.weight
                else:
                    fac = 1.0 * (self.capacity - w) / item.weight
                    v += fac * item.value
                    break
            self._expected = v

        return self._expected

    @property
    def is_leaf(self):
        return len(self.left_items) == 0

    def exceeds(self):
        """ Check if current node exceeds capacity """
        return self.weight > self.capacity

    def better_than(self, node):
        """ is this node better than passed node """
        if node is None:
            return True
        return self.value > node.value

    def better_expected_than(self, node):
        """ has this node a better expected value than passed node """
        if node is None:
            return True
        return self.expected > node.value

    def try_next(self, taken):
        """ generate the next child node with taken value (True/False) """
        if taken not in self.next:
            if len(self.left_items) == 0:
                nextn = None
            else:
                nextn = Node(self.left_items[0], taken, self,
                             self.left_items[1:], self.capacity)
            self.next[taken] = nextn

        return self.next[taken]

    @property
    def taken_list(self):
        taken_list = []
        node = self
        while node is not None:
            if node.item:
                taken_list.append((node.item.index, node.taken))
            node = node.parent

        taken_list = sorted(taken_list, key=lambda x: x[0])
        taken_list = [x[1] for x in taken_list]
        return taken_list


# we need
# - value
# - taken values
# - max bound
def sort_value_per_weight(items):
    return sorted(items, key=lambda x: 1.0 * x.value / x.weight, reverse=True)


class BB:
    def __init__(self, items, capacity):
        self.items_orig = items
        self.items = sort_value_per_weight(items)
        self.capacity = capacity

    def solve(self):
        return self.depth_first()

    def depth_first(self):
        root = Node(None, False, None, self.items, self.capacity)
        best_node = None

        next_nodes = [root]

        while len(next_nodes) > 0:
            nextn = next_nodes.pop()

            if not mem_ok():
                print("CANCELLED because of memory usage!")
                if not best_node:
                    print("ERROR: no best found")
                break

            while not nextn.is_leaf:
                next_taken = nextn.try_next(True)
                next_not_taken = nextn.try_next(False)
                if next_taken and not next_taken.exceeds() \
                   and next_taken.better_expected_than(best_node):
                    nextn = next_taken
                    if next_not_taken:
                        next_nodes.append(next_not_taken)
                else:
                    nextn = next_not_taken

            # leaf
            if nextn and nextn.is_leaf:
                if nextn.better_than(best_node):
                    best_node = nextn
                    continue

        return best_node.value, best_node.taken_list


def branch_bound(items, capacity):
    # OR: call new python process
    name = f"{len(items)}_{capacity}.pickle"
    if os.path.isfile(name):
        with open(name, 'rb') as f:
            value, int_taken_list = pickle.load(f)
    else:
        bb = BB(items, capacity)
        value, taken_list = bb.solve()
        del bb
        int_taken_list = list(map(int, taken_list))

        with open(name, 'wb') as f:
            pickle.dump((value, int_taken_list), f)

    return value, int_taken_list


def greedy2(items, capacity):
    # a trivial algorithm for filling the knapsack
    # it takes items in-order until the knapsack is full
    value = 0
    weight = 0
    taken = [0]*len(items)

    for item in items:
        if weight + item.weight <= capacity:
            taken[item.index] = 1
            value += item.value
            weight += item.weight

    return value, taken
