"""Write data/census/overview.md: one row per n for n = 3..12, from the shard files."""
import pathlib
import sys
from fractions import Fraction as F

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from aggregate_census import CLASSES_AT_THIRD, NONSUM_MIN, A000112, merge_min, parse_min, read_shard  # noqa: E402

root = pathlib.Path(__file__).resolve().parent.parent.parent
cdir = root / "data" / "census"
rows = []
for n in range(3, 13):
    if n <= 8:
        files = [cdir / "golden" / f"n{n}.txt"]
    else:
        files = sorted(p for p in (cdir / f"n{n}").glob(f"n{n}_shard*.txt") if not p.name.endswith((".log", ".err")))
    if not files or not all(f.exists() for f in files):
        continue
    sh = [read_shard(f) for f in files]
    posets = sum(int(s["posets"]) for s in sh)
    at_third = sum(int(s["at_one_third"]) for s in sh)
    bad = sum(int(s["at_one_third_not_S_T_sum"]) for s in sh)
    below = sum(int(s["below_one_third"]) for s in sh)
    mn, _ = merge_min([parse_min(s["min_nonsum"]) for s in sh])
    la, _ = merge_min([parse_min(s["least_above_one_third"]) for s in sh])
    w3, _ = merge_min([parse_min(s["min_width_ge_3"]) for s in sh])
    cpu = sum(float(s["seconds"]) for s in sh)
    ok = posets == A000112[n] and below == 0 and bad == 0 and at_third == CLASSES_AT_THIRD[n] and mn == NONSUM_MIN[n]
    rows.append((n, posets, at_third, mn, la, w3, cpu, ok))

L = ["# Census overview, n = 3 to 12", "",
     "Every poset up to isomorphism (nauty `genposetg`), exact balance constant for each (`code/cpp/census.cpp`).", "",
     "| n | posets | classes with δ = 1/3 | min δ over non-sums | least δ above 1/3 | min δ over width ≥ 3 (ordinal sums included) | CPU s | all checks |",
     "|---|---|---|---|---|---|---|---|"]
for n, posets, at3, mn, la, w3, cpu, ok in rows:
    L.append(f"| {n} | {posets:,} | {at3} | {mn} = {float(mn):.6f} | {la} = {float(la):.6f} | {w3} = {float(w3):.6f} | "
             f"{cpu:,.0f} | {'pass' if ok else '**FAIL**'} |")
L += ["", "“all checks” = poset count equals A000112; nothing below 1/3; every δ = 1/3 poset is an ordinal sum of 1- and "
      "3-element posets; the number of classes at 1/3 and the non-sum minimum equal the published values "
      "(Gupta, arXiv:2607.23926, Table 1 and the sequence a(n)−1; n = 3..6 from my own earlier exhaustive run)."]
out = cdir / "overview.md"
out.write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L))

