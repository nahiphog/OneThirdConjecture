"""Merge Track B shards (all n found under data/trackb) and write data/trackb/summary.md.

For each range D (pi(P) = max number of elements incomparable to one element) the table combines all orders n
found, over posets whose incomparability graph is connected (the paper's WLOG):
  min delta, min M, min d_1 (exact fractions), against the ACPP proof constants
  q_2 = (D+1)^(-2(D+1)),  q_3 = (D+1)^(-3(D+1)),  eta_D = q_3/12.
Cumulative columns take the minimum over all ranges <= D, as in Theorem 1.3 (pi(P) <= D).
"""
import pathlib
import re
import sys
from fractions import Fraction as F

root = pathlib.Path(__file__).resolve().parent.parent.parent
base = root / "data" / "trackb"
CBFT = (5 - 5 ** 0.5) / 10


def read(p):
    d = {}
    for line in p.read_text().splitlines():
        k, _, v = line.partition(" ")
        d[k] = v
    return d


per_n = {}
for ndir in sorted(base.glob("n*")):
    if not ndir.is_dir():
        continue
    n = int(ndir.name[1:])
    shards = [read(p) for p in sorted(ndir.glob("n*_shard*.txt")) if not p.name.endswith((".log", ".err"))]
    if shards and all("seconds" in s for s in shards):
        per_n[n] = shards

problems = []
rng = {}  # D -> dict of merged minima
glob = {"viol21": 0, "max21": (0.0, ""), "no_triple": 0, "connected": 0, "disconnected": 0, "posets": 0}
A000112 = {4: 16, 5: 63, 6: 318, 7: 2045, 8: 16999, 9: 183231, 10: 2567284, 11: 46749427}


def fr(s):
    t = s.split()
    return (F(t[0]), int(t[1]), t[2]) if t[0] != "-" else None


for n, shards in sorted(per_n.items()):
    total = sum(int(s["posets"]) for s in shards)
    if A000112.get(n) != total:
        problems.append(f"n={n}: poset count {total} != {A000112.get(n)}")
    glob["posets"] += total
    glob["viol21"] += sum(int(s["lemma21_violations"]) for s in shards)
    glob["no_triple"] += sum(int(s["lemma41_no_triple_found"]) for s in shards)
    glob["connected"] += sum(int(s["incomparability_graph_connected"]) for s in shards)
    glob["disconnected"] += sum(int(s["incomparability_graph_disconnected"]) for s in shards)
    for s in shards:
        v, w = s["lemma21_max_P"].split(" ", 1)
        if float(v) > glob["max21"][0]:
            glob["max21"] = (float(v), w)
        for k, val in s.items():
            m = re.match(r"range_(\d+)_(min_delta|min_M|min_d1)$", k)
            if m:
                D, what = int(m.group(1)), m.group(2)
                x = fr(val)
                R = rng.setdefault(D, {})
                if x and (what not in R or x[0] < R[what][0]):
                    R[what] = (x[0], x[2], n)
            m = re.match(r"range_(\d+)_min_slack41$", k)
            if m:
                D = int(m.group(1))
                R = rng.setdefault(D, {})
                sv, sw = float(val.split()[0]), val.split(" ", 1)[1]
                if "slack" not in R or sv < R["slack"][0]:
                    R["slack"] = (sv, sw, n)
            m = re.match(r"range_(\d+)_ineq41_fail$", k)
            if m:
                D = int(m.group(1))
                R = rng.setdefault(D, {})
                R["fail41"] = R.get("fail41", 0) + int(val)
            m = re.match(r"range_(\d+)_posets$", k)
            if m:
                D = int(m.group(1))
                R = rng.setdefault(D, {})
                R["count"] = R.get("count", 0) + int(val)

L = ["# Track B: displacement and balance versus the ACPP small-range constants", "",
     f"Orders covered: {sorted(per_n)}. Posets with connected incomparability graph, grouped by range D = pi(P).", "",
     "**Reading guide.** ACPP's Theorem 1.3 states delta(P) > C_BFT + eta_D for pi(P) <= D. Its proof is by contradiction: "
     "the structural lemmas (3.2, 4.2) assume delta(P) <= C_BFT + eta_D, which no real poset satisfies. So the columns below "
     "compare the *observed* quantities with the *proof's lower bounds*; they do not test the conditional lemmas.", "",
     f"C_BFT = {CBFT:.6f}.", "",
     "| D | q_2 = (D+1)^-2(D+1) | min d_1 (range = D) | min M (range = D) | q_3/12 = eta_D | min delta (range = D) | delta - C_BFT | (delta - C_BFT)/eta_D |",
     "|---|---|---|---|---|---|---|---|"]
cum = {}
best = {"min_delta": None, "min_M": None, "min_d1": None}
for D in sorted(rng):
    R = rng[D]
    q2 = float(D + 1) ** (-2 * (D + 1))
    eta = float(D + 1) ** (-3 * (D + 1)) / 12
    d1, M, dl = R.get("min_d1"), R.get("min_M"), R.get("min_delta")
    if not (d1 and M and dl):
        continue
    gap = float(dl[0]) - CBFT
    L.append(f"| {D} | {q2:.3g} | {d1[0]} = {float(d1[0]):.4f} | {M[0]} = {float(M[0]):.4f} | {eta:.3g} | "
             f"{dl[0]} = {float(dl[0]):.6f} | {gap:.4f} | {gap / eta:.3g} |")
L += ["", "Cumulative minima over all ranges <= D (this is the form in Theorem 1.3):", "",
      "| D | min d_1 over pi <= D | min M over pi <= D | min delta over pi <= D |", "|---|---|---|---|"]
cd1 = cM = cdl = None
for D in sorted(rng):
    R = rng[D]
    for key, cur in (("min_d1", cd1), ("min_M", cM), ("min_delta", cdl)):
        if key in R and (cur is None or R[key][0] < cur[0]):
            if key == "min_d1": cd1 = R[key]
            elif key == "min_M": cM = R[key]
            else: cdl = R[key]
    if cd1 and cM and cdl:
        L.append(f"| {D} | {cd1[0]} = {float(cd1[0]):.4f} | {cM[0]} = {float(cM[0]):.4f} | {cdl[0]} = {float(cdl[0]):.6f} |")
L += ["", "## Unconditional lemmas", "",
      f"- Lemma 2.1 (h(x) <= h(y) implies P[f(y)<f(x)] <= 1 - 1/e = {1 - 2.718281828 ** -1:.6f}): violations = {glob['viol21']}; "
      f"largest value seen = {glob['max21'][0]:.6f} ({glob['max21'][1]}).",
      f"- Lemma 4.1 (a BFT triple at the maximal displacement exists when the incomparability graph is connected): "
      f"cases with no such triple = {glob['no_triple']} out of {glob['connected']} connected posets "
      f"({glob['disconnected']} disconnected posets are excluded by the lemma's hypothesis).", "",
      "## Diagnostic only: inequality (4.1) without its hypothesis", "",
      "Lemma 4.2 proves max{delta(x,y), delta(y,z)} >= C_BFT + M/6 for the Lemma 4.1 triple *only if* delta(P) <= C_BFT + eta_D. "
      "The table shows how the right side compares with the observed left side anyway.", "",
      "| D | posets | where (4.1) fails | smallest (left - right) |", "|---|---|---|---|"]
for D in sorted(rng):
    R = rng[D]
    if "slack" in R:
        L.append(f"| {D} | {R.get('count', 0)} | {R.get('fail41', 0)} | {R['slack'][0]:+.6f} (n={R['slack'][2]}) |")
if problems:
    L += ["", "## Problems", ""] + [f"- {p}" for p in problems]
out = base / "summary.md"
out.write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L))
sys.exit(1 if problems or glob["viol21"] or glob["no_triple"] else 0)
