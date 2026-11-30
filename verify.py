"""Correctness checks for the benchmark.

1. Branch and Bound gives the same length as Brute Force on the first 10
   cities of every instance (small enough for brute force).
2. Branch and Bound finds the known optimum of att48 with Euclidean
   distances (33523.71).
3. If results/results.json exists: every saved tour visits each city once,
   its length matches the saved value, and no tour is shorter than the proven
   Branch and Bound lower bound.

Group: Asylbek Zhunusov, Aidar Nasirov, Emir Sakiev
"""
import json
import os

from branch_and_bound import branch_and_bound
from brute_force import brute_force
from tsp_common import check_tour, instance_name, load_instance, tour_length

failures = 0


def check(ok, message):
    global failures
    failures += not ok
    print(("PASS  " if ok else "FAIL  ") + message, flush=True)


print("1) Branch and Bound vs Brute Force on 10-city sub-problems")
for f in sorted(os.listdir("instances")):
    D = load_instance(os.path.join("instances", f))[:10, :10]
    bf = tour_length(D, brute_force(D))
    bb = tour_length(D, branch_and_bound(D)["tour"])
    check(abs(bf - bb) < 1e-6, f"{instance_name(f):9s} brute force {bf:12.2f}   branch and bound {bb:12.2f}")

print("2) Known optimum of att48 (Euclidean distances)")
D = load_instance("instances/att48.tsp.txt")
r = branch_and_bound(D)
length = tour_length(D, r["tour"])
check(r["proven"] and abs(length - 33523.71) < 0.5, f"att48 branch and bound {length:.2f}  (known 33523.71)")

if os.path.exists("results/results.json"):
    print("3) Saved results")
    for r in json.load(open("results/results.json")):
        D = load_instance(next(os.path.join("instances", f) for f in os.listdir("instances")
                               if instance_name(f) == r["name"]))
        ok = True
        for algo in ("nn", "ga", "bb"):
            check_tour(r[f"{algo}_tour"], len(D))
            ok &= abs(tour_length(D, r[f"{algo}_tour"]) - r[f"{algo}_length"]) < 1e-6
            ok &= r[f"{algo}_length"] >= r["bb_lower_bound"] - 1e-6
        check(ok, f"{r['name']:9s} tours valid, lengths match, none below lower bound {r['bb_lower_bound']:.2f}")

print(f"\n{'ALL CHECKS PASSED' if failures == 0 else f'{failures} CHECK(S) FAILED'}")
