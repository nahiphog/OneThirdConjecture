# Broken-rung ladders vs my width-2 and annealing results

## A. Validation of my ladder construction
- L_14,1,9 Hasse digraph6, mine: `&MK?@??K?@_?K?@_?K?@_?K?@??K?@?????`
- L_14,1,9 Hasse digraph6, Gupta's census-n14.txt: `&MK?@??K?@_?K?@_?K?@_?K?@??K?@?????`  -> IDENTICAL

## B. Worst broken-rung ladder (all 2^(n-3) broken sets, ordinal sums excluded)

| n | min δ over ladders | decimal | broken sets attaining it |
|---|---|---|---|
| 7 | 9/25 | 0.360000 | {1,2} |
| 8 | 17/46 | 0.369565 | {1,2,3} |
| 9 | 6/17 | 0.352941 | {1,2,3,4} |
| 10 | 37/106 | 0.349057 | {1,5} |
| 11 | 20/57 | 0.350877 | {1,6} |
| 12 | 97/277 | 0.350181 | {1,7} |
| 13 | 157/448 | 0.350446 | {1,8} |
| 14 | 254/725 | 0.350345 | {1,9} |
| 15 | 166/475 | 0.349474 | {1,5,6,10} |
| 16 | 665/1898 | 0.350369 | {1,11} |
| 17 | 1304/3737 | 0.348943 | {1,5,8,12} |
| 18 | 387/1108 | 0.349278 | {1,5,6,9,13}; {1,5,8,9,13} |
| 19 | 458/1311 | 0.349352 | {1,5,6,9,10,14} |
| 20 | 6059/17366 | 0.348900 | {1,5,8,11,15} |
| 21 | 5402/15485 | 0.348854 | {1,5,8,9,12,16} |

Gupta's Table 1 for n = 9..14 (value and broken set): ALL REPRODUCED

## C. Ladders against exhaustive width-2 minima (n ≤ 17) and annealing (n ≥ 18)

Ladder search is exhaustive for n ≤ 21 and restricted to at most 5 broken rungs for n ≥ 22 (marked †).

| n | worst ladder | exact width-2 minimum (mine) | ladder = exact? | annealing best (mine) | annealing vs ladder |
|---|---|---|---|---|---|
| 9 | 6/17 = 0.352941 | 6/17 | yes | - | - |
| 10 | 37/106 = 0.349057 | 37/106 | yes | - | - |
| 11 | 20/57 = 0.350877 | 20/57 | yes | - | - |
| 12 | 97/277 = 0.350181 | 97/277 | yes | - | - |
| 13 | 157/448 = 0.350446 | 157/448 | yes | - | - |
| 14 | 254/725 = 0.350345 | 254/725 | yes | - | - |
| 15 | 166/475 = 0.349474 | 166/475 | yes | 166/475 | equal |
| 16 | 665/1898 = 0.350369 | 665/1898 | yes | 665/1898 | equal |
| 17 | 1304/3737 = 0.348943 | 1304/3737 | yes | 1304/3737 | equal |
| 18 | 387/1108 = 0.349278 | - | - | 387/1108 | equal |
| 19 | 458/1311 = 0.349352 | - | - | 458/1311 | equal |
| 20 | 6059/17366 = 0.348900 | - | - | 6059/17366 | equal |
| 21 | 5402/15485 = 0.348854 | - | - | 5402/15485 | equal |
| 22† | 5329/15220 = 0.350131 | - | - | 1065/3049 | **annealing LOWER than every ladder** |
| 23† | 959/2739 = 0.350128 | - | - | 1130/3239 | **annealing LOWER than every ladder** |
| 24† | 38209/109129 = 0.350127 | - | - | 25091/71912 | **annealing LOWER than every ladder** |
| 25† | 67855/193801 = 0.350127 | - | - | 7451/21359 | **annealing LOWER than every ladder** |
| 26† | 99989/285578 = 0.350129 | - | - | 130769/374798 | **annealing LOWER than every ladder** |
| 27† | 177581/507188 = 0.350129 | - | - | 116570/334103 | **annealing LOWER than every ladder** |
| 28† | 261758/747605 = 0.350129 | - | - | 207805/595684 | **annealing LOWER than every ladder** |
| 29† | 464888/1327763 = 0.350129 | - | - | 61657/176746 | **annealing LOWER than every ladder** |
| 30† | 758405/2166086 = 0.350127 | - | - | 992677/2845162 | **annealing LOWER than every ladder** |
