"""Exact balance constants of finite posets.

A poset is given as (n, rel) where rel is a set of pairs (a, b) meaning a < b,
already transitively closed. Counting uses a dynamic program over order ideals
(down-sets), so cost is about (#ideals * n^2), not n!.
All arithmetic uses Python integers and Fractions. No floating point is used in
any comparison.
"""
from fractions import Fraction
from itertools import combinations


def down_masks(n, rel):
    """pred[i] = bitmask of elements that must come before i."""
    pred = [0] * n
    for a, b in rel:
        pred[b] |= 1 << a
    return pred


def pair_counts(n, rel):
    """Return (total, before) where before[y][x] = # extensions with y before x."""
    pred = down_masks(n, rel)
    full = (1 << n) - 1

    # f[I] = # ways to reach ideal I from the empty ideal.
    f = {0: 1}
    layers = [[0]]
    for _ in range(n):
        nxt = {}
        for I in layers[-1]:
            for y in range(n):
                if not (I >> y) & 1 and (pred[y] & ~I) == 0:
                    J = I | (1 << y)
                    nxt[J] = nxt.get(J, 0) + f[I]
        for J, v in nxt.items():
            f[J] = v
        layers.append(list(nxt))

    # g[I] = # ways to finish from I to the full set.
    g = {full: 1}
    for layer in reversed(layers[:-1]):
        for I in layer:
            tot = 0
            for y in range(n):
                if not (I >> y) & 1 and (pred[y] & ~I) == 0:
                    tot += g[I | (1 << y)]
            g[I] = tot
    total = g[0]

    before = [[0] * n for _ in range(n)]
    for I, fi in f.items():
        for y in range(n):
            if not (I >> y) & 1 and (pred[y] & ~I) == 0:
                w = fi * g[I | (1 << y)]
                for x in range(n):
                    if x != y and not (I >> x) & 1:
                        before[y][x] += w
    return total, before


def balance(n, rel):
    """Return (delta, best_pair, total) with delta as an exact Fraction."""
    total, before = pair_counts(n, rel)
    best, arg = Fraction(0), None
    for x, y in combinations(range(n), 2):
        p = Fraction(before[x][y], total)
        d = min(p, 1 - p)
        if d > best:
            best, arg = d, (x, y)
    return best, arg, total


def pair_prob(n, rel, x, y):
    total, before = pair_counts(n, rel)
    return Fraction(before[x][y], total)


def transitive_closure(n, edges):
    reach = [0] * n
    for a, b in edges:
        reach[a] |= 1 << b
    for k in range(n):
        for i in range(n):
            if (reach[i] >> k) & 1:
                reach[i] |= reach[k]
    return {(i, j) for i in range(n) for j in range(n) if (reach[i] >> j) & 1}


def is_chain(n, rel):
    return len(rel) == n * (n - 1) // 2
