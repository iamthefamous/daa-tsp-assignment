"""Genetic Algorithm for the TSP.

Each individual is a tour (a permutation of the cities).
  - selection : tournament (best of k random individuals)
  - crossover : Order Crossover (OX) - keeps a slice of parent 1, fills the
                rest in the order the cities appear in parent 2
  - mutation  : inversion - reverses a random segment of the tour
  - elitism   : the best tours are copied unchanged to the next generation
Time complexity: O(generations * population * n).

Group: Asylbek Zhunusov, Aidar Nasirov, Emir Sakiev
"""
import numpy as np


def order_crossover(p1, p2, rng):
    n = len(p1)
    a, b = sorted(rng.choice(n, 2, replace=False))
    child = np.empty(n, dtype=p1.dtype)
    child[a:b + 1] = p1[a:b + 1]
    taken = np.zeros(n, dtype=bool)
    taken[p1[a:b + 1]] = True
    rest = np.roll(p2, -(b + 1))          # parent 2, read from just after the slice
    child[(b + 1 + np.arange(n - (b - a + 1))) % n] = rest[~taken[rest]]
    return child


def genetic_algorithm(D, pop_size=200, generations=2000, crossover_rate=0.9,
                      mutation_rate=0.3, tournament_size=5, elite=2, seed=42):
    """Return the best tour found (list of city indices)."""
    rng = np.random.default_rng(seed)
    n = len(D)

    def lengths(population):
        return D[population, np.roll(population, -1, axis=1)].sum(axis=1)

    pop = np.array([rng.permutation(n) for _ in range(pop_size)])
    fit = lengths(pop)
    for _ in range(generations):
        children = [pop[i].copy() for i in np.argsort(fit)[:elite]]
        # tournament selection of two parents for every remaining child
        cand = rng.integers(0, pop_size, size=(pop_size - elite, 2, tournament_size))
        parents = np.take_along_axis(cand, fit[cand].argmin(axis=2)[..., None], axis=2)[..., 0]
        for i1, i2 in parents:
            if rng.random() < crossover_rate:
                child = order_crossover(pop[i1], pop[i2], rng)
            else:
                child = pop[i1].copy()
            if rng.random() < mutation_rate:
                a, b = sorted(rng.choice(n, 2, replace=False))
                child[a:b + 1] = child[a:b + 1][::-1]
            children.append(child)
        pop = np.array(children)
        fit = lengths(pop)
    return pop[fit.argmin()].tolist()
