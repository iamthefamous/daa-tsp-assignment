"""Run the four TSP algorithms on every instance and save the results.

    python3 benchmark.py               # all instances -> results/ (json, csv, xlsx)
    python3 benchmark.py att48 d198    # only these instances, printed, not saved

Group: Asylbek Zhunusov, Aidar Nasirov, Emir Sakiev
"""
import csv
import json
import os
import re
import shutil
import sys
import time

from branch_and_bound import branch_and_bound
from brute_force import brute_force, estimate_seconds
from genetic_algorithm import genetic_algorithm
from nearest_neighbor import nearest_neighbor
from tsp_common import check_tour, instance_name, load_instance, tour_length

INSTANCE_DIR = "instances"
RESULT_DIR = "results"
TEMPLATE = "Algorithms(Optimility and TIme Complexity).xlsx"
BB_TIME_LIMIT = 300        # seconds per instance
BRUTE_FORCE_MAX_N = 11     # larger instances are only estimated (10! tours ~ 5 s)
SECONDS_PER_YEAR = 365.25 * 24 * 3600


def timed(fn, *args):
    start = time.perf_counter()
    result = fn(*args)
    return result, time.perf_counter() - start


def run_instance(path):
    D = load_instance(path)
    n = len(D)
    r = {"name": instance_name(path), "n": n}

    tour, r["nn_time"] = timed(nearest_neighbor, D)
    r["nn_length"], r["nn_tour"] = tour_length(D, tour), tour

    tour, r["ga_time"] = timed(genetic_algorithm, D)
    r["ga_length"], r["ga_tour"] = tour_length(D, tour), tour

    if n <= BRUTE_FORCE_MAX_N:
        tour, r["bf_time"] = timed(brute_force, D)
        r["bf_length"], r["bf_tour"] = tour_length(D, tour), tour
    else:
        r["bf_estimated_time"] = estimate_seconds(n, D)

    bb, r["bb_time"] = timed(branch_and_bound, D, BB_TIME_LIMIT)
    r["bb_length"], r["bb_tour"] = tour_length(D, bb["tour"]), bb["tour"]
    r["bb_proven"], r["bb_lower_bound"], r["bb_nodes"] = bb["proven"], bb["lower_bound"], bb["nodes"]

    for key in ("nn_tour", "ga_tour", "bf_tour", "bb_tour"):
        if key in r:
            check_tour(r[key], n)
    return r


def brute_force_text(r):
    if "bf_length" in r:
        return f"{r['bf_length']:.2f}", f"{r['bf_time']:.3f}"
    return "not run", f"~{r['bf_estimated_time'] / SECONDS_PER_YEAR:.1e} years (estimate)"


def bb_status(r):
    if r["bb_proven"]:
        return "optimal (proven)"
    gap = (r["bb_length"] - r["bb_lower_bound"]) / r["bb_length"] * 100
    return f"time limit, lower bound {r['bb_lower_bound']:.2f} (gap {gap:.2f}%)"


def print_row(r):
    bf_len, bf_time = brute_force_text(r)
    print(f"{r['name']:9s} {r['n']:4d} | NN {r['nn_length']:12.2f} {r['nn_time']:8.4f}s"
          f" | GA {r['ga_length']:12.2f} {r['ga_time']:6.1f}s"
          f" | BF {bf_len:>8s} {bf_time:>28s}"
          f" | B&B {r['bb_length']:12.2f} {r['bb_time']:6.1f}s  {bb_status(r)}", flush=True)


def write_excel(results, path):
    import openpyxl                     # only needed for this step
    from copy import copy

    shutil.copy(TEMPLATE, path)
    wb = openpyxl.load_workbook(path)
    ws = wb.active
    by_name = {r["name"]: r for r in results}
    ws["K1"] = "Branch and Bound status"
    ws["K1"]._style = copy(ws["J1"]._style)
    ws.column_dimensions["K"].width = 45
    for row in range(2, ws.max_row + 1):
        label = str(ws.cell(row, 1).value or "").strip()
        r = by_name.get({"fn14461": "fnl4461"}.get(label, label))   # template typo
        if r is None:
            continue
        bf_len, bf_time = brute_force_text(r)
        values = [r["nn_length"], r["nn_time"], r["ga_length"], r["ga_time"],
                  bf_len, bf_time, r["bb_length"], r["bb_time"], bb_status(r)]
        for col, value in enumerate(values, start=3):
            cell = ws.cell(row, col, round(value, 6) if isinstance(value, float) else value)
            if isinstance(value, float):
                cell.number_format = "0.0000" if col in (4, 6, 10) else "0.00"
    notes = [
        "Group: Asylbek Zhunusov, Aidar Nasirov, Emir Sakiev",
        "Each file is a reduced 100-city version of the TSPLIB instance (att48: all 48 cities), so the"
        " 'Optimal Distance' column (full instance) cannot be compared directly with these results.",
        "Brute force needs (n-1)!/2 tours (99!/2 for 100 cities), so it was not run; the time is an estimate.",
        f"Branch and Bound time limit: {BB_TIME_LIMIT} s per instance. Times are one run on an"
        " Intel Core i5-1235U, Python 3.14.",
    ]
    for i, text in enumerate(notes):
        ws.cell(ws.max_row + 2 if i == 0 else ws.max_row + 1, 1, text)
    wb.save(path)


def main():
    names = sys.argv[1:]
    # same order as the Excel sheet: ali535, att48, att532, d198, d493, ...
    files = sorted(os.listdir(INSTANCE_DIR),
                   key=lambda f: (re.match(r"\D+", f).group(), int(re.search(r"\d+", f).group())))
    if names:
        files = [f for f in files if instance_name(f) in names]
    results = []
    for f in files:
        results.append(run_instance(os.path.join(INSTANCE_DIR, f)))
        print_row(results[-1])
    if names:
        print("(partial run - results not saved)")
        return
    os.makedirs(RESULT_DIR, exist_ok=True)
    with open(os.path.join(RESULT_DIR, "results.json"), "w") as fh:
        json.dump(results, fh, indent=1)
    with open(os.path.join(RESULT_DIR, "results.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["instance", "n", "nn_length", "nn_time_s", "ga_length", "ga_time_s",
                    "brute_force_length", "brute_force_time", "bb_length", "bb_time_s", "bb_status"])
        for r in results:
            w.writerow([r["name"], r["n"], f"{r['nn_length']:.2f}", f"{r['nn_time']:.6f}",
                        f"{r['ga_length']:.2f}", f"{r['ga_time']:.3f}", *brute_force_text(r),
                        f"{r['bb_length']:.2f}", f"{r['bb_time']:.3f}", bb_status(r)])
    write_excel(results, os.path.join(RESULT_DIR, "TSP_results.xlsx"))
    print(f"saved {RESULT_DIR}/results.json, results.csv, TSP_results.xlsx")


if __name__ == "__main__":
    main()
