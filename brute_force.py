"""Brute Force (exhaustive search) for the TSP.  Time complexity: O(n!).

City 0 is fixed as the start, every ordering of the other n-1 cities is
tried, and the shortest tour is kept. A tour and its mirror image have the same
length, so only one of the two is measured: (n-1)!/2 tours in total.

Group: Asylbek Zhunusov, Aidar Nasirov, Emir Sakiev
"""
import math
import time
from itertools import permutations


def brute_force(D):
    """Return the optimal tour (list of city indices)."""
    dist = D.tolist()
    n = len(dist)
    best_len, best_tour = math.inf, None
    for perm in permutations(range(1, n)):
        if perm[0] > perm[-1]:          # mirror image of a tour already checked
            continue
        length = dist[0][perm[0]] + dist[perm[-1]][0]
        for a, b in zip(perm, perm[1:]):
            length += dist[a][b]
        if length < best_len:
            best_len, best_tour = length, [0, *perm]
    return best_tour


def estimate_seconds(n, D, sample_n=10):
    """Estimate brute-force run time for n cities without running it.

    Times a full brute-force run on the first `sample_n` cities, then scales by
    the number of permutations ((n-1)! vs (sample_n-1)!) and by the tour
    length (n vs sample_n additions per tour).
    """
    start = time.perf_counter()
    brute_force(D[:sample_n, :sample_n])
    sample_seconds = time.perf_counter() - start
    growth = math.exp(math.lgamma(n) - math.lgamma(sample_n))   # (n-1)! / (sample_n-1)!
    return sample_seconds * growth * n / sample_n


if __name__ == "__main__":
    # Demo: real run times for small n, then estimates for the benchmark sizes.
    from tsp_common import load_instance, tour_length
    D = load_instance("instances/att48.tsp.txt")
    for n in range(6, 12):
        start = time.perf_counter()
        tour = brute_force(D[:n, :n])
        print(f"n = {n:3d}   tours = {math.factorial(n - 1) // 2:>9,}   best = {tour_length(D[:n, :n], tour):9.2f}"
              f"   time = {time.perf_counter() - start:7.3f} s")
    for n in (48, 100):
        years = estimate_seconds(n, D) / (365.25 * 24 * 3600)
        print(f"n = {n:3d}   tours = {math.factorial(n - 1) / 2:.1e}   not run, estimated time = {years:.1e} years")
