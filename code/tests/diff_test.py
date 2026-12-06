"""Differential test: C++ engine (balance_cli) vs an independent Python implementation.

For random posets with n = 5..12 compare: e(P), the best balance (exact), the height sums
S_x, the range, the width>=3 flag and the ordinal-sum flag.

The Python side uses (a) tools/balance.py for e(P) and pair counts, (b) its own DP for height sums,
(c) subset enumeration for the ordinal-sum test (the definition, not the ideal-layer shortcut),
(d) triple enumeration for width >= 3.
"""
import pathlib
import random
import subprocess
import sys
from fractions import Fraction as F
from itertools import combinations

code = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(code.parent / "tools"))
from balance import pair_counts, transitive_closure  # noqa: E402

PER_N = int(sys.argv[1]) if len(sys.argv) > 1 else 10000
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 20261205
rng = random.Random(SEED)


def random_poset(n):
    order = list(range(n))
    rng.shuffle(order)
    p = rng.choice([0.05, 0.1, 0.2, 0.3, 0.45, 0.6])
    rel = [(order[a], order[b]) for a in range(n) for b in range(a + 1, n) if rng.random() < p]
    return rel


def py_reference(n, rel):
    closed = transitive_closure(n, rel)
    total, before = pair_counts(n, closed)
    best = 0
    for x, y in combinations(range(n), 2):
        b = before[x][y]
        best = max(best, min(b, total - b))
    pred = [0] * n
    for a, b in closed:
        pred[b] |= 1 << a
    succ = [0] * n
    for a, b in closed:
        succ[a] |= 1 << b
    inc = [((1 << n) - 1) & ~(1 << i) & ~pred[i] & ~succ[i] for i in range(n)]
    rng_ = max(bin(m).count("1") for m in inc)
    w3 = any(((inc[a] >> b) & 1) and ((inc[a] >> c) & 1) and ((inc[b] >> c) & 1)
             for a, b, c in combinations(range(n), 3))
    # ordinal sum by definition: nonempty proper down-set D with every element outside D above all of D
    full = (1 << n) - 1
    decomposable = False
    for D in range(1, full):
        if all((pred[j] & D) == D for j in range(n) if not (D >> j) & 1) and \
           all((pred[j] & ~D) == 0 for j in range(n) if (D >> j) & 1):
            decomposable = True
            break
    # height sums via an independent DP: S_x = sum over extensions of position of x
    f = {0: 1}
    layer = [0]
    for _ in range(n):
        nxt = {}
        for I in layer:
            for y in range(n):
                if not (I >> y) & 1 and (pred[y] & ~I) == 0:
                    J = I | (1 << y)
                    nxt[J] = nxt.get(J, 0) + f[I]
        f.update(nxt)
        layer = list(nxt)
    g = {full: 1}
    for size in range(n - 1, -1, -1):
        for I in [m for m in f if bin(m).count("1") == size]:
            g[I] = sum(g[I | (1 << y)] for y in range(n) if not (I >> y) & 1 and (pred[y] & ~I) == 0)
    S = [0] * n
    for I, fi in f.items():
        k = bin(I).count("1")
        for y in range(n):
            if not (I >> y) & 1 and (pred[y] & ~I) == 0:
                S[y] += (k + 1) * fi * g[I | (1 << y)]
    return total, best, int(w3), rng_, int(decomposable), S


def run_cpp(cases):
    inp = "\n".join(f"{n} {len(rel)} " + " ".join(f"{a} {b}" for a, b in rel) for n, rel in cases) + "\n"
    r = subprocess.run([str(code / "bin" / "balance_cli.exe")], input=inp, capture_output=True, text=True, check=True)
    return [line.split() for line in r.stdout.strip().splitlines()]


mismatches = 0
checked = 0
for n in range(5, 13):
    cases = [(n, random_poset(n)) for _ in range(PER_N)]
    out = run_cpp(cases)
    assert len(out) == len(cases)
    for (nn, rel), tok in zip(cases, out):
        total, best, w3, rg, dec, S = py_reference(nn, rel)
        c_total, c_best = int(tok[0]), int(tok[1])
        ok = (c_total == total and F(c_best, c_total) == F(best, total) and int(tok[4]) == w3 and
              int(tok[5]) == rg and int(tok[6]) == dec and [int(x) for x in tok[8:8 + nn]] == S)
        checked += 1
        if not ok:
            mismatches += 1
            if mismatches <= 5:
                print("MISMATCH", nn, rel, tok, (total, best, w3, rg, dec, S))
    print(f"n={n}: {len(cases)} posets compared, mismatches so far {mismatches}", flush=True)
print(f"seed {SEED}: {checked} posets, {mismatches} mismatches")
sys.exit(0 if mismatches == 0 else 1)

