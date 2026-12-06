# Track B: displacement and balance versus the ACPP small-range constants

Orders covered: [4, 5, 6, 7, 8, 9, 10, 11]. Posets with connected incomparability graph, grouped by range D = pi(P).

**Reading guide.** ACPP's Theorem 1.3 states delta(P) > C_BFT + eta_D for pi(P) <= D. Its proof is by contradiction: the structural lemmas (3.2, 4.2) assume delta(P) <= C_BFT + eta_D, which no real poset satisfies. So the columns below compare the *observed* quantities with the *proof's lower bounds*; they do not test the conditional lemmas.

C_BFT = 0.276393.

| D | q_2 = (D+1)^-2(D+1) | min d_1 (range = D) | min M (range = D) | q_3/12 = eta_D | min delta (range = D) | delta - C_BFT | (delta - C_BFT)/eta_D |
|---|---|---|---|---|---|---|---|
| 2 | 0.00137 | 3/8 = 0.3750 | 3/8 = 0.3750 | 4.23e-06 | 3/8 = 0.375000 | 0.0986 | 2.33e+04 |
| 3 | 1.53e-05 | 1/4 = 0.2500 | 4/13 = 0.3077 | 4.97e-09 | 37/106 = 0.349057 | 0.0727 | 1.46e+07 |
| 4 | 1.02e-07 | 1/5 = 0.2000 | 20/67 = 0.2985 | 2.73e-12 | 6/17 = 0.352941 | 0.0765 | 2.8e+10 |
| 5 | 4.59e-10 | 1/6 = 0.1667 | 13/45 = 0.2889 | 8.21e-16 | 6/17 = 0.352941 | 0.0765 | 9.33e+13 |
| 6 | 1.47e-12 | 1/7 = 0.1429 | 308/1021 = 0.3017 | 1.49e-19 | 134/375 = 0.357333 | 0.0809 | 5.43e+17 |
| 7 | 3.55e-15 | 1/8 = 0.1250 | 172/495 = 0.3475 | 1.76e-23 | 20/53 = 0.377358 | 0.1010 | 5.72e+21 |
| 8 | 6.66e-18 | 1/9 = 0.1111 | 419/1119 = 0.3744 | 1.43e-27 | 152/411 = 0.369830 | 0.0934 | 6.52e+25 |
| 9 | 1e-20 | 1/10 = 0.1000 | 56/135 = 0.4148 | 8.33e-32 | 2/5 = 0.400000 | 0.1236 | 1.48e+30 |
| 10 | 1.23e-23 | 1/11 = 0.0909 | 5/11 = 0.4545 | 3.59e-36 | 2/5 = 0.400000 | 0.1236 | 3.44e+34 |

Cumulative minima over all ranges <= D (this is the form in Theorem 1.3):

| D | min d_1 over pi <= D | min M over pi <= D | min delta over pi <= D |
|---|---|---|---|
| 2 | 3/8 = 0.3750 | 3/8 = 0.3750 | 3/8 = 0.375000 |
| 3 | 1/4 = 0.2500 | 4/13 = 0.3077 | 37/106 = 0.349057 |
| 4 | 1/5 = 0.2000 | 20/67 = 0.2985 | 37/106 = 0.349057 |
| 5 | 1/6 = 0.1667 | 13/45 = 0.2889 | 37/106 = 0.349057 |
| 6 | 1/7 = 0.1429 | 13/45 = 0.2889 | 37/106 = 0.349057 |
| 7 | 1/8 = 0.1250 | 13/45 = 0.2889 | 37/106 = 0.349057 |
| 8 | 1/9 = 0.1111 | 13/45 = 0.2889 | 37/106 = 0.349057 |
| 9 | 1/10 = 0.1000 | 13/45 = 0.2889 | 37/106 = 0.349057 |
| 10 | 1/11 = 0.0909 | 13/45 = 0.2889 | 37/106 = 0.349057 |

## Unconditional lemmas

- Lemma 2.1 (h(x) <= h(y) implies P[f(y)<f(x)] <= 1 - 1/e = 0.632121): violations = 0; largest value seen = 0.536545 (&JE?F?K?B?A?C?G?K?O????).
- Lemma 4.1 (a BFT triple at the maximal displacement exists when the incomparability graph is connected): cases with no such triple = 0 out of 43712542 connected posets (5806833 disconnected posets are excluded by the lemma's hypothesis).

## Diagnostic only: inequality (4.1) without its hypothesis

Lemma 4.2 proves max{delta(x,y), delta(y,z)} >= C_BFT + M/6 for the Lemma 4.1 triple *only if* delta(P) <= C_BFT + eta_D. The table shows how the right side compares with the observed left side anyway.

| D | posets | where (4.1) fails | smallest (left - right) |
|---|---|---|---|
| 2 | 9 | 0 | +0.036107 (n=5) |
| 3 | 2571 | 1 | -0.026393 (n=4) |
| 4 | 69295 | 4703 | -0.109727 (n=5) |
| 5 | 612390 | 89080 | -0.193060 (n=6) |
| 6 | 3253790 | 888024 | -0.276393 (n=7) |
| 7 | 10187636 | 4560472 | -0.359727 (n=8) |
| 8 | 16155411 | 10065420 | -0.443060 (n=9) |
| 9 | 10864156 | 8025642 | -0.526393 (n=10) |
| 10 | 2567284 | 2044572 | -0.609727 (n=11) |
