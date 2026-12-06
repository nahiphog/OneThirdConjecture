"""Exhaustive (or size-capped) search over broken-rung ladders for one n, streamed in chunks.

usage: python ladder_exhaustive.py n [max_broken]
Ladder definition as in ladder_compare.py. Writes data/ladder/n<N>.txt. If max_broken is given, only broken sets of at
most that size are searched and the file says so. Ordinal sums are excluded.
"""
import itertools
import pathlib
import subprocess
import sys
import time
from fractions import Fraction as F

root = pathlib.Path(__file__).resolve().parent.parent.parent
cli = root / "code" / "bin" / "balance_cli.exe"
n = int(sys.argv[1])
cap = int(sys.argv[2]) if len(sys.argv) > 2 else None
out = root / "data" / "ladder"
out.mkdir(parents=True, exist_ok=True)
rungs = n - 3
sizes = range(0, (rungs if cap is None else min(cap, rungs)) + 1)


def gen():
    for size in sizes:
        yield from itertools.combinations(range(rungs), size)


def lines_for(br):
    s = set(br)
    rel = [(i, i + 2) for i in range(n - 2)] + [(i, i + 3) for i in range(rungs) if i not in s]
    return f"{n} {len(rel)} " + " ".join(f"{a} {b}" for a, b in rel)


t0 = time.time()
best, arg, total, nonsum = None, [], 0, 0
top = {}  # value -> first broken set, for the 40 lowest distinct values
it = gen()
while True:
    chunk = list(itertools.islice(it, 40000))
    if not chunk:
        break
    inp = "\n".join(lines_for(b) for b in chunk) + "\n"
    res = subprocess.run([str(cli)], input=inp, capture_output=True, text=True, check=True).stdout.strip().splitlines()
    assert len(res) == len(chunk)
    for br, line in zip(chunk, res):
        t = line.split()
        total += 1
        if int(t[6]):  # nontrivial ordinal sum
            continue
        nonsum += 1
        d = F(int(t[1]), int(t[0]))
        if d not in top and (len(top) < 40 or d < max(top)):
            top[d] = br
            if len(top) > 40:
                del top[max(top)]
        if best is None or d < best:
            best, arg = d, [br]
        elif d == best:
            arg.append(br)
lines = [f"n {n}", f"search {'exhaustive over all 2^%d broken sets' % rungs if cap is None else 'RESTRICTED to at most %d broken rungs' % cap}",
         f"ladders_examined {total}", f"ladders_not_ordinal_sums {nonsum}", f"min_delta {best} {float(best):.9f}",
         f"attained_by {len(arg)} broken sets: " + "; ".join("{" + ",".join(map(str, a)) + "}" for a in arg[:10]),
         f"seconds {time.time() - t0:.0f}"]
name = f"n{n}.txt" if cap is None else f"n{n}_capped{cap}.txt"
lines.append("lowest_distinct_values (value; first broken set):")
for v in sorted(top)[:25]:
    lines.append(f"  {v} = {float(v):.9f}; {{" + ",".join(map(str, top[v])) + "}")
(out / name).write_text("\n".join(lines) + "\n")
print("\n".join(lines))
