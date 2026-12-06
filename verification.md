# Independent computations (first pass, n ≤ 8)

> Superseded in scope by `results_phase1.md`: a C++ engine, a full census to n = 12, exhaustive width-2 enumeration to n = 17, and tests of the ACPP lemmas. This file records the first pass (Python, n ≤ 8), which the C++ results reproduce.

All numbers here come from scripts in `tools/`, using exact integer and `Fraction` arithmetic. Raw output is in `raw/*_output.txt`. Floating point appears only in printed decimals, never in a comparison.

**What this is and is not.** These runs reproduce numbers that the literature already states. They show I can recover the key quantities independently and that my reading of the papers is consistent with them. They do not prove anything new, and they cannot say anything about posets larger than 8 elements.

## Method

For a poset on n elements, the program counts linear extensions with a dynamic program over order ideals (down-sets). `f[I]` is the number of ways to build ideal I from the empty set, `g[I]` the number of ways to finish from I. The number of extensions with y before x is the sum, over ideals I not containing x and over elements y addable to I, of `f[I] · g[I ∪ {y}]`. Cost is about (number of ideals) × n², not n!.

Enumeration builds every naturally labelled poset (a < b implies label a < label b) by appending one element at a time whose predecessor set is a down-set. Every poset has a natural labelling, so every isomorphism class appears at least once. Isomorphism classes are told apart by a canonical form that tries only relabellings preserving each vertex's (number of predecessors, number of successors).

## 1. The extreme case

The poset {a < b, c free} has 3 linear extensions, and P[a<c] = 2/3, P[b<c] = 1/3, so δ = 1/3 exactly. Ordinal sums of it with itself and with single points (n = 6 to 9) also give exactly 1/3 (`tools/verify_known_values.py`).

## 2. Finite Fibonacci posets (the "infinite barrier")

F_m has elements x_{−m}, …, x_m with x_i < x_j iff j − i ≥ 2. Claims from ACPP §1.3 (from Brightwell–Felsner–Trotter §7):

| Claim | Result |
|---|---|
| Number of extensions of F_m is a Fibonacci number | 3, 8, 21, 55, 144, 377, …, 121393 for m = 1 to 12 (every one a Fibonacci number) |
| Middle pair (x₀, x₁) tends to (5−√5)/10 = 0.276393 | 0.25000, 0.28571, 0.27273, … oscillating, 0.27639 at m = 12 |
| End pair (x_{m−1}, x_m) tends to (3−√5)/2 = 0.381966 | 0.37500 (m=2), 0.38095, 0.38182, …, 0.38197 from m = 7 |
| δ(F_m) ≥ 1/3 for every m | True for m = 1 to 12. For m ≥ 2 the best pair is the end pair. |
| Best pair in a central window |i| ≤ m/3 tends to 0.276393 | The excess over 0.276393 is +0.002121 (m=6), +0.000045 (m=10), +0.000001 (m=18), and +0.000000 (m=22, 26) |

The last row is my own addition and is not stated in the paper that way. It supports the paper's explanation: the pairs that beat BFT's bound sit at the ends, and a central pair does not, so a proof must separate the two.

## 3. Exhaustive check of every poset with at most 8 elements

Output: `raw/enumerate_n2_7_output.txt`, `raw/enumerate_n8_output.txt`.

| n | naturally labelled posets | min δ over non-chains | iso classes with δ = 1/3 | all are ordinal sums of the 1- and 3-element posets? | smallest δ above 1/3 | smallest δ with width ≥ 3 | smallest δ over non-ordinal-sums |
|---|---|---|---|---|---|---|---|
| 3 | 7 | 1/3 | 1 | yes | 1/2 | 1/2 | 1/3 |
| 4 | 40 | 1/3 | 2 | yes | 2/5 | 1/2 | 2/5 |
| 5 | 357 | 1/3 | 3 | yes | 4/11 | 4/11 | 4/11 |
| 6 | 4,824 | 1/3 | 5 | yes | 5/14 | 4/11 | 5/14 |
| 7 | 96,428 | 1/3 | 8 | yes | 5/14 | **14/39** | **14/39** |
| 8 | 2,800,472 | 1/3 | 12 | yes | 16/45 | 14/39 | **16/45** |

(n = 2 has only the 2-antichain, with δ = 1/2.)

What each column confirms:

- **Counts of labelled posets** (2, 7, 40, 357, 4824, 96428, 2800472) match [OEIS A006455](https://oeis.org/A006455) exactly.
- **No counterexample.** No poset with n ≤ 8 has δ < 1/3. This agrees with Peczarski, De Loof et al., and Gupta, who cover far larger n. It adds nothing beyond them.
- **Number of classes at exactly 1/3**: 1, 2, 3, 5, 8, 12. This matches Gupta's sequence a(n) − 1 with a(n) = a(n−1) + a(n−3) (1, 2, 3, 5, 8, 12, 18, 27, …, 128 at n = 14). I confirmed the first six terms.
- **Every class at 1/3 is an ordinal sum** of singletons and the 3-element poset. I built the set of such sums independently and compared it with the set found by enumeration. They are equal for each n from 3 to 8. This is the Aigner/Gupta characterization, confirmed here for all widths up to n = 8.
- **14/39 for width three.** The survey and Wikipedia report 14/39 as the smallest known balance for width ≥ 3. A 7-element poset attains exactly 14/39, and nothing at n ≤ 8 with width ≥ 3 is lower. The poset has 39 linear extensions and cover relations (labels 0 to 6): 0<2, 0<3, 1<4, 1<5, 2<4, 2<5, 3<6, 4<6 (`raw/find_14_39_output.txt`).
- **Gupta's Table 1.** The minimum over posets that are not nontrivial ordinal sums is listed there as 14/39 at n = 7 and 16/45 at n = 8. My enumeration gives the same two values.

## 4. What this does not show

- Nothing about n > 8. Gupta's n = 14 census is far beyond what I ran, and I did not re-run it.
- The same dynamic program counts extensions for every check, so a bug there would affect all of them. The risk is low, since results match independent sources (OEIS counts, Fibonacci counts, Gupta's two table entries, the 14/39 value, the class counts and the (5−√5)/10 and (3−√5)/2 limits), but this is a consistency argument, not a proof of correctness.
- The canonical-form code was checked only through the class counts above.
- Nothing here bears on the 2026 results of Aires, ACPP or Haqi. Those are asymptotic or large-width statements outside this range.

## Reproducing

```
cd tools
python verify_known_values.py        # sections 1 and 2, about 1 minute
python verify_fib_window.py          # central-window table
python enumerate_small.py 7 2        # n = 2..7, about 40 seconds
python enumerate_small.py 8 8        # n = 8 only, about 26 minutes
python find_14_39.py                 # the width-3 poset, about 40 seconds
```

Requires Python 3 and no third-party packages.

