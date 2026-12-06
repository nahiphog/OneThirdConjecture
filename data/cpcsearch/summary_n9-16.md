# Track D, part 2: annealing search for cross-product violations

Seeds per cell 8, steps 20000, restarts 10. Ratio r = F(a,b)F(a+1,b+1) / (F(a+1,b)F(a,b+1)); r > 1 would violate CPC. Validation mode CPC1 uses the analogous ratio for CPC1, known to fail.

| n | width cap | evaluations (CPC) | **CPC violations found** | largest CPC ratio seen | CPC1 failures found (validation) |
|---|---|---|---|---|---|
| 9 | 3 | 1,543,464 | **0** | 1.000000 | 8/8 seeds |
| 9 | 4 | 1,583,775 | **0** | 1.000000 | 8/8 seeds |
| 10 | 3 | 1,552,200 | **0** | 1.000000 | 8/8 seeds |
| 10 | 4 | 1,586,184 | **0** | 1.000000 | 8/8 seeds |
| 11 | 3 | 1,555,151 | **0** | 1.000000 | 8/8 seeds |
| 11 | 4 | 1,583,714 | **0** | 1.000000 | 8/8 seeds |
| 12 | 3 | 1,553,644 | **0** | 1.000000 | 8/8 seeds |
| 12 | 4 | 1,579,408 | **0** | 1.000000 | 8/8 seeds |
| 13 | 3 | 1,550,881 | **0** | 1.000000 | 8/8 seeds |
| 13 | 4 | 1,573,716 | **0** | 1.000000 | 8/8 seeds |
| 14 | 3 | 1,547,039 | **0** | 1.000000 | 8/8 seeds |
| 14 | 4 | 1,566,375 | **0** | 1.000000 | 8/8 seeds |
| 15 | 3 | 1,541,095 | **0** | 1.000000 | 8/8 seeds |
| 15 | 4 | 1,558,631 | **0** | 1.000000 | 8/8 seeds |
| 16 | 3 | 1,534,222 | **0** | 1.000000 | 8/8 seeds |
| 16 | 4 | 1,552,084 | **0** | 1.000000 | 8/8 seeds |
