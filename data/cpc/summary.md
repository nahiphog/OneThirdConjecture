# Cross-product conjecture: exhaustive results

For every poset up to isomorphism, every ordered triple (x, y, z) and every (a, b) (`code/cpp/cpc.cpp`). F(a,b) = number of linear extensions with f(y)−f(x)=a and f(z)−f(y)=b.

- **CPC**: F(a+1,b)·F(a,b+1) ≥ F(a,b)·F(a+1,b+1) for a, b ≥ 1.
- **CPC1**: F(k+2,ℓ)·F(k,ℓ+1) ≤ F(k+1,ℓ)·F(k+1,ℓ+1).  **CPC2**: F(k,ℓ+2)·F(k+1,ℓ) ≤ F(k,ℓ+1)·F(k+1,ℓ+1). Chan–Pak–Panova (arXiv:2306.09240) say both are false on infinite families, and prove Theorem 1.7: at least two of CPC, CPC1, CPC2 always hold.
- **Theorem 1.4** (same paper): if F(k,ℓ)F(k+1,ℓ+1) > 0 then F(k+1,ℓ)F(k,ℓ+1) ≤ 2kℓ(min{k,ℓ}+1)·n·F(k,ℓ)F(k+1,ℓ+1).
- **(9.10)** with positive indices: F(a,b)F(c,d) ≤ F(c,b)F(a,d) for a ≤ c, b ≤ d.

## The conjecture itself

| n | posets | triples | CPC instances | **CPC violations** | at a=b=1 | width ≤ 2 | largest F(a,b)F(a+1,b+1) / (F(a+1,b)F(a,b+1)) | CPU s |
|---|---|---|---|---|---|---|---|---|
| 4 | 16 | 168 | 0 | **0** | 0 | 0 | 0.000000 | 1 |
| 5 | 63 | 1,654 | 542 | **0** | 0 | 0 | 1.000000 | 2 |
| 6 | 318 | 16,820 | 16,677 | **0** | 0 | 0 | 1.000000 | 13 |
| 7 | 2,045 | 191,361 | 389,626 | **0** | 0 | 0 | 1.000000 | 131 |
| 8 | 16,999 | 2,584,102 | 9,080,978 | **0** | 0 | 0 | 1.000000 | 3,929 |
| 9 | 183,231 | 42,488,272 | 232,126,389 | **0** | 0 | 0 | 1.000000 | 23,909 |

## Checks of the code against proven theorems

| n | Thm 1.7 violations (must be 0) | Thm 1.4 violations (must be 0) | CPC1 failures | CPC2 failures | (9.10) positive-index violations |
|---|---|---|---|---|---|
| 4 | 0 | 0 | 0 | 0 | 0 |
| 5 | 0 | 0 | 7 | 7 | 0 |
| 6 | 0 | 0 | 429 | 429 | 0 |
| 7 | 0 | 0 | 14,729 | 14,729 | 0 |
| 8 | 0 | 0 | 437,610 | 437,610 | 0 |
| 9 | 0 | 0 | 12,867,423 | 12,867,423 | 0 |

## CPC1 / CPC2 failures by width of the poset and shape of the triple

Instances (triple, k, ℓ) at which CPC1 or CPC2 fails:

| n | width ≤ 2, chain triple | width ≤ 2, non-chain triple | width ≥ 3, chain triple | width ≥ 3, non-chain triple |
|---|---|---|---|---|
| 4 | 0 | 0 | 0 | 0 |
| 5 | 2 | 12 | 0 | 0 |
| 6 | 36 | 166 | 58 | 598 |
| 7 | 438 | 1,710 | 2,590 | 24,720 |
| 8 | 3,868 | 14,094 | 80,562 | 776,696 |
| 9 | 29,328 | 100,730 | 2,332,762 | 23,272,026 |

Smallest-n CPC1 failure at width ≤ 2 (brute-force verified with `code/tests/check_cpc1_example.py`): `&DKOGO? triple(0,2,4) k=1 l=1 width=2`
