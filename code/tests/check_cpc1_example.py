"""Brute-force check of the smallest CPC1 / CPC2 failures reported by cpc.exe, with no DP and no shared code.

Decodes the digraph6 line, enumerates all linear extensions, tabulates F(k,l) = #{f(y)-f(x)=k, f(z)-f(y)=l}
and tests CPC, CPC1, CPC2 (Chan-Pak-Panova arXiv:2306.09240, Theorem 1.7), also reporting the poset's width.
usage: python check_cpc1_example.py '&DKOGO?' 0 2 4 1 1
"""
import sys
from itertools import combinations, permutations


def decode(s):
    n = ord(s[1]) - 63
    bits = []
    for ch in s[2:]:
        v = ord(ch) - 63
        bits += [(v >> (5 - i)) & 1 for i in range(6)]
    rel = {(i, j) for i in range(n) for j in range(n) if bits[i * n + j]}
    # transitive closure
    changed = True
    while changed:
        changed = False
        for (a, b) in list(rel):
            for (c, d) in list(rel):
                if b == c and (a, d) not in rel:
                    rel.add((a, d))
                    changed = True
    return n, rel


s, x, y, z, k, l = sys.argv[1], *map(int, sys.argv[2:6]), int(sys.argv[6])
n, rel = decode(s)
inc = lambda a, b: a != b and (a, b) not in rel and (b, a) not in rel
width = max(len(S) for r in range(1, n + 1) for S in combinations(range(n), r) if all(inc(a, b) for a, b in combinations(S, 2)))
F = {}
total = 0
for perm in permutations(range(n)):
    pos = {v: i + 1 for i, v in enumerate(perm)}
    if any(pos[a] > pos[b] for a, b in rel):
        continue
    total += 1
    key = (pos[y] - pos[x], pos[z] - pos[y])
    F[key] = F.get(key, 0) + 1
f = lambda a, b: F.get((a, b), 0)
print("relations (closed):", sorted(rel))
print("width:", width, " e(P):", total)
print("F table (k,l)>=1:", {kk: v for kk, v in sorted(F.items()) if kk[0] >= 1 and kk[1] >= 1})
cpc = f(k + 1, l) * f(k, l + 1) >= f(k, l) * f(k + 1, l + 1)
cpc1 = f(k + 2, l) * f(k, l + 1) <= f(k + 1, l) * f(k + 1, l + 1)
cpc2 = f(k, l + 2) * f(k + 1, l) <= f(k, l + 1) * f(k + 1, l + 1)
print(f"k={k}, l={l}:  CPC {cpc}   CPC1 {cpc1}  [{f(k+2,l)}*{f(k,l+1)} <= {f(k+1,l)}*{f(k+1,l+1)}]   "
      f"CPC2 {cpc2}  [{f(k,l+2)}*{f(k+1,l)} <= {f(k,l+1)}*{f(k+1,l+1)}]")
print("at least two of CPC, CPC1, CPC2 hold (Thm 1.7):", cpc + cpc1 + cpc2 >= 2)
