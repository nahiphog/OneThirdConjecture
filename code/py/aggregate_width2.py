"""Merge width-2 enumeration shards and write data/width2/summary.md.

Single-shard files are named n<N>_shard0.txt (n <= 14); sharded runs are n<N>_s<k>of<K>.txt.
For each n the table gives the exact minimum balance constant over non-ordinal-sum posets of width <= 2,
and the poset parametrisation (p = |A|, q = |B|, l, u) that attains it.
"""
import pathlib
import re
import sys
from fractions import Fraction as F

root = pathlib.Path(__file__).resolve().parent.parent.parent
d = root / "data" / "width2"
BETA = (5864893 + 27 * 57 ** 0.5) / 16812976  # Sah's limit constant 0.348843...
GLOBAL_MIN_NONSUM = {6: F(5, 14), 7: F(14, 39), 8: F(16, 45), 9: F(6, 17), 10: F(37, 106), 11: F(20, 57),
                     12: F(97, 277), 13: F(157, 448), 14: F(254, 725)}  # census / Gupta Table 1

groups = {}
for p in sorted(d.glob("n*.txt")):
    if p.name.endswith((".log", ".err")) or "queue" in p.name:
        continue
    m = re.match(r"n(\d+)_(shard0|s\d+of\d+)\.txt", p.name)
    if m:
        groups.setdefault(int(m.group(1)), []).append(p)


def read(p):
    r = {}
    for line in p.read_text().splitlines():
        k, _, v = line.partition(" ")
        r[k] = v
    return r


rows = []
problems = []
for n in sorted(groups):
    shards = [read(p) for p in groups[n]]
    if not all("seconds" in s for s in shards):
        problems.append(f"n={n}: incomplete shard file")
        continue
    kcount = {int(s["shard"].split("/")[1]) for s in shards}
    if len(kcount) != 1 or len(shards) != next(iter(kcount)):
        problems.append(f"n={n}: expected {kcount} shards, found {len(shards)}")
        continue
    total = {int(s["parametrisations_total"]) for s in shards}
    evaluated = sum(int(s["evaluated"]) for s in shards)
    if len(total) != 1 or next(iter(total)) != evaluated:
        problems.append(f"n={n}: evaluated {evaluated} != total {total}")
    below = sum(int(s["below_one_third"]) for s in shards)
    bad = sum(int(s["at_one_third_not_S_T_sum"]) for s in shards)
    best, where, cnt = None, "", 0
    for s in shards:
        parts = s["min_nonsum"].split(" ", 2)
        if parts[0] == "-":
            continue
        f = F(parts[0])
        if best is None or f < best:
            best, cnt, where = f, int(parts[1]), parts[2]
        elif f == best:
            cnt += int(parts[1])
    secs = sum(float(s["seconds"]) for s in shards)
    rows.append((n, evaluated, below, bad, best, cnt, where, secs))

L = ["# Exhaustive width-2 results", "",
     "Every poset of width at most 2 on n elements, as two chains with cross relations (`code/cpp/width2.cpp`).",
     "Isomorphic posets can be counted more than once among the parametrisations, which does not affect minima.", "",
     "| n | parametrisations | below 1/3 | δ=1/3 but not S/T sum | min δ over non-sums | decimal | attained by | CPU s |",
     "|---|---|---|---|---|---|---|---|"]
for n, ev, below, bad, best, cnt, where, secs in rows:
    note = ""
    if n in GLOBAL_MIN_NONSUM:
        g = GLOBAL_MIN_NONSUM[n]
        note = " (= global census minimum)" if best == g else (f" (global minimum is {g}, from width 3)" if best > g else " **BELOW GLOBAL MINIMUM**")
    L.append(f"| {n} | {ev} | {below} | {bad} | {best}{note} | {float(best):.6f} | {where} | {secs:.0f} |")
L += ["", f"Sah's limit constant for his width-2 family T_n is β = {BETA:.6f}."]
if problems:
    L += ["", "## Problems", ""] + [f"- {p}" for p in problems]
(d / "summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L))
sys.exit(1 if problems or any(r[2] or r[3] for r in rows) else 0)
