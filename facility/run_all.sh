#!/bin/sh

for f in *.dat; do
	echo "Running $f"
	ls -lh $f
	if [ -f "${f}_results.json" ]; then
		echo "Already calculated, skipping."
		continue
	fi
	#pyomo solve facility_pyomo.py $f --solver=glpk --solver-options="mipgap=0.1 tmlim=3600 memlim=4000" --save-results "${f}_results.json"

	# params: https://docs.mosek.com/9.2/pythonapi/parameters.html#mosek.iparam.num_threads
	# https://docs.mosek.com/9.2/faq/faq.html
	pyomo solve facility_pyomo.py $f --solver=mosek --solver-options="" --save-results "${f}_results.json"
	#mv results.json "${f}_results.json"
	echo "Done $f"
done
