"""Reproducibility check: rerun the census for given n with the current binaries, in parallel, and compare every shard
file with the stored one. All lines must be identical except the timing line ('seconds').

usage: python rerun_check.py n [shards]
"""
import concurrent.futures as cf
import pathlib
import subprocess
import sys

root = pathlib.Path(__file__).resolve().parent.parent.parent
n = int(sys.argv[1])
shards = int(sys.argv[2]) if len(sys.argv) > 2 else 8
exe, gen = root / "code" / "bin" / "census.exe", root / "code" / "bin" / "genposetg.exe"
old = root / "data" / "census" / f"n{n}"
new = root / "data" / "census" / "rerun" / f"n{n}"
new.mkdir(parents=True, exist_ok=True)


def run(k):
    out = new / f"n{n}_shard{k}.txt"
    subprocess.run([str(exe), str(n), str(k), str(shards), str(out), str(gen)], check=True, capture_output=True)
    a = [l for l in (old / out.name).read_text().splitlines() if not l.startswith("seconds ")]
    b = [l for l in out.read_text().splitlines() if not l.startswith("seconds ")]
    return k, a == b


with cf.ThreadPoolExecutor(max_workers=8) as ex:
    results = list(ex.map(run, range(shards)))
bad = [k for k, ok in results if not ok]
print(f"n={n}: {shards - len(bad)}/{shards} shards identical to the stored results" + (f"; DIFFERENT: {bad}" if bad else ""))
sys.exit(1 if bad else 0)
