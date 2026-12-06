"""Track C batch: simulated annealing over posets of width <= w for a range of n, many seeds.

usage: python anneal_batch.py n_lo n_hi "2,3,4" seeds steps restarts workers

Writes data/anneal/batch/*.txt and data/anneal/summary.md. A value is only ever an UPPER bound on the true minimum
for that (n, width cap): annealing finds posets, it cannot prove none is lower. Where the exhaustive width-2 result
(data/width2/summary.md) exists, the width-2 rows are compared with it, which tests the annealer itself.
"""
import concurrent.futures as cf
import pathlib
import re
import subprocess
import sys
from fractions import Fraction as F

root = pathlib.Path(__file__).resolve().parent.parent.parent
exe = root / "code" / "bin" / "anneal.exe"
bdir = root / "data" / "anneal" / "batch"
bdir.mkdir(parents=True, exist_ok=True)
n_lo, n_hi = int(sys.argv[1]), int(sys.argv[2])
widths = [int(x) for x in sys.argv[3].split(",")]
SEEDS, STEPS, RESTARTS, WORKERS = (int(x) for x in sys.argv[4:8])
BETA = (5864893 + 27 * 57 ** 0.5) / 16812976


def run(n, w, seed):
    out = bdir / f"n{n}_w{w}_s{seed}.txt"
    if not out.exists() or "seconds" not in out.read_text():
        subprocess.run([str(exe), str(n), str(w), str(seed), str(STEPS), str(RESTARTS), str(out)], check=True,
                       capture_output=True)
    d = {}
    for line in out.read_text().splitlines():
        k, _, v = line.partition(" ")
        d[k] = v
    return n, w, seed, F(d["best"]), d["best_poset"]


jobs = [(n, w, s) for n in range(n_lo, n_hi + 1) for w in widths for s in range(1, SEEDS + 1)]
res = {}
with cf.ThreadPoolExecutor(max_workers=WORKERS) as ex:
    for n, w, seed, best, desc in ex.map(lambda a: run(*a), jobs):
        res.setdefault((n, w), []).append((seed, best, desc))

# exact width-2 minima, if available
exact2 = {}
sp = root / "data" / "width2" / "summary.md"
if sp.exists():
    for line in sp.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\| (\d+) \| \d+ \| \d+ \| \d+ \| (\d+/\d+)", line)
        if m:
            exact2[int(m.group(1))] = F(m.group(2))

L = ["# Track C: annealing results", "",
     f"Seeds per cell: {SEEDS}; steps {STEPS}, restarts {RESTARTS}. Each entry is the best exact balance constant found over "
     "non-ordinal-sum posets of width at most the cap. These are upper bounds on the true minimum, not certified minima.", "",
     "| n | " + " | ".join(f"width ≤ {w}: best (seeds agreeing)" for w in widths) + " | exact width-2 minimum | any cell below it? |",
     "|---|" + "---|" * (len(widths) + 2)]
for n in range(n_lo, n_hi + 1):
    cells, below = [], []
    for w in widths:
        vals = [b for _, b, _ in res[(n, w)]]
        b = min(vals)
        cells.append(f"{b} = {float(b):.6f} ({sum(1 for v in vals if v == b)}/{len(vals)})")
        if n in exact2 and b < exact2[n]:
            below.append(f"w{w}: {b}")
    ex = exact2.get(n)
    # the width-2 cell must equal the exact value, otherwise the annealer failed to find it
    note = ""
    if ex is not None and 2 in widths:
        b2 = min(b for _, b, _ in res[(n, 2)])
        note = " (annealer matches)" if b2 == ex else f" (**annealer width-2 {b2} != exact**)"
    L.append(f"| {n} | " + " | ".join(cells) + f" | {ex if ex else '-'}{note if ex else ''} | {', '.join(below) if below else 'no'} |")
L += ["", f"Sah's limit constant β = {BETA:.6f}."]
out = root / "data" / "anneal" / f"summary_n{n_lo}-{n_hi}.md"
out.write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L))
