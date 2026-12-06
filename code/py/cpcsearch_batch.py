"""Track D part 2: annealing search for cross-product-conjecture violations beyond exhaustive reach.

usage: python cpcsearch_batch.py n_lo n_hi "3,4" seeds steps restarts workers

For each (n, width cap) it runs mode 'cpc' (the real search) and mode 'cpc1' (validation: CPC1 is known to fail, so the
search must find failures; if it does not, a null result for CPC would mean nothing). Writes data/cpcsearch/ and a summary.
A null result is weak evidence only: annealing never certifies the absence of a violation.
"""
import concurrent.futures as cf
import pathlib
import subprocess
import sys

root = pathlib.Path(__file__).resolve().parent.parent.parent
exe = root / "code" / "bin" / "cpcsearch.exe"
out = root / "data" / "cpcsearch" / "batch"
out.mkdir(parents=True, exist_ok=True)
n_lo, n_hi = int(sys.argv[1]), int(sys.argv[2])
widths = [int(x) for x in sys.argv[3].split(",")]
SEEDS, STEPS, RESTARTS, WORKERS = (int(x) for x in sys.argv[4:8])


def run(n, w, mode, seed):
    f = out / f"n{n}_w{w}_{mode}_s{seed}.txt"
    if not f.exists() or "seconds" not in f.read_text():
        subprocess.run([str(exe), str(n), str(w), mode, str(seed), str(STEPS), str(RESTARTS), str(f)], check=True,
                       capture_output=True)
    d = {}
    for line in f.read_text().splitlines():
        k, _, v = line.partition(" ")
        d[k] = v
    return n, w, mode, seed, int(d["restarts_with_violation"]), float(d["best_ratio"]), d["violation"], int(d["evaluations"])


jobs = [(n, w, m, s) for n in range(n_lo, n_hi + 1) for w in widths for m in ("cpc", "cpc1") for s in range(1, SEEDS + 1)]
res = {}
with cf.ThreadPoolExecutor(max_workers=WORKERS) as ex:
    for n, w, m, s, v, r, desc, ev in ex.map(lambda a: run(*a), jobs):
        res.setdefault((n, w, m), []).append((s, v, r, desc, ev))

L = ["# Track D, part 2: annealing search for cross-product violations", "",
     f"Seeds per cell {SEEDS}, steps {STEPS}, restarts {RESTARTS}. Ratio r = F(a,b)F(a+1,b+1) / (F(a+1,b)F(a,b+1)); r > 1 would violate CPC. "
     "Validation mode CPC1 uses the analogous ratio for CPC1, known to fail.", "",
     "| n | width cap | evaluations (CPC) | **CPC violations found** | largest CPC ratio seen | CPC1 failures found (validation) |",
     "|---|---|---|---|---|---|"]
found = []
for n in range(n_lo, n_hi + 1):
    for w in widths:
        c = res[(n, w, "cpc")]
        c1 = res[(n, w, "cpc1")]
        viol = sum(v for _, v, _, _, _ in c)
        total_restarts = SEEDS * RESTARTS
        L.append(f"| {n} | {w} | {sum(e for *_, e in c):,} | **{viol}** | {max(r for _, _, r, _, _ in c):.6f} | "
                 f"{sum(1 for _, v, _, _, _ in c1 if v)}/{SEEDS} seeds |")
        if viol:
            found += [(n, w, d) for _, v, _, d, _ in c if v > 0]
if found:
    L += ["", "## VIOLATIONS FOUND (verify independently before believing)", ""] + [f"- n={n}, width cap {w}: `{d}`" for n, w, d in found]
(root / "data" / "cpcsearch" / f"summary_n{n_lo}-{n_hi}.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L))
