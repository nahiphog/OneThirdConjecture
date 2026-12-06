"""Direct brute-force test of Conjecture 3.2 / Theorem 3.3 of arXiv:2104.09009 (width two, negative indices allowed).

Statement as quoted from that paper: for distinct x, y, z of a finite poset P and F(i,j) = #{L : L(y)-L(x) = i,
L(z)-L(y) = j} (i, j may be negative),
    F(i,j) F(k,l) <= F(i,l) F(k,j)   for all i <= k, j <= l.
Theorem 3.3 asserts this for posets of width two. This script enumerates all linear extensions (no DP), tests every pair of
support points, and reports violations separately for (a) all four indices positive and (b) some index negative,
by the width of the poset.
usage: python gcpc_negative.py n_max
"""
import pathlib
import subprocess
import sys
from itertools import combinations, permutations

root = pathlib.Path(__file__).resolve().parent.parent.parent
gen = root / "code" / "bin" / "genposetg.exe"


def decode(s):
    N = ord(s[1]) - 63
    bits = []
    for ch in s[2:]:
        v = ord(ch) - 63
        bits += [(v >> (5 - i)) & 1 for i in range(6)]
    rel = {(i, j) for i in range(N) for j in range(N) if bits[i * N + j]}
    changed = True
    while changed:
        changed = False
        for (a, b) in list(rel):
            for (c, d) in list(rel):
                if b == c and (a, d) not in rel:
                    rel.add((a, d))
                    changed = True
    return N, rel


out = []
first = {}
for n in range(4, int(sys.argv[1]) + 1):
    lines = [l for l in subprocess.run(f'"{gen}" {n} t', shell=True, capture_output=True, text=True).stdout.split() if l.startswith("&")]
    stats = {"w<=2": [0, 0, 0], "w>=3": [0, 0, 0]}  # posets-with-violation-positive, ...-negative, tested pair-instances
    posets_w2 = posets_w3 = 0
    vpos = {"w<=2": 0, "w>=3": 0}
    vneg = {"w<=2": 0, "w>=3": 0}
    inst = 0
    for s in lines:
        N, rel = decode(s)
        inc = lambda a, b: a != b and (a, b) not in rel and (b, a) not in rel
        width = max(len(S) for r in range(1, N + 1) for S in combinations(range(N), r) if all(inc(a, b) for a, b in combinations(S, 2)))
        key = "w<=2" if width <= 2 else "w>=3"
        exts = []
        for perm in permutations(range(N)):
            pos = [0] * N
            for i, v in enumerate(perm):
                pos[v] = i + 1
            if all(pos[a] < pos[b] for a, b in rel):
                exts.append(pos)
        for x in range(N):
            for y in range(N):
                for z in range(N):
                    if len({x, y, z}) < 3:
                        continue
                    F = {}
                    for pos in exts:
                        kk = (pos[y] - pos[x], pos[z] - pos[y])
                        F[kk] = F.get(kk, 0) + 1
                    sup = list(F)
                    for (i, j) in sup:
                        for (k, l) in sup:
                            if i <= k and j <= l:
                                inst += 1
                                lhs = F[(i, j)] * F[(k, l)]
                                rhs = F.get((i, l), 0) * F.get((k, j), 0)
                                if lhs > rhs:
                                    allpos = min(i, j, k, l) >= 1
                                    (vpos if allpos else vneg)[key] += 1
                                    tag = ("positive" if allpos else "negative", key)
                                    if tag not in first:
                                        first[tag] = (n, s, (x, y, z), (i, j), (k, l), dict(sorted(F.items())))
    out.append((n, len(lines), inst, vpos["w<=2"], vneg["w<=2"], vpos["w>=3"], vneg["w>=3"]))
    print(f"n={n}: {len(lines)} posets, {inst} (i,j,k,l) instances | width<=2: violations all-positive {vpos['w<=2']}, with a negative index {vneg['w<=2']} | "
          f"width>=3: all-positive {vpos['w>=3']}, with a negative index {vneg['w>=3']}", flush=True)
print()
for tag, v in first.items():
    print("first violation", tag, "n=%d poset %s triple %s (i,j)=%s (k,l)=%s" % v[:5])
    print("   F =", v[5])
