"""Nearest Neighbor heuristic for the TSP.  Time complexity: O(n^2).

Start at a city, repeatedly travel to the closest unvisited city, and finally
return to the start.

Group: Asylbek Zhunusov, Aidar Nasirov, Emir Sakiev
"""


def nearest_neighbor(D, start=0):
    """Return the nearest-neighbour tour (list of city indices) starting at `start`."""
    dist = D.tolist() if hasattr(D, "tolist") else D
    n = len(dist)
    unvisited = set(range(n))
    unvisited.remove(start)
    tour = [start]
    current = start
    while unvisited:
        row = dist[current]
        # ties are broken by the lower city index so the result is deterministic
        current = min(unvisited, key=lambda city: (row[city], city))
        unvisited.remove(current)
        tour.append(current)
    return tour
