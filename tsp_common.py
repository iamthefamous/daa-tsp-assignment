"""Shared helpers for the TSP benchmark: instance loading and tour checking.

Design & Analysis of Algorithms - TSP benchmark
Group: Asylbek Zhunusov, Aidar Nasirov, Emir Sakiev
"""
import os

import numpy as np


def instance_name(path):
    """'att48.tsp.txt' -> 'att48', 'ali535.txt' -> 'ali535'."""
    name = os.path.basename(path)
    for suffix in (".txt", ".tsp"):
        if name.endswith(suffix):
            name = name[: -len(suffix)]
    return name


def load_instance(path):
    """Read an edge-list file ("i j distance" per line, 1-based, '#' comments).

    Returns a symmetric n x n float distance matrix. Raises ValueError if the
    file does not describe a complete graph.
    """
    edges = []
    with open(path) as fh:
        for line in fh:
            parts = line.split()
            if not parts or parts[0].startswith("#"):
                continue
            edges.append((int(parts[0]) - 1, int(parts[1]) - 1, float(parts[2])))
    n = 1 + max(max(i, j) for i, j, _ in edges)
    D = np.full((n, n), np.nan)
    np.fill_diagonal(D, 0.0)
    for i, j, w in edges:
        D[i, j] = D[j, i] = w
    if np.isnan(D).any():
        raise ValueError(f"{path}: distance matrix is incomplete")
    return D


def tour_length(D, tour):
    """Length of the closed tour (returns to its first city)."""
    t = np.asarray(tour)
    return float(D[t, np.roll(t, -1)].sum())


def check_tour(tour, n):
    """Raise AssertionError unless `tour` visits every one of the n cities exactly once."""
    assert len(tour) == n and sorted(int(c) for c in tour) == list(range(n)), "invalid tour"
