# https://pyomo.readthedocs.io/en/stable/pyomo_overview/simple_examples.html

# note 1. that param has names (index) before value
#      2. we should create t: distance between facilty and customer

# TODO: run solver
# pyomo solve facility_pyomo.py output.dat --solver=glpk
# then get output.json
# return to output formta
# see _coursera for which excercises to solver

from __future__ import division
from pyomo.environ import *

model = AbstractModel()

model.m = Param(within=NonNegativeIntegers)  # num of customers
model.n = Param(within=NonNegativeIntegers)  # num of facilities

model.F = RangeSet(0, model.n - 1)  # Set() # facility
model.C = RangeSet(0, model.m - 1)  # Set() # customer

model.c = Param(model.F)  # cost per facility
model.p = Param(model.F)  # capacity per facility
model.d = Param(model.C)  # demand per customer
model.t = Param(model.F, model.C)  # cost between customer, facility
# model.b = Param(model.I)

# the next line declares a variable indexed by the set J
model.x = Var(model.F, domain=Binary)  # facility can be open or not
model.y = Var(model.F, model.C, domain=Binary)  # customer can be supplied by customer or not


# model.x = Var(model.J, domain=NonNegativeReals)


def obj_expression(model):
    #return sum([model.c[f] * max([model.y[f, c] for c in model.C]) for f in model.F]) + summation(model.t, model.y)
    return summation(model.c, model.x) + summation(model.t, model.y)


model.OBJ = Objective(rule=obj_expression)


#def ax_constraint_use_open_facility(model, f, c):
#    return model.y[f, c] <= model.x[f]


def ax_constraint_max_capacity_facility(model, f):
    return sum(model.y[f, c]*model.d[c] for c in model.C) <= model.p[f]


def ax_constraint_one_fac_per_customer(model, c):
    return sum(model.y[f, c] for f in model.F) == 1

def ax_constraint_open_is_max_y(model, f):
    return sum(model.y[f, c] for c in model.C) >= model.x[f]

# def ax_constraint_rule(model, i):
#     # return the expression for the constraint for i
#     return sum(model.a[i, j] * model.x[j] for j in model.J) >= model.b[i]


# the next line creates one constraint for each member of the set model.I
# model.AxbConstraint = Constraint(model.I, rule=ax_constraint_rule)
#model.constraint_use_open_facility = Constraint(model.F, model.C, rule=ax_constraint_use_open_facility)
model.constraint_max_capacity_facility = Constraint(model.F, rule=ax_constraint_max_capacity_facility)
model.constraint_one_fac_per_customer = Constraint(model.C, rule=ax_constraint_one_fac_per_customer)
model.constraint_open_is_max_y = Constraint(model.F, rule=ax_constraint_open_is_max_y)
