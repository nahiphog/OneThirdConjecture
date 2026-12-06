"""Independent verification of a poset found by the annealer.

usage: python verify_poset.py n "<cover relations like 0<2 0<3 ...>"  [expected_fraction]

Checks, by methods that share no code with anneal.cpp / ideal_dp.hpp:
  1. delta, e(P) with tools/balance.py (generic ideal-lattice DP, Python big integers, Fractions)
  2. delta, e(P) with a fresh two-chain lattice-path DP written below (valid because width <= 2 is verified in step 4)
  3. not an ordinal sum: incomparability graph is connected (for posets, P is a nontrivial ordinal sum iff it is disconnected)
  4. width <= 2: no three pairwise incomparable elements
"""
import pathlib
import sys
from fractions import Fraction as F
from itertools import combinations

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent.parent / "tools"))
from balance import balance, transitive_closure  # noqa: E402

n = int(sys.argv[1])
covers = [tuple(map(int, c.split("<"))) for c in sys.argv[2].split()]
expected = F(sys.argv[3]) if len(sys.argv) > 3 else None
rel = transitive_closure(n, covers)
less = lambda a, b: (a, b) in rel
inc = lambda a, b: a != b and not less(a, b) and not less(b, a)

# 3 and 4
seen, stack = {0}, [0]
while stack:
    v = stack.pop()
    for w in range(n):
        if w not in seen and inc(v, w):
            seen.add(w)
            stack.append(w)
connected = len(seen) == n
has_antichain3 = any(inc(a, b) and inc(a, c) and inc(b, c) for a, b, c in combinations(range(n), 3))
print(f"incomparability graph connected (so not an ordinal sum): {connected}")
print(f"three pairwise incomparable elements exist: {has_antichain3}  (False means width <= 2)")

# 1. generic DP
d1, pair1, total1 = balance(n, rel)
print(f"[1] generic ideal-lattice DP:   e(P) = {total1}   delta = {d1} = {float(d1):.9f}   best pair {pair1}")

# 2. two-chain lattice-path DP. Greedy chain partition via bipartite matching (Dilworth).
matchR = {}


def aug(u, seen_):
    for v in range(n):
        if less(u, v) and v not in seen_:
            seen_.add(v)
            if v not in matchR or aug(matchR[v], seen_):
                matchR[v] = u
                return True
    return False


for u in range(n):
    aug(u, set())
nxt = {u: v for v, u in matchR.items()}
starts = [v for v in range(n) if v not in matchR]
chains = []
for s in starts:
    c = [s]
    while c[-1] in nxt:
        c.append(nxt[c[-1]])
    chains.append(c)
assert len(chains) <= 2 and sum(map(len, chains)) == n, "chain partition failed"
A = chains[0]
B = chains[1] if len(chains) > 1 else []
posA = {v: i for i, v in enumerate(A)}
posB = {v: i for i, v in enumerate(B)}
# state (i, j) = first i elements of A and first j of B placed; allowed iff every predecessor of a placed element is placed.


def ok(i, j):
    placed = set(A[:i]) | set(B[:j])
    return all(all((u in placed) for u in range(n) if less(u, v)) for v in placed)


valid = {(i, j): ok(i, j) for i in range(len(A) + 1) for j in range(len(B) + 1)}
f = {(0, 0): 1}
for s in range(1, n + 1):
    for i in range(max(0, s - len(B)), min(len(A), s) + 1):
        j = s - i
        if not valid[(i, j)]:
            continue
        f[(i, j)] = (f.get((i - 1, j), 0) if i > 0 else 0) + (f.get((i, j - 1), 0) if j > 0 else 0)
g = {(len(A), len(B)): 1}
for s in range(n - 1, -1, -1):
    for i in range(max(0, s - len(B)), min(len(A), s) + 1):
        j = s - i
        if not valid[(i, j)]:
            continue
        g[(i, j)] = (g.get((i + 1, j), 0) if i < len(A) and valid[(i + 1, j)] else 0) + \
                    (g.get((i, j + 1), 0) if j < len(B) and valid[(i, j + 1)] else 0)
total2 = g[(0, 0)]
# probability that a (in A) comes before b (in B): sum over states where the next step places a and b is not yet placed
best2 = F(0)
for a in A:
    for b in B:
        if not inc(a, b):
            continue
        cnt = 0
        ia, jb = posA[a], posB[b]
        for (i, j), fv in f.items():
            if i == ia and j <= jb and (i + 1, j) in g and valid[(i + 1, j)]:  # next element placed is a, b not placed (j <= jb)
                cnt += fv * g[(i + 1, j)]
        p = F(cnt, total2)
        best2 = max(best2, min(p, 1 - p))
print(f"[2] two-chain lattice-path DP:  e(P) = {total2}   delta = {best2} = {float(best2):.9f}")

ok_all = connected and not has_antichain3 and d1 == best2 and total1 == total2
if expected is not None:
    ok_all &= d1 == expected
    print(f"expected {expected}: {'match' if d1 == expected else 'MISMATCH'}")
print("VERIFIED" if ok_all else "NOT VERIFIED")
sys.exit(0 if ok_all else 1)
