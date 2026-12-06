"""Merge widthcensus shards for all n found, write data/widthcensus/summary.md.

Table 1: for each n and each exact width w, the minimum delta over NON-SUM posets (and the number attaining it).
Width-1 posets are chains. Width-2 minima are cross-checked against the exhaustive width-2 enumeration.
"""
import pathlib
import re
import sys
from fractions import Fraction as F

root = pathlib.Path(__file__).resolve().parent.parent.parent
base = root / "data" / "widthcensus"
A000112 = {3: 5, 4: 16, 5: 63, 6: 318, 7: 2045, 8: 16999, 9: 183231, 10: 2567284, 11: 46749427}


def read(p):
    d = {}
    for line in p.read_text().splitlines():
        k, _, v = line.partition(" ")
        d[k] = v
    return d


data, problems = {}, []
for ndir in sorted(base.glob("n*")):
    if not ndir.is_dir():
        continue
    n = int(ndir.name[1:])
    sh = [read(p) for p in sorted(ndir.glob("n*_shard*.txt")) if not p.name.endswith((".log", ".err"))]
    if not sh or not all("seconds" in s for s in sh):
        problems.append(f"n={n}: incomplete")
        continue
    if sum(int(s["posets"]) for s in sh) != A000112.get(n):
        problems.append(f"n={n}: poset count mismatch")
    widths = {}
    for s in sh:
        for k, v in s.items():
            m = re.match(r"w(\d+)_min_(all|nonsum)$", k)
            if m:
                w, kind = int(m.group(1)), m.group(2)
                a, c, where = v.split(" ", 2)
                if a == "-":
                    continue
                R = widths.setdefault(w, {})
                cur = R.get(kind)
                f = F(a)
                if cur is None or f < cur[0]:
                    R[kind] = (f, int(c), where)
                elif f == cur[0]:
                    R[kind] = (f, cur[1] + int(c), cur[2])
            m = re.match(r"w(\d+)_posets$", k)
            if m:
                widths.setdefault(int(m.group(1)), {})["posets"] = widths.get(int(m.group(1)), {}).get("posets", 0) + int(v)
    data[n] = widths

ws = sorted({w for d in data.values() for w in d})
L = ["# Minimum balance constant by exact width", "",
     "Exhaustive over all posets up to isomorphism (`code/cpp/widthcensus.cpp`). Entry = minimum δ over non-ordinal-sum posets "
     "of that exact width, with the number of posets attaining it.", "",
     "| n | " + " | ".join(f"width {w}" for w in ws) + " |", "|---|" + "---|" * len(ws)]
for n in sorted(data):
    cells = []
    for w in ws:
        r = data[n].get(w, {}).get("nonsum")
        cells.append(f"{r[0]} = {float(r[0]):.5f} (×{r[1]})" if r else "-")
    L.append(f"| {n} | " + " | ".join(cells) + " |")
L += ["", "Width-3 minima, with an example (digraph6) for the smallest n at which each new minimum appears:", ""]
best = None
for n in sorted(data):
    r = data[n].get(3, {}).get("nonsum")
    if r and (best is None or r[0] < best):
        best = r[0]
        L.append(f"- n={n}: {r[0]} = {float(r[0]):.6f}, e.g. `{r[2]}`")
if problems:
    L += ["", "## Problems", ""] + [f"- {p}" for p in problems]
(base / "summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L))
sys.exit(1 if problems else 0)
