
set FACILITY;
set CUSTOMER;

# TODO: > 0 ??
param cost {FACILITY} >= 0;
param capacity {FACILITY} >= 0;
param demand {CUSTOMER} >= 0;
param distance {FACILITY, CUSTOMER} >= 0;

var x {FACILITY} binary;
var y {FACILITY, CUSTOMER} binary;

minimize Total_Cost:
	sum {f in FACILITY} cost[f] * x[f]
  + sum {f in FACILITY, c in CUSTOMER} y[f,c] * distance[f, c];

subject to MaxCapacity {f in FACILITY}:
	sum {c in CUSTOMER} y[f,c] * demand[c] <= x[f] * capacity[f];

subject to OneFacPerCustomer {c in CUSTOMER}:
	sum {f in FACILITY} y[f,c] = 1;

subject to OpenIsMaxY {f in FACILITY}:
	sum {c in CUSTOMER} y[f,c] <= x[f]

