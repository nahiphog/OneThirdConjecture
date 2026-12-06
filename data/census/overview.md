# Census overview, n = 3 to 12

Every poset up to isomorphism (nauty `genposetg`), exact balance constant for each (`code/cpp/census.cpp`).

| n | posets | classes with δ = 1/3 | min δ over non-sums | least δ above 1/3 | min δ over width ≥ 3 (ordinal sums included) | CPU s | all checks |
|---|---|---|---|---|---|---|---|
| 3 | 5 | 1 | 1/3 = 0.333333 | 1/2 = 0.500000 | 1/2 = 0.500000 | 0 | pass |
| 4 | 16 | 2 | 2/5 = 0.400000 | 2/5 = 0.400000 | 1/2 = 0.500000 | 0 | pass |
| 5 | 63 | 3 | 4/11 = 0.363636 | 4/11 = 0.363636 | 4/11 = 0.363636 | 0 | pass |
| 6 | 318 | 5 | 5/14 = 0.357143 | 5/14 = 0.357143 | 4/11 = 0.363636 | 0 | pass |
| 7 | 2,045 | 8 | 14/39 = 0.358974 | 5/14 = 0.357143 | 14/39 = 0.358974 | 0 | pass |
| 8 | 16,999 | 12 | 16/45 = 0.355556 | 16/45 = 0.355556 | 14/39 = 0.358974 | 0 | pass |
| 9 | 183,231 | 18 | 6/17 = 0.352941 | 6/17 = 0.352941 | 14/39 = 0.358974 | 5 | pass |
| 10 | 2,567,284 | 27 | 37/106 = 0.349057 | 37/106 = 0.349057 | 6/17 = 0.352941 | 69 | pass |
| 11 | 46,749,427 | 40 | 20/57 = 0.350877 | 37/106 = 0.349057 | 6/17 = 0.352941 | 1,181 | pass |
| 12 | 1,104,891,746 | 59 | 97/277 = 0.350181 | 37/106 = 0.349057 | 6/17 = 0.352941 | 84,642 | pass |

“all checks” = poset count equals A000112; nothing below 1/3; every δ = 1/3 poset is an ordinal sum of 1- and 3-element posets; the number of classes at 1/3 and the non-sum minimum equal the published values (Gupta, arXiv:2607.23926, Table 1 and the sequence a(n)−1; n = 3..6 from my own earlier exhaustive run).
