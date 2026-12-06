"""Broken-rung ladders (Peczarski) against my exhaustive width-2 minima and my annealing results.

Ladder definition (Gupta's code, census_witness.py, from Peczarski, Exp. Math. 28 (2019)): ground set x_0..x_{n-1},
x_i < x_{i+2} for every i, rungs x_i < x_{i+3} for every i NOT in `broken`, transitive closure. Ladders that are
nontrivial ordinal sums are excluded. delta is computed by my C++ engine (balance_cli.exe), exactly.

Parts
  A. validation of my construction: Gupta's published L_{14,1,9} Hasse digraph6, and his Table 1 values for n = 9..14
  B. every ladder (all 2^(n-3) broken sets) for n <= 21: minimum delta and ALL broken sets attaining it
  C. comparison with the exhaustive width-2 minimum (n <= 17) and with annealing (n = 18..30, restricted ladder search
     with at most 5 broken rungs for n > 21; labelled as restricted)
usage: python ladder_compare.py
"""
import itertools
import pathlib
import re
import subprocess
from fractions import Fraction as F

root = pathlib.Path(__file__).resolve().parent.parent.parent
cli = root / "code" / "bin" / "balance_cli.exe"


def ladder_relations(n, broken):
    rel = [(i, i + 2) for i in range(n - 2)]
    rel += [(i, i + 3) for i in range(n - 3) if i not in broken]
    return rel


def run(cases):
    inp = "\n".join(f"{n} {len(r)} " + " ".join(f"{a} {b}" for a, b in r) for n, r in cases) + "\n"
    out = subprocess.run([str(cli)], input=inp, capture_output=True, text=True, check=True).stdout.strip().splitlines()
    res = []
    for line in out:
        t = line.split()
        res.append((F(int(t[1]), int(t[0])), int(t[0]), int(t[6])))  # delta, e(P), decomposable
    return res


def digraph6_covers(n, rel):
    """Hasse diagram of the closure, digraph6 (same layout as genposetg)."""
    up = [0] * n
    for a, b in rel:
        up[a] |= 1 << b
    for k in range(n):
        for x in range(n):
            if (up[x] >> k) & 1:
                up[x] |= up[k]
    cov = []
    for x in range(n):
        m = up[x]
        for y in range(n):
            if (up[x] >> y) & 1:
                m &= ~up[y]
        cov.append(m)
    bits = [(cov[x] >> y) & 1 for x in range(n) for y in range(n)]
    while len(bits) % 6:
        bits.append(0)
    return "&" + chr(63 + n) + "".join(chr(63 + sum(b << (5 - i) for i, b in enumerate(bits[p:p + 6]))) for p in range(0, len(bits), 6))


lines = []
P = lambda s="": (lines.append(s), print(s))

# ---------------- A. validation ----------------
P("## A. Validation of my ladder construction")
GUPTA_L14 = "&MK?@??K?@_?K?@_?K?@_?K?@??K?@?????"  # from his data/census-n14.txt
mine = digraph6_covers(14, ladder_relations(14, {1, 9}))
P(f"- L_14,1,9 Hasse digraph6, mine: `{mine}`")
P(f"- L_14,1,9 Hasse digraph6, Gupta's census-n14.txt: `{GUPTA_L14}`  -> {'IDENTICAL' if mine == GUPTA_L14 else 'DIFFERENT'}")
gupta_table = {9: (F(6, 17), {1, 2, 3, 4}), 10: (F(37, 106), {1, 5}), 11: (F(20, 57), {1, 6}), 12: (F(97, 277), {1, 7}),
               13: (F(157, 448), {1, 8}), 14: (F(254, 725), {1, 9})}
ok_A = mine == GUPTA_L14

# ---------------- B. exhaustive ladders ----------------
best = {}
for n in range(7, 22):
    cases, sets = [], []
    for size in range(0, n - 2):
        for br in itertools.combinations(range(n - 3), size) if size <= n - 3 else []:
            cases.append((n, ladder_relations(n, set(br))))
            sets.append(br)
    res = run(cases)
    vals = [(d, br, e) for (d, e, dec), br in zip(res, sets) if not dec]
    m = min(v[0] for v in vals)
    arg = [br for d, br, e in vals if d == m]
    best[n] = (m, arg)
P("")
P("## B. Worst broken-rung ladder (all 2^(n-3) broken sets, ordinal sums excluded)")
P("")
P("| n | min δ over ladders | decimal | broken sets attaining it |")
P("|---|---|---|---|")
for n, (m, arg) in best.items():
    P(f"| {n} | {m} | {float(m):.6f} | {'; '.join('{' + ','.join(map(str, a)) + '}' for a in arg[:4])}{' …' if len(arg) > 4 else ''} |")
for n, (v, bs) in gupta_table.items():
    same = best[n][0] == v and tuple(sorted(bs)) in [tuple(sorted(a)) for a in best[n][1]]
    ok_A &= same
P("")
P(f"Gupta's Table 1 for n = 9..14 (value and broken set): {'ALL REPRODUCED' if ok_A else 'MISMATCH'}")

# ---------------- C. comparison with exhaustive width-2 minima and annealing ----------------
exact2 = {}
for line in (root / "data" / "width2" / "summary.md").read_text(encoding="utf-8").splitlines():
    m = re.match(r"\| (\d+) \| \d+ \| \d+ \| \d+ \| (\d+/\d+)", line)
    if m:
        exact2[int(m.group(1))] = F(m.group(2))
anneal = {}
for line in (root / "data" / "anneal" / "best_by_n.md").read_text(encoding="utf-8").splitlines():
    m = re.match(r"\| (\d+) \| (\d+/\d+) \|", line)
    if m:
        anneal[int(m.group(1))] = F(m.group(2))

lad = {n: best[n][0] for n in best}
for n in range(22, 31):  # restricted search: at most 5 broken rungs
    cases, sets = [], []
    for size in range(0, 6):
        for br in itertools.combinations(range(n - 3), size):
            cases.append((n, ladder_relations(n, set(br))))
            sets.append(br)
    res = run(cases)
    vals = [(d, br) for (d, e, dec), br in zip(res, sets) if not dec]
    m = min(v[0] for v in vals)
    lad[n] = m
    best[n] = (m, [br for d, br in vals if d == m])

P("")
P("## C. Ladders against exhaustive width-2 minima (n ≤ 17) and annealing (n ≥ 18)")
P("")
P("Ladder search is exhaustive for n ≤ 21 and restricted to at most 5 broken rungs for n ≥ 22 (marked †).")
P("")
P("| n | worst ladder | exact width-2 minimum (mine) | ladder = exact? | annealing best (mine) | annealing vs ladder |")
P("|---|---|---|---|---|---|")
verdict = []
for n in range(9, 31):
    L = lad[n]
    e = exact2.get(n)
    a = anneal.get(n)
    eq = "-" if e is None else ("yes" if e == L else ("**exact is LOWER**" if e < L else "ladder is lower (impossible)"))
    av = "-" if a is None else ("equal" if a == L else ("**annealing LOWER than every ladder**" if a < L else "annealing higher (search missed the ladder)"))
    P(f"| {n}{'†' if n >= 22 else ''} | {L} = {float(L):.6f} | {e if e else '-'} | {eq} | {a if a else '-'} | {av} |")
    verdict.append((n, e, L, a))
(root / "data" / "ladder_compare.md").write_text("# Broken-rung ladders vs my width-2 and annealing results\n\n" + "\n".join(lines) + "\n", encoding="utf-8")
