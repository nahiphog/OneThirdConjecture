"""Describe a width-2 poset by two chains and cross relations, so two posets can be compared structurally.

usage: python describe_width2.py n "<covers>"            (covers as "0<2 0<3 ...")
       python describe_width2.py ladder n "<broken set as 1,5,8>"
Prints: chain sizes p<=q, and for each element a_i of the shorter chain: l(i) = number of chain-B elements below a_i and
u(i) = index (1-based) of the lowest B element above a_i (q+1 if none) -- the same parametrisation as code/cpp/width2.cpp.
Chain partition by Dilworth (maximum matching); when several partitions exist the one found is printed, so two isomorphic
posets can print different parameters. Isomorphism is therefore tested separately, by comparing delta, e(P) and Hasse degree
sequences.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent.parent / "tools"))
from balance import balance, transitive_closure  # noqa: E402

if sys.argv[1] == "ladder":
    n = int(sys.argv[2])
    broken = {int(x) for x in sys.argv[3].split(",") if x}
    covers = [(i, i + 2) for i in range(n - 2)] + [(i, i + 3) for i in range(n - 3) if i not in broken]
else:
    n = int(sys.argv[1])
    covers = [tuple(map(int, c.split("<"))) for c in sys.argv[2].split()]
rel = transitive_closure(n, covers)
less = lambda a, b: (a, b) in rel
matchR = {}


def aug(u, seen):
    for v in range(n):
        if less(u, v) and v not in seen:
            seen.add(v)
            if v not in matchR or aug(matchR[v], seen):
                matchR[v] = u
                return True
    return False


for u in range(n):
    aug(u, set())
nxt = {u: v for v, u in matchR.items()}
chains = []
for s in [v for v in range(n) if v not in matchR]:
    c = [s]
    while c[-1] in nxt:
        c.append(nxt[c[-1]])
    chains.append(c)
chains.sort(key=len)
A, B = chains[0], chains[1]
l = [sum(1 for b in B if less(b, a)) for a in A]
u = [next((j + 1 for j, b in enumerate(B) if less(a, b)), len(B) + 1) for a in A]
cov = [(a, b) for (a, b) in rel if not any(less(a, c) and less(c, b) for c in range(n))]
deg = sorted((sum(1 for c in cov if c[0] == v), sum(1 for c in cov if c[1] == v)) for v in range(n))
d, pair, total = balance(n, rel)
print(f"n={n} chains p={len(A)} q={len(B)}  e(P)={total}  delta={d}={float(d):.9f}")
print("l =", ",".join(map(str, l)))
print("u =", ",".join(map(str, u)))
print("cover count:", len(cov), " (out,in)-degree multiset:", deg)
