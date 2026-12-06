"""Merge BFT-triple lemma test shards and write data/triples/summary.md."""
import pathlib
import re
import sys

root = pathlib.Path(__file__).resolve().parent.parent.parent
base = root / "data" / "triples"
A000112 = {4: 16, 5: 63, 6: 318, 7: 2045, 8: 16999, 9: 183231, 10: 2567284}


def read(p):
    d = {}
    for line in p.read_text().splitlines():
        k, _, v = line.partition(" ")
        d[k] = v
    return d


rows, problems = [], []
totals = {c: 0 for c in "ABCD"}
fails = {}
min_slack = (1e9, "")
for ndir in sorted(base.glob("n*")):
    if not ndir.is_dir():
        continue
    n = int(ndir.name[1:])
    shards = [read(p) for p in sorted(ndir.glob("n*_shard*.txt")) if not p.name.endswith((".log", ".err"))]
    if not shards or not all("seconds" in s for s in shards):
        problems.append(f"n={n}: incomplete")
        continue
    posets = sum(int(s["posets"]) for s in shards)
    if A000112.get(n) != posets:
        problems.append(f"n={n}: poset count {posets} != {A000112.get(n)}")
    per = {c: sum(int(s.get(f"case_{c}_tested", 0)) for s in shards) for c in "ABCD"}
    for c in "ABCD":
        totals[c] += per[c]
    for s in shards:
        for k, v in s.items():
            m = re.match(r"case_([ABCD])_FAIL (.+)", k)
            if m:
                key = (m.group(1), m.group(2))
                fails[key] = fails.get(key, 0) + int(v.split()[0])
            if k == "case_D_min_slack_2.5":
                val, _, where = v.partition(" ")
                if float(val) < min_slack[0]:
                    min_slack = (float(val), where)
    rows.append((n, posets, sum(int(s["triples_tested"]) for s in shards), per, sum(float(s["seconds"]) for s in shards)))

rows.sort(key=lambda r: r[0])  # numeric order; directory names sort as strings
L = ["# BFT-triple lemma tests", "",
     "Every ordered triple (x,y,z) with h(x) ≤ h(y) ≤ h(z) ≤ h(x)+2 that is not a chain, in every poset up to isomorphism, "
     "classified as Case A–D of ACPP section 2 (`code/cpp/triples.cpp`). Statements checked per case are listed in that file.", "",
     "| n | posets | triples | case A | case B | case C | case D | CPU s |", "|---|---|---|---|---|---|---|---|"]
for n, posets, tr, per, secs in rows:
    L.append(f"| {n} | {posets:,} | {tr:,} | {per['A']:,} | {per['B']:,} | {per['C']:,} | {per['D']:,} | {secs:,.0f} |")
L.append(f"| **all** | | {sum(r[2] for r in rows):,} | {totals['A']:,} | {totals['B']:,} | {totals['C']:,} | {totals['D']:,} | |")
L += ["", f"**Failures: {sum(fails.values())}**" + ("" if not fails else " " + str(fails)), "",
      "Checks: A and B: P[f(y)<f(x)] ≥ 1/3. C: max δ > 67/242. D: (2.1) both inequalities, (2.2) both inequalities, "
      "(2.6) R ≥ P[f(x)−f(y)≥2] + P[f(y)−f(z)≥2], and (2.5) max{δ(x,y), δ(y,z)} ≥ C_BFT + R/(5+3√5) with a 1e-15 tolerance.",
      f"Smallest margin in (2.5) over all case-D triples: {min_slack[0]:.6f} (poset {min_slack[1]})."]
if problems:
    L += ["", "## Problems", ""] + [f"- {p}" for p in problems]
(base / "summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L))
sys.exit(1 if fails or problems else 0)
