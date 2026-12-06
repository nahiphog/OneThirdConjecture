# Exhaustive width-2 results

Every poset of width at most 2 on n elements, as two chains with cross relations (`code/cpp/width2.cpp`).
Isomorphic posets can be counted more than once among the parametrisations, which does not affect minima.

| n | parametrisations | below 1/3 | δ=1/3 but not S/T sum | min δ over non-sums | decimal | attained by | CPU s |
|---|---|---|---|---|---|---|---|
| 6 | 301 | 0 | 0 | 5/14 (= global census minimum) | 0.357143 | p=3 q=3 l=0,0,0 u=2,3,4 | 0 |
| 7 | 714 | 0 | 0 | 9/25 (global minimum is 14/39, from width 3) | 0.360000 | p=3 q=4 l=0,1,1 u=4,4,5 | 0 |
| 8 | 3312 | 0 | 0 | 16/45 (= global census minimum) | 0.355556 | p=4 q=4 l=0,0,0,1 u=2,4,4,5 | 0 |
| 9 | 8397 | 0 | 0 | 6/17 (= global census minimum) | 0.352941 | p=4 q=5 l=0,1,1,1 u=5,5,5,6 | 0 |
| 10 | 39094 | 0 | 0 | 37/106 (= global census minimum) | 0.349057 | p=5 q=5 l=0,0,0,2,2 u=2,3,4,5,6 | 0 |
| 11 | 104005 | 0 | 0 | 20/57 (= global census minimum) | 0.350877 | p=5 q=6 l=0,1,2,3,3 u=4,4,5,6,7 | 1 |
| 12 | 484705 | 0 | 0 | 97/277 (= global census minimum) | 0.350181 | p=6 q=6 l=0,0,0,2,3,3 u=2,3,4,5,6,7 | 4 |
| 13 | 1337219 | 0 | 0 | 157/448 (= global census minimum) | 0.350446 | p=6 q=7 l=0,1,2,3,4,4 u=4,4,5,6,7,8 | 12 |
| 14 | 6227729 | 0 | 0 | 254/725 (= global census minimum) | 0.350345 | p=7 q=7 l=0,0,0,2,3,4,4 u=2,3,4,5,6,7,8 | 57 |
| 15 | 17678834 | 0 | 0 | 166/475 | 0.349474 | p=7 q=8 l=0,1,2,3,3,5,5 u=4,4,6,6,7,8,9 | 318 |
| 16 | 82204044 | 0 | 0 | 665/1898 | 0.350369 | p=8 q=8 l=0,0,0,2,3,4,5,5 u=2,3,4,5,6,7,8,9 | 1398 |
| 17 | 238819349 | 0 | 0 | 1304/3737 | 0.348943 | p=8 q=9 l=0,1,2,3,4,4,6,6 u=4,4,6,6,7,8,9,10 | 4330 |

Sah's limit constant for his width-2 family T_n is β = 0.348843.
