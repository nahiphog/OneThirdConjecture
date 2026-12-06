"""Reproducibility check on a sample of shards: rerun chosen shards of an existing census with the CURRENT binaries
and compare each output file line by line with the stored one (timing line excluded).

usage: python rerun_sample.py n total_shards shard_list     e.g.  python rerun_sample.py 12 64 0,9,18,27,36,45,54,63
Writes data/census/rerun/n<N>/ and raw/rerun_sample_n<N>.txt
"""
import concurrent.futures as cf
import pathlib
import subprocess
import sys
import time

root = pathlib.Path(__file__).resolve().parent.parent.parent
n, total = int(sys.argv[1]), int(sys.argv[2])
picks = [int(x) for x in sys.argv[3].split(",")]
exe, gen = root / "code" / "bin" / "census.exe", root / "code" / "bin" / "genposetg.exe"
old = root / "data" / "census" / f"n{n}"
new = root / "data" / "census" / "rerun" / f"n{n}"
new.mkdir(parents=True, exist_ok=True)


def run(k):
    out = new / f"n{n}_shard{k}.txt"
    t = time.time()
    subprocess.run([str(exe), str(n), str(k), str(total), str(out), str(gen)], check=True, capture_output=True)
    a = [l for l in (old / out.name).read_text().splitlines() if not l.startswith("seconds ")]
    b = [l for l in out.read_text().splitlines() if not l.startswith("seconds ")]
    return k, a == b, time.time() - t, int(dict(l.split(" ", 1) for l in b if " " in l)["posets"])


with cf.ThreadPoolExecutor(max_workers=8) as ex:
    res = list(ex.map(run, picks))
lines = [f"census n={n}: rerun of {len(picks)} of {total} shards with binaries built {time.ctime(exe.stat().st_mtime)}"]
for k, same, secs, posets in res:
    lines.append(f"  shard {k}: {posets:,} posets, {secs:.0f} s wall, {'identical to stored' if same else '**DIFFERENT**'}")
bad = [k for k, same, _, _ in res if not same]
lines.append(f"result: {len(picks) - len(bad)}/{len(picks)} identical" + (f"; DIFFERENT: {bad}" if bad else ""))
(root / "raw" / f"rerun_sample_n{n}.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
sys.exit(1 if bad else 0)
