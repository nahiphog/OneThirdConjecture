"""Best value per n over all width caps and seeds, from the annealing batches. Writes data/anneal/best_by_n.md.

A cell with a cap of w searches a set that contains every smaller cap, so the best over caps is the valid upper
bound for the true minimum over non-sums of width <= max cap. Cells where a larger cap did worse than a smaller cap
are search failures and are flagged, not hidden.
"""
import pathlib
import re
from fractions import Fraction as F

root = pathlib.Path(__file__).resolve().parent.parent.parent
bdir = root / "data" / "anneal" / "batch"
BETA = (5864893 + 27 * 57 ** 0.5) / 16812976
cells = {}
for p in bdir.glob("n*_w*_s*.txt"):
    m = re.match(r"n(\d+)_w(\d)_s(\d+)\.txt", p.name)
    if not m or "seconds" not in p.read_text():
        continue
    n, w, s = int(m.group(1)), int(m.group(2)), int(m.group(3))
    d = dict(line.partition(" ")[::2] for line in p.read_text().splitlines())
    cells.setdefault((n, w), []).append((F(d["best"]), d["best_poset"], s))

exact2 = {}
sp = root / "data" / "width2" / "summary.md"
for line in sp.read_text(encoding="utf-8").splitlines():
    m = re.match(r"\| (\d+) \| \d+ \| \d+ \| \d+ \| (\d+/\d+)", line)
    if m:
        exact2[int(m.group(1))] = F(m.group(2))

ns = sorted({n for n, _ in cells})
L = ["# Annealing: best value per n over all width caps", "",
     "Each value is an exact balance constant of an explicit non-ordinal-sum poset (an upper bound on the minimum, not a proof). "
     f"Sah's limit constant β = {BETA:.6f}; his width-2 family T_n has δ → β, and he reports numerical evidence that β may be optimal.", "",
     "| n | best δ found | decimal | minus β | cap that found it | exact width-2 minimum | cells where a larger cap did worse than a smaller one |",
     "|---|---|---|---|---|---|---|"]
worst_flags = 0
for n in ns:
    per_cap = {w: min(v[0] for v in cells[(n, w)]) for (nn, w) in cells if nn == n}
    best = min(per_cap.values())
    caps = [w for w, v in per_cap.items() if v == best]
    flags = [f"w≤{w2}>{w1 and ''}w≤{w1}" for w1 in sorted(per_cap) for w2 in sorted(per_cap) if w2 > w1 and per_cap[w2] > per_cap[w1]]
    flags = sorted({f"cap {w2} worse than cap {w1}" for w1 in per_cap for w2 in per_cap if w2 > w1 and per_cap[w2] > per_cap[w1]})
    worst_flags += bool(flags)
    L.append(f"| {n} | {best} | {float(best):.6f} | {float(best) - BETA:+.6f} | {','.join(map(str, sorted(caps)))} | "
             f"{exact2.get(n, '-')} | {'; '.join(flags) if flags else 'none'} |")
below = [n for n in ns if min(v[0] for (nn, w) in cells if nn == n for v in cells[(nn, w)]) < F(1, 3)]
L += ["", f"Values below 1/3 found: {len(below)}. Values below β = {BETA:.6f}: "
      f"{sum(1 for n in ns if float(min(v[0] for (nn, w) in cells if nn == n for v in cells[(nn, w)])) < BETA)}.",
      f"n values where some larger cap did worse than a smaller cap (search failure on that cell): {worst_flags} of {len(ns)}."]
(root / "data" / "anneal" / "best_by_n.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L))
