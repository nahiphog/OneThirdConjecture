"""Per-poset cross-check of my C++ engine against Gupta's poset atlas (arXiv:2607.23926, data/poset-atlas-n<n>-v1.jsonl).

For every poset with n = 3..7 elements (2,445 records) compare, between his stored values and mine computed from his
Hasse diagram: e(P); the balance constant as an exact fraction; width >= 3; and ordinal-indecomposability.
His records come from code I did not write; mine from code he did not write.
usage: python atlas_crosscheck.py
"""
import json
import pathlib
import subprocess
import sys
from fractions import Fraction as F

root = pathlib.Path(__file__).resolve().parent.parent.parent
atlas = root / "raw" / "gupta_repo"
cli = root / "code" / "bin" / "balance_cli.exe"


def arcs(d6):
    n = ord(d6[1]) - 63
    bits = []
    for ch in d6[2:]:
        v = ord(ch) - 63
        bits += [(v >> (5 - i)) & 1 for i in range(6)]
    return n, [(i, j) for i in range(n) for j in range(n) if bits[i * n + j]]


rows, lines_out = [], []
for n in range(3, 8):
    for line in (atlas / f"poset-atlas-n{n}-v1.jsonl").read_text(encoding="utf-8").splitlines():
        rows.append(json.loads(line))
inp = []
for r in rows:
    n, rel = arcs(r["encodings"]["hasse_digraph6"])
    inp.append(f"{n} {len(rel)} " + " ".join(f"{a} {b}" for a, b in rel))
out = subprocess.run([str(cli)], input="\n".join(inp) + "\n", capture_output=True, text=True, check=True).stdout.strip().splitlines()
assert len(out) == len(rows)

bad = {"e(P)": 0, "balance": 0, "width>=3": 0, "indecomposable": 0}
compared = 0
by_n = {}
examples = []
for r, line in zip(rows, out):
    t = line.split()
    e, best, w3, dec = int(t[0]), int(t[1]), int(t[4]), int(t[6])
    n = r["order"]
    his_bal = r["balance"]
    st = r["structure"]
    compared += 1
    by_n[n] = by_n.get(n, 0) + 1
    ok_e = e == r["linear_extensions"]
    if his_bal is None:  # chain: no incomparable pair, his balance is null; mine must report 'no pair' (index -1)
        chains_checked = globals().get('chains_checked', 0) + 1; globals()['chains_checked'] = chains_checked
        ok_b = t[2] == '-1'
    else:
        ok_b = F(best, e) == F(his_bal['numerator'], his_bal['denominator'])
    ok_w = bool(w3) == (st["width"] >= 3)
    ok_i = (dec == 0) == bool(st["ordinal_indecomposable"])
    for k, ok in (("e(P)", ok_e), ("balance", ok_b), ("width>=3", ok_w), ("indecomposable", ok_i)):
        if not ok:
            bad[k] += 1
            if len(examples) < 5:
                examples.append((k, r["poset_id"], line, his_bal, r["linear_extensions"]))
msg = [f"compared {compared} posets (orders 3..7: {by_n}); chains with null balance on his side: {globals().get('chains_checked', 0)}"]
for k, v in bad.items():
    msg.append(f"  {k}: {v} mismatches")
msg.append("RESULT: " + ("ALL FOUR QUANTITIES IDENTICAL FOR EVERY POSET" if not any(bad.values()) else "MISMATCHES, see examples"))
for ex in examples:
    msg.append(f"  example {ex}")
(root / "raw" / "atlas_crosscheck_output.txt").write_text("\n".join(msg) + "\n")
print("\n".join(msg))
sys.exit(1 if any(bad.values()) else 0)
