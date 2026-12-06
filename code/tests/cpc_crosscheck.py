"""End-to-end cross-check of cpc.exe against brute force: recompute every counter for n = 5, 6 and compare exactly.

The Python side enumerates all permutations of each poset (no DP, no shared code with the C++), builds F(a,b) for every
ordered triple, and counts the same quantities cpc.cpp counts. Poset list: nauty genposetg output (digraph6, Hasse arcs).
usage: python cpc_crosscheck.py n
"""
import pathlib
import subprocess
import sys
from itertools import permutations

root = pathlib.Path(__file__).resolve().parent.parent.parent
n = int(sys.argv[1])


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


gen = root / "code" / "bin" / "genposetg.exe"
lines = subprocess.run(f'"{gen}" {n} t', shell=True, capture_output=True, text=True).stdout.split()
lines = [l for l in lines if l.startswith("&")]

cnt = dict(posets=0, chains=0, triples=0, inst=0, viol=0, c1=0, c2=0, thm17=0, conv=0)
for s in lines:
    N, rel = decode(s)
    cnt["posets"] += 1
    if len(rel) == N * (N - 1) // 2:
        cnt["chains"] += 1
        continue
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
                    k, l = pos[y] - pos[x], pos[z] - pos[y]
                    if k >= 1 and l >= 1:
                        F[(k, l)] = F.get((k, l), 0) + 1
                if not F:
                    continue
                cnt["triples"] += 1
                f = lambda a, b: F.get((a, b), 0)
                for a in range(1, N):
                    for b in range(1, N):
                        lhs, rhs = f(a + 1, b) * f(a, b + 1), f(a, b) * f(a + 1, b + 1)
                        if rhs:
                            cnt["inst"] += 1
                            if lhs < rhs:
                                cnt["viol"] += 1
                for a in range(1, N + 1):
                    for b in range(1, N + 1):
                        c0 = f(a + 1, b) * f(a, b + 1) >= f(a, b) * f(a + 1, b + 1)
                        c1 = f(a + 2, b) * f(a, b + 1) <= f(a + 1, b) * f(a + 1, b + 1)
                        c2 = f(a, b + 2) * f(a + 1, b) <= f(a, b + 1) * f(a + 1, b + 1)
                        cnt["c1"] += not c1
                        cnt["c2"] += not c2
                        cnt["thm17"] += (c0 + c1 + c2) < 2
                        if f(a, b) * f(a + 1, b + 1) > 0 and \
                           f(a + 1, b) * f(a, b + 1) > 2 * a * b * (min(a, b) + 1) * N * f(a, b) * f(a + 1, b + 1):
                            cnt["conv"] += 1

shards = [pathlib.Path(p) for p in sorted((root / "data" / "cpc" / f"n{n}").glob(f"n{n}_shard*.txt")) if not str(p).endswith((".log", ".err"))]
cpp = {}
for p in shards:
    for line in p.read_text().splitlines():
        k, _, v = line.partition(" ")
        if v.isdigit():
            cpp[k] = cpp.get(k, 0) + int(v)
mapping = dict(posets="posets", chains="chains", triples="triples_with_support", inst="cpc_instances", viol="cpc_violations",
               c1="cpc1_failures", c2="cpc2_failures", thm17="thm17_violations_fewer_than_two_of_CPC_CPC1_CPC2",
               conv="converse_thm14_violations")
ok = True
for k, ck in mapping.items():
    same = cnt[k] == cpp.get(ck)
    ok &= same
    print(f"{k:8s} brute force {cnt[k]:>8}   cpc.exe {cpp.get(ck)!s:>8}   {'OK' if same else 'MISMATCH'}")
print("n =", n, "->", "ALL COUNTERS IDENTICAL" if ok else "MISMATCH")
sys.exit(0 if ok else 1)
