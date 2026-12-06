"""Acceptance test for the annealer: it must rediscover the exact non-sum minima for n = 7..14.

Published/exhaustive minima over non-ordinal-sums (own census for n <= 12; Gupta's Table 1 for 13, 14):
the annealer must reach each of them (hit rate reported), and must NEVER report anything lower
(that would mean a bug, since these are proven minima for those n by exhaustive enumeration).

usage: python anneal_validate.py [width] [seeds] [steps] [restarts]
"""
import concurrent.futures as cf
import pathlib
import subprocess
import sys
from fractions import Fraction as F

root = pathlib.Path(__file__).resolve().parent.parent.parent
exe = root / "code" / "bin" / "anneal.exe"
outdir = root / "data" / "anneal" / "validate"
outdir.mkdir(parents=True, exist_ok=True)
W = int(sys.argv[1]) if len(sys.argv) > 1 else 3
SEEDS = int(sys.argv[2]) if len(sys.argv) > 2 else 8
STEPS = int(sys.argv[3]) if len(sys.argv) > 3 else 100000
RESTARTS = int(sys.argv[4]) if len(sys.argv) > 4 else 4
EXPECT = {7: F(14, 39), 8: F(16, 45), 9: F(6, 17), 10: F(37, 106), 11: F(20, 57), 12: F(97, 277),
          13: F(157, 448), 14: F(254, 725)}


def run(n, seed):
    out = outdir / f"w{W}_n{n}_seed{seed}.txt"
    subprocess.run([str(exe), str(n), str(W), str(seed), str(STEPS), str(RESTARTS), str(out)], check=True,
                   capture_output=True)
    d = {}
    for line in out.read_text().splitlines():
        k, _, v = line.partition(" ")
        d[k] = v
    return n, seed, F(d["best"]), d["best_poset"]


jobs = [(n, s) for n in EXPECT for s in range(1, SEEDS + 1)]
res = {}
with cf.ThreadPoolExecutor(max_workers=4) as ex:
    for n, seed, best, desc in ex.map(lambda a: run(*a), jobs):
        res.setdefault(n, []).append((seed, best, desc))

print(f"| n | expected | seeds reaching it | best found | worst seed | any below expected? |")
print("|---|---|---|---|---|---|")
bug = False
for n, e in EXPECT.items():
    vals = [b for _, b, _ in res[n]]
    hits = sum(1 for b in vals if b == e)
    below = [b for b in vals if b < e]
    bug |= bool(below)
    print(f"| {n} | {e} = {float(e):.6f} | {hits}/{len(vals)} | {min(vals)} | {max(vals)} | "
          f"{'**YES (bug?)**: ' + str(min(below)) if below else 'no'} |")
print()
print("ACCEPTANCE:", "FAIL (value below a proven minimum)" if bug else "no value below any proven minimum")
all_hit = all(any(b == EXPECT[n] for _, b, _ in res[n]) for n in EXPECT)
print("every expected minimum rediscovered by at least one seed:", all_hit)
sys.exit(1 if bug or not all_hit else 0)
