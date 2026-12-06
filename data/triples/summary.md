# BFT-triple lemma tests

Every ordered triple (x,y,z) with h(x) ≤ h(y) ≤ h(z) ≤ h(x)+2 that is not a chain, in every poset up to isomorphism, classified as Case A–D of ACPP section 2 (`code/cpp/triples.cpp`). Statements checked per case are listed in that file.

| n | posets | triples | case A | case B | case C | case D | CPU s |
|---|---|---|---|---|---|---|---|
| 4 | 16 | 80 | 17 | 3 | 44 | 16 | 0 |
| 5 | 63 | 418 | 48 | 16 | 278 | 76 | 0 |
| 6 | 318 | 2,519 | 157 | 78 | 1,858 | 426 | 1 |
| 7 | 2,045 | 17,978 | 638 | 430 | 14,271 | 2,639 | 4 |
| 8 | 16,999 | 161,541 | 3,178 | 2,853 | 135,354 | 20,156 | 52 |
| 9 | 183,231 | 1,896,801 | 19,651 | 23,129 | 1,666,531 | 187,490 | 1,114 |
| 10 | 2,567,284 | 29,357,695 | 153,805 | 240,130 | 26,798,506 | 2,165,254 | 37,682 |
| **all** | | 31,437,032 | 177,494 | 266,639 | 28,616,842 | 2,376,057 | |

**Failures: 0**

Checks: A and B: P[f(y)<f(x)] ≥ 1/3. C: max δ > 67/242. D: (2.1) both inequalities, (2.2) both inequalities, (2.6) R ≥ P[f(x)−f(y)≥2] + P[f(y)−f(z)≥2], and (2.5) max{δ(x,y), δ(y,z)} ≥ C_BFT + R/(5+3√5) with a 1e-15 tolerance.
Smallest margin in (2.5) over all case-D triples: 0.003220 (poset &IK?O?wAg??E?O?O@??).
