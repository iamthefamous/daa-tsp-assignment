"""Build the LaTeX table and chart data for the report from results/results.json.

    python3 report/make_tables.py      (run from the project folder)
"""
import json

SECONDS_PER_YEAR = 365.25 * 24 * 3600
results = json.load(open("results/results.json"))


def tex(name):
    return name.replace("_", r"\_")


rows = []
for r in results:
    status = r"\checkmark" if r["bb_proven"] else \
        f"{(r['bb_length'] - r['bb_lower_bound']) / r['bb_length'] * 100:.2f}\\%"
    rows.append(f"{tex(r['name'])} & {r['n']} & {r['nn_length']:,.2f} & {r['nn_time'] * 1000:.2f} & "
                f"{r['ga_length']:,.2f} & {r['ga_time']:.1f} & {r['bb_length']:,.2f} & "
                f"{r['bb_lower_bound']:,.2f} & {r['bb_time']:.1f} & {status} \\\\")
open("report/results_table.tex", "w").write("\n".join(rows) + "\n")

# gap of NN and GA to the best Branch and Bound tour, in percent
with open("report/gaps.dat", "w") as fh:
    fh.write("name nn ga\n")
    for r in results:
        # lengths are multiples of 0.01; rounding removes float noise like -0.000
        best, nn, ga = (round(r[k], 2) for k in ("bb_length", "nn_length", "ga_length"))
        fh.write(f"{r['name']} {(nn - best) / best * 100:.3f} {(ga - best) / best * 100:.3f}\n")

with open("report/times.dat", "w") as fh:
    fh.write("name nn ga bb\n")
    for r in results:
        fh.write(f"{r['name']} {r['nn_time']:.6f} {r['ga_time']:.3f} {r['bb_time']:.3f}\n")

def sci(x):
    mant, exp = f"{x:.1e}".split("e")
    return f"${mant} \\times 10^{{{int(exp)}}}$"


# one row per instance size (estimates differ only by timing noise)
with open("report/brute_force_table.tex", "w") as fh:
    for n in sorted({r["n"] for r in results if "bf_estimated_time" in r}):
        years = [r["bf_estimated_time"] / SECONDS_PER_YEAR for r in results if r["n"] == n]
        span = sci(min(years)) if len(years) == 1 else f"{sci(min(years))} -- {sci(max(years))}"
        fh.write(f"{n} & {len(years)} & {span} \\\\\n")

proven = sum(r["bb_proven"] for r in results)
print(f"wrote report tables ({len(results)} instances, {proven} proven optimal)")
