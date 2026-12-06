"""Merge census shards for one n, check them against published values, write a Markdown summary.

usage: python aggregate_census.py n shard_dir [out_md]

Checks (each reported PASS/FAIL, never silently skipped):
  * number of posets equals OEIS A000112 and equals the generator's own count
  * no poset has delta < 1/3
  * every poset with delta = 1/3 is an ordinal sum of 1- and 3-element posets
  * number of classes at 1/3 equals Gupta's sequence a(n)-1 (a(n)=a(n-1)+a(n-3))
  * minimum over non-ordinal-sums equals Gupta's Table 1 (orders 7-14)
  * least delta above 1/3 equals min of non-sum minima over orders <= n (an ordinal sum inherits the
    larger component delta, so this is derived, not read from a paper)
"""
import pathlib
import re
import sys
from fractions import Fraction as F

A000112 = {3: 5, 4: 16, 5: 63, 6: 318, 7: 2045, 8: 16999, 9: 183231, 10: 2567284, 11: 46749427,
           12: 1104891746, 13: 33823827452, 14: 1338193159771}
CLASSES_AT_THIRD = {3: 1, 4: 2, 5: 3, 6: 5, 7: 8, 8: 12, 9: 18, 10: 27, 11: 40, 12: 59, 13: 87, 14: 128}
# Non-sum minima: n=3..6 from my own exhaustive Python run (verification.md); n>=7 Gupta Table 1.
NONSUM_MIN = {3: F(1, 3), 4: F(2, 5), 5: F(4, 11), 6: F(5, 14), 7: F(14, 39), 8: F(16, 45), 9: F(6, 17),
              10: F(37, 106), 11: F(20, 57), 12: F(97, 277), 13: F(157, 448), 14: F(254, 725)}


def read_shard(path):
    d = {"FLAG": [], "LOW": []}
    for line in pathlib.Path(path).read_text().splitlines():
        k, _, v = line.partition(" ")
        if k in ("FLAG", "LOW"):
            d[k].append(v)
        else:
            d[k] = v
    return d


def parse_min(s):
    a, c = s.split()
    return (F(a), int(c)) if a != "-" else (None, 0)


def merge_min(items):
    best, cnt = None, 0
    for f, c in items:
        if f is None:
            continue
        if best is None or f < best:
            best, cnt = f, c
        elif f == best:
            cnt += c
    return best, cnt


def main():
    n = int(sys.argv[1])
    sdir = pathlib.Path(sys.argv[2])
    files = sorted(p for p in sdir.glob(f"n{n}_shard*.txt") if not p.name.endswith(".gen.err"))
    shards = [read_shard(p) for p in files]
    if not shards:
        sys.exit("no shard files found")
    nsh = {int(s["shard"].split("/")[1]) for s in shards}
    idx = sorted(int(s["shard"].split("/")[0]) for s in shards)
    complete = len(nsh) == 1 and idx == list(range(nsh.pop()))
    tot = lambda k: sum(int(s[k]) for s in shards)
    posets = tot("posets")
    gen_counts = 0
    for p in files:
        m = re.search(r">Z (\d+) posets written", pathlib.Path(str(p) + ".gen.err").read_text())
        gen_counts += int(m.group(1)) if m else 0
    mm = lambda k: merge_min([parse_min(s[k]) for s in shards])
    min_delta, min_delta_n = mm("min_delta")
    least_above, least_above_n = mm("least_above_one_third")
    min_nonsum, min_nonsum_n = mm("min_nonsum")
    min_w3, min_w3_n = mm("min_width_ge_3")
    ranges = {}
    for s in shards:
        for k, v in s.items():
            if k.startswith("range_"):
                ranges.setdefault(int(k[6:]), []).append(parse_min(v))
    by_range = {r: merge_min(v) for r, v in sorted(ranges.items())}
    at_third = tot("at_one_third")
    flags = [x for s in shards for x in s["FLAG"]]
    low = [x for s in shards for x in s["LOW"]]
    capped = any(s["low_nonsum_capped"] == "yes" for s in shards)
    secs = sum(float(s["seconds"]) for s in shards)

    checks = []

    def chk(name, ok, detail=""):
        checks.append((name, ok, detail))

    chk("all shards present", complete, f"{len(shards)} shard files")
    chk("poset count = A000112", n in A000112 and posets == A000112[n], f"{posets} vs {A000112.get(n)}")
    chk("poset count = generator's own count", posets == gen_counts, f"{posets} vs {gen_counts}")
    chk("no poset with delta < 1/3", tot("below_one_third") == 0, str(tot("below_one_third")))
    chk("every delta = 1/3 poset is an S/T ordinal sum", tot("at_one_third_not_S_T_sum") == 0,
        str(tot("at_one_third_not_S_T_sum")))
    chk("min delta = 1/3", min_delta == F(1, 3), str(min_delta))
    chk("classes at 1/3 = a(n)-1", at_third == CLASSES_AT_THIRD.get(n), f"{at_third} vs {CLASSES_AT_THIRD.get(n)}")
    chk("min over non-sums = published", min_nonsum == NONSUM_MIN.get(n), f"{min_nonsum} vs {NONSUM_MIN.get(n)}")
    above = [v for m, v in NONSUM_MIN.items() if m <= n and v > F(1, 3)]
    chk("least delta above 1/3 = derived", least_above == min(above), f"{least_above} vs {min(above)}")
    ok_all = all(c[1] for c in checks)

    out = pathlib.Path(sys.argv[3]) if len(sys.argv) > 3 else sdir / f"summary_n{n}.md"
    L = []
    L.append(f"# Census summary, n = {n}\n")
    L.append(f"Shards: {len(shards)}. Total CPU time {secs:.0f} s. Result: **{'ALL CHECKS PASS' if ok_all else 'CHECK FAILURES'}**\n")
    L.append("| Check | Result | Detail |\n|---|---|---|")
    for name, ok, d in checks:
        L.append(f"| {name} | {'PASS' if ok else '**FAIL**'} | {d} |")
    L.append("\n| Quantity | Value | Posets attaining it |\n|---|---|---|")
    L.append(f"| posets (incl. 1 chain) | {posets} | |")
    L.append(f"| min delta | {min_delta} | {min_delta_n} |")
    L.append(f"| classes at exactly 1/3 | {at_third} | |")
    L.append(f"| least delta above 1/3 | {least_above} = {float(least_above):.6f} | {least_above_n} |")
    L.append(f"| min over non-ordinal-sums | {min_nonsum} = {float(min_nonsum):.6f} | {min_nonsum_n} |")
    L.append(f"| min over width >= 3 (all posets, ordinal sums included) | {min_w3} = {float(min_w3):.6f} | {min_w3_n} |")
    L.append(f"| non-sum posets | {tot('nonsums')} | |")
    L.append(f"| posets of width >= 3 | {tot('width_ge_3')} | |")
    L.append("\nMinimum delta by range pi(P) = max number of elements incomparable to one element:\n")
    L.append("| pi(P) | min delta | decimal | posets attaining |\n|---|---|---|---|")
    for r, (f, c) in by_range.items():
        L.append(f"| {r} | {f} | {float(f):.6f} | {c} |")
    L.append(f"\nNon-sum posets with delta < 9/25 stored: {len(low)}{' (CAPPED, list incomplete)' if capped else ''}.")
    if flags:
        L.append("\n## FLAGS (must be investigated)\n")
        L += [f"- `{x}`" for x in flags[:50]]
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    low_path = out.with_name(f"low_nonsum_n{n}.txt")
    low_path.write_text("\n".join(sorted(low, key=lambda s: F(s.split()[-1]))) + "\n")
    print("\n".join(L))
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()

