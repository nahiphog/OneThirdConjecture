"""Merge cross-product-conjecture shards (data/cpc/n*/) and write data/cpc/summary.md."""
import pathlib
import sys

root = pathlib.Path(__file__).resolve().parent.parent.parent
base = root / "data" / "cpc"
A000112 = {4: 16, 5: 63, 6: 318, 7: 2045, 8: 16999, 9: 183231}


def read(p):
    d = {}
    for line in p.read_text().splitlines():
        k, _, v = line.partition(" ")
        d[k] = v
    return d


rows, problems = [], []
for ndir in sorted((p for p in base.glob("n*") if p.is_dir() and p.name[1:].isdigit()), key=lambda p: int(p.name[1:])):
    n = int(ndir.name[1:])
    sh = [read(p) for p in sorted(ndir.glob("n*_shard*.txt")) if not p.name.endswith((".log", ".err"))]
    if not sh or not all("seconds" in s for s in sh):
        problems.append(f"n={n}: incomplete")
        continue
    if sum(int(s["posets"]) for s in sh) != A000112.get(n):
        problems.append(f"n={n}: poset count mismatch")
    S = lambda k: sum(int(s[k]) for s in sh)
    first = lambda k: next((s[k] for s in sh if s[k] != "none"), "none")
    best = max((float(s["cpc_max_ratio_rhs_over_lhs"].split()[0]), s["cpc_max_ratio_rhs_over_lhs"]) for s in sh)
    rows.append(dict(
        n=n, posets=S("posets"), triples=S("triples_with_support"), inst=S("cpc_instances"), viol=S("cpc_violations"),
        ab11=S("cpc_violations_a1_b1"), w2=S("cpc_violations_width_le_2"), ratio=best[0],
        thm17=S("thm17_violations_fewer_than_two_of_CPC_CPC1_CPC2"), conv=S("converse_thm14_violations"),
        c1=S("cpc1_failures"), c2=S("cpc2_failures"), c1w2=S("cpc1_failures_width_le_2"),
        f_w2c=S("cpc12_failure_instances_width_le2_chain_triple"), f_w2n=S("cpc12_failure_instances_width_le2_nonchain_triple"),
        f_w3c=S("cpc12_failure_instances_width_ge3_chain_triple"), f_w3n=S("cpc12_failure_instances_width_ge3_nonchain_triple"),
        pairs=S("s910_pairs_tested"), sv=S("s910_violating_triples"),
        first_c=first("cpc_first_violation"), first_c1=first("cpc1_first_failure"), first_t17=first("thm17_first_violation"),
        cpu=sum(float(s["seconds"]) for s in sh)))

L = ["# Cross-product conjecture: exhaustive results", "",
     "For every poset up to isomorphism, every ordered triple (x, y, z) and every (a, b) (`code/cpp/cpc.cpp`). "
     "F(a,b) = number of linear extensions with f(y)−f(x)=a and f(z)−f(y)=b.", "",
     "- **CPC**: F(a+1,b)·F(a,b+1) ≥ F(a,b)·F(a+1,b+1) for a, b ≥ 1.",
     "- **CPC1**: F(k+2,ℓ)·F(k,ℓ+1) ≤ F(k+1,ℓ)·F(k+1,ℓ+1).  **CPC2**: F(k,ℓ+2)·F(k+1,ℓ) ≤ F(k,ℓ+1)·F(k+1,ℓ+1). "
     "Chan–Pak–Panova (arXiv:2306.09240) say both are false on infinite families, and prove Theorem 1.7: at least two of CPC, CPC1, CPC2 always hold.",
     "- **Theorem 1.4** (same paper): if F(k,ℓ)F(k+1,ℓ+1) > 0 then F(k+1,ℓ)F(k,ℓ+1) ≤ 2kℓ(min{k,ℓ}+1)·n·F(k,ℓ)F(k+1,ℓ+1).",
     "- **(9.10)** with positive indices: F(a,b)F(c,d) ≤ F(c,b)F(a,d) for a ≤ c, b ≤ d.", "",
     "## The conjecture itself", "",
     "| n | posets | triples | CPC instances | **CPC violations** | at a=b=1 | width ≤ 2 | largest F(a,b)F(a+1,b+1) / (F(a+1,b)F(a,b+1)) | CPU s |",
     "|---|---|---|---|---|---|---|---|---|"]
for r in rows:
    L.append(f"| {r['n']} | {r['posets']:,} | {r['triples']:,} | {r['inst']:,} | **{r['viol']}** | {r['ab11']} | {r['w2']} | {r['ratio']:.6f} | {r['cpu']:,.0f} |")
L += ["", "## Checks of the code against proven theorems", "",
      "| n | Thm 1.7 violations (must be 0) | Thm 1.4 violations (must be 0) | CPC1 failures | CPC2 failures | (9.10) positive-index violations |",
      "|---|---|---|---|---|---|"]
for r in rows:
    L.append(f"| {r['n']} | {r['thm17']} | {r['conv']} | {r['c1']:,} | {r['c2']:,} | {r['sv']} |")
L += ["", "## CPC1 / CPC2 failures by width of the poset and shape of the triple", "",
      "Instances (triple, k, ℓ) at which CPC1 or CPC2 fails:", "",
      "| n | width ≤ 2, chain triple | width ≤ 2, non-chain triple | width ≥ 3, chain triple | width ≥ 3, non-chain triple |",
      "|---|---|---|---|---|"]
for r in rows:
    L.append(f"| {r['n']} | {r['f_w2c']:,} | {r['f_w2n']:,} | {r['f_w3c']:,} | {r['f_w3n']:,} |")
for r in rows:
    if r["first_c1"] != "none":
        L += ["", f"Smallest-n CPC1 failure at width ≤ 2 (brute-force verified with `code/tests/check_cpc1_example.py`): `{r['first_c1']}`"]
        break
for r in rows:
    if r["first_c"] != "none":
        L += ["", f"**First CPC violation, n={r['n']}: `{r['first_c']}`** (must be verified independently before it is believed)"]
        break
for r in rows:
    if r["first_t17"] != "none":
        L += ["", f"**Theorem 1.7 violated at n={r['n']}: `{r['first_t17']}`** (code or reading error; investigate)"]
        break
if problems:
    L += ["", "## Problems", ""] + [f"- {p}" for p in problems]
(base / "summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L))
sys.exit(1 if problems or any(r["viol"] or r["thm17"] or r["conv"] for r in rows) else 0)
