"""Branch and Bound for the TSP (exact).

Lower bound: the Held-Karp 1-tree bound. A 1-tree is a minimum spanning tree
on cities 1..n-1 plus the two cheapest edges of city 0. Every tour is a
1-tree, so the cheapest 1-tree can never be longer than the best tour. City
penalties (pi) are tuned by subgradient ascent to push the 1-tree towards a
tour, which makes the bound much tighter.

Branching: pick a city with more than two 1-tree edges and split on two of
its edges e1, e2 into: (e1 excluded) | (e1 included, e2 excluded) |
(e1 and e2 included). Branches whose bound cannot beat the best tour so far
are pruned. The first upper bound comes from nearest neighbour + 2-opt +
Or-opt.

Worst-case time is still exponential, so a time limit is used. If it runs
out, the best tour and a proven lower bound are returned.

Group: Asylbek Zhunusov, Aidar Nasirov, Emir Sakiev
"""
import math
import time

import numpy as np

from nearest_neighbor import nearest_neighbor

EXCLUDED = 1e18   # weight of a forbidden edge
FORCED = -1e15    # weight that makes an edge always enter the 1-tree
EPS = 1e-6
ROOT_ASCENT = (10000, 1.0, 100)    # max iterations, first step size, patience
CHILD_ASCENT = (100, 0.5, 10)


# ---------- upper bound: nearest neighbour + 2-opt + Or-opt ----------

def _two_opt(t, C):
    improved = True
    while improved:
        improved = False
        for i in range(len(t) - 2):
            a, b = t[i], t[i + 1]
            c, d = t[i + 2:], np.roll(t, -1)[i + 2:]
            delta = C[a, c] + C[b, d] - C[a, b] - C[c, d]
            j = int(delta.argmin())
            if delta[j] < -EPS:
                j += i + 2
                t[i + 1:j + 1] = t[i + 1:j + 1][::-1].copy()
                improved = True
    return t


def _or_opt(t, C):
    """Move a segment of 1-3 cities (optionally reversed) to a better place."""
    n, improved = len(t), False
    for size in (1, 2, 3):
        if n - size < 3:
            break
        i = 0
        while i < n:
            r = np.roll(t, -i)
            s0, s1, rest = r[0], r[size - 1], r[size:]
            gain = C[rest[-1], s0] + C[s1, rest[0]] - C[rest[-1], rest[0]]
            x, y = rest[:-1], rest[1:]
            fwd = C[x, s0] + C[s1, y] - C[x, y]
            rev = C[x, s1] + C[s0, y] - C[x, y]
            use_rev = rev.min() < fwd.min()
            k = int(rev.argmin() if use_rev else fwd.argmin())
            if (rev[k] if use_rev else fwd[k]) < gain - EPS:
                seg = r[:size][::-1] if use_rev else r[:size]
                t = np.concatenate([rest[:k + 1], seg, rest[k + 1:]])
                improved = True
            i += 1
    return t, improved


def _initial_tour(C):
    n = len(C)
    best, best_len = None, math.inf
    for start in range(0, n, max(1, n // 10)):
        t = np.array(nearest_neighbor(C, start))
        improved = True
        while improved:
            t, improved = _or_opt(_two_opt(t, C), C)
        length = C[t, np.roll(t, -1)].sum()
        if length < best_len:
            best, best_len = t, length
    return best


# ---------- lower bound: Held-Karp 1-tree ----------

def _weights(C, forced, excluded):
    """Edge weights for one search node, or None if the node has no tour."""
    n = len(C)
    W = C.copy()
    np.fill_diagonal(W, EXCLUDED)
    for i, j in excluded:
        W[i, j] = W[j, i] = EXCLUDED

    # forced edges must form simple paths (or one full tour)
    root, size, deg = list(range(n)), [1] * n, [0] * n

    def find(x):
        while root[x] != x:
            root[x] = root[root[x]]
            x = root[x]
        return x

    for i, j in forced:
        if (i, j) in excluded:
            return None
        deg[i] += 1
        deg[j] += 1
        if deg[i] > 2 or deg[j] > 2:
            return None
        ri, rj = find(i), find(j)
        if ri == rj:
            if size[ri] < n:            # would close a sub-tour
                return None
        else:
            root[ri] = rj
            size[rj] += size[ri]

    # a city with two forced edges cannot use any other edge
    full = [x for x in range(n) if deg[x] == 2]
    W[full, :] = EXCLUDED
    W[:, full] = EXCLUDED
    # joining the two ends of a partial path would close a sub-tour
    ends = {}
    for x in range(n):
        if deg[x] == 1:
            ends.setdefault(find(x), []).append(x)
    for r, (a, b) in ends.items():
        if size[r] < n:
            W[a, b] = W[b, a] = EXCLUDED
    for i, j in forced:
        W[i, j] = W[j, i] = FORCED
    if ((W < EXCLUDED / 2).sum(axis=1) < 2).any():
        return None
    return W


def _one_tree(W, C, pi):
    """Cheapest 1-tree under weights W + pi. Returns (bound, degrees, edges) or None."""
    n = len(W)
    M = W + pi[:, None] + pi[None, :]
    in_tree = np.zeros(n, dtype=bool)
    in_tree[[0, 1]] = True
    key, parent = M[1].copy(), np.ones(n, dtype=int)
    key[in_tree] = np.inf
    edges = []
    for _ in range(n - 2):              # Prim's MST on cities 1..n-1
        v = int(key.argmin())
        if key[v] >= EXCLUDED / 2:
            return None
        edges.append((parent[v], v))
        in_tree[v], key[v] = True, np.inf
        better = (M[v] < key) & ~in_tree
        key[better], parent[better] = M[v][better], v
    a, b = np.argpartition(M[0, 1:], 1)[:2] + 1
    if max(M[0, a], M[0, b]) >= EXCLUDED / 2:
        return None
    edges += [(0, a), (0, b)]
    e = np.array(edges)
    deg = np.bincount(e.ravel(), minlength=n)
    return C[e[:, 0], e[:, 1]].sum() + pi @ (deg - 2), deg, edges


def _ascent(W, C, pi, ub, iterations, step, patience):
    """Subgradient ascent on the penalties (Polyak step with momentum; the
    step is halved when the bound stops improving).
    Returns the best (bound, deg, edges, pi) or None if the node has no tour."""
    best, stall, direction = None, 0, 0
    for _ in range(iterations):
        tree = _one_tree(W, C, pi)
        if tree is None:
            return None
        bound, deg, edges = tree
        g = deg - 2
        if not g.any():                 # the 1-tree is a tour
            return bound, deg, edges, pi
        if best is None or bound > best[0] + EPS:
            best, stall = (bound, deg, edges, pi), 0
        else:
            stall += 1
            if stall >= patience:
                step, stall = step / 2, 0
        direction = g + 0.7 * direction
        norm = direction @ direction
        if math.ceil(bound - EPS) >= ub or step < 1e-3 or norm == 0:
            break
        pi = pi + step * (ub - bound) / norm * direction
    return best


def _edges_to_tour(edges, n):
    adj = [[] for _ in range(n)]
    for i, j in edges:
        adj[i].append(int(j))
        adj[j].append(int(i))
    tour, prev = [0], None
    while len(tour) < n:
        nxt = adj[tour[-1]][0] if adj[tour[-1]][0] != prev else adj[tour[-1]][1]
        prev = tour[-1]
        tour.append(nxt)
    return tour


# ---------- search ----------

def branch_and_bound(D, time_limit=600.0):
    """Return dict: tour, proven (optimal?), lower_bound, nodes, root_bound."""
    start = time.perf_counter()
    n = len(D)
    C = np.rint(D * 100)                # distances have 2 decimals -> exact integers
    assert np.allclose(C, D * 100, atol=1e-6), "expects distances with at most 2 decimals"

    best_tour = _initial_tour(C)
    ub = int(C[best_tour, np.roll(best_tour, -1)].sum())
    stack = [((), frozenset(), np.zeros(n), -math.inf)]   # forced, excluded, pi, parent bound
    nodes, root_bound = 0, None

    while stack:
        if nodes and time.perf_counter() - start > time_limit:
            break
        forced, excluded, pi, _ = stack.pop()
        nodes += 1
        W = _weights(C, forced, excluded)
        if W is None:
            continue
        is_root = root_bound is None
        result = _ascent(W, C, pi, ub, *(ROOT_ASCENT if is_root else CHILD_ASCENT))
        if result is None:
            continue
        bound, deg, edges, pi = result
        if is_root:
            root_bound = bound
        if math.ceil(bound - EPS) >= ub:
            continue                    # prune: cannot beat the best tour
        if not (deg - 2).any():         # the 1-tree is a tour: new best
            ub, best_tour = int(round(bound)), np.array(_edges_to_tour(edges, n))
            continue

        v = int(deg.argmax())
        forced_set = set(forced)
        free = [tuple(sorted((int(i), int(j)))) for i, j in edges if v in (i, j)]
        free = [e for e in free if e not in forced_set]
        free.sort(key=lambda e: C[e] + pi[e[0]] + pi[e[1]], reverse=True)
        e1, e2 = free[0], free[1]
        children = [(forced, excluded | {e1}), (forced + (e1,), excluded | {e2})]
        if not any(v in e for e in forced):
            children.append((forced + (e1, e2), excluded))
        for f, x in reversed(children):
            stack.append((f, x, pi, bound))

    proven = not stack
    lower = ub if proven else min(ub, min(math.ceil(b - EPS) for *_, b in stack))
    return {
        "tour": [int(c) for c in best_tour],
        "proven": proven,
        "lower_bound": lower / 100,
        "nodes": nodes,
        "root_bound": (root_bound or 0) / 100,
    }
