"""Independent verification of the n=10 width-3 poset with delta = 6/17.

Three independent computations of the same poset (cover relations from code/bin/findwidth.exe):
  1. tools/balance.py  (ideal-lattice DP, Python big integers, Fractions)
  2. brute force over all 10! permutations (no DP at all)
  3. width by brute force over all antichains; ordinal-sum test by the definition
"""
import pathlib
import sys
from fractions import Fraction as F
from itertools import combinations, permutations

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent.parent / "tools"))
from balance import balance, transitive_closure  # noqa: E402

n = 10
covers = [(1, 2), (1, 3), (0, 4), (2, 4), (0, 5), (3, 5), (5, 6), (2, 7), (6, 7), (6, 8), (4, 9), (8, 9)]
rel = transitive_closure(n, covers)
less = lambda a, b: (a, b) in rel

# 1. DP
d, pair, total = balance(n, rel)
print("DP:          e(P) =", total, " delta =", d, " best pair", pair)

# 2. literal brute force over permutations
count = 0
before = {p: 0 for p in combinations(range(n), 2)}
for perm in permutations(range(n)):
    pos = [0] * n
    for k, v in enumerate(perm):
        pos[v] = k
    if any(pos[a] > pos[b] for a, b in rel):
        continue
    count += 1
    for a, b in before:
        if pos[a] < pos[b]:
            before[(a, b)] += 1
best = max(min(F(c, count), 1 - F(c, count)) for c in before.values())
print("brute force: e(P) =", count, " delta =", best)

# 3. width and ordinal-sum test by definition
inc = lambda a, b: a != b and not less(a, b) and not less(b, a)
width = max(len(S) for r in range(1, n + 1) for S in combinations(range(n), r)
            if all(inc(a, b) for a, b in combinations(S, 2)))
print("width (largest antichain):", width)
decomposable = False
for r in range(1, n):
    for D in combinations(range(n), r):
        Ds = set(D)
        if all(less(a, b) for a in Ds for b in range(n) if b not in Ds) and \
           all(not less(b, a) for a in Ds for b in range(n) if b not in Ds):
            decomposable = True
print("nontrivial ordinal sum:", decomposable)
ok = (d == best == F(6, 17)) and total == count == 187 and width == 3 and not decomposable
print("VERIFIED" if ok else "MISMATCH")
sys.exit(0 if ok else 1)
