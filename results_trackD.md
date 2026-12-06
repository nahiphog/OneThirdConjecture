# Track D: the cross-product conjecture

Run as the first option from `results_phase1.md` section 9. Data: `data/cpc/summary.md`, `data/cpcsearch/`. Code: `code/cpp/cpc.cpp`, `code/cpp/cpcsearch.cpp`.

## 1. The statement

For distinct elements x, y, z of a finite poset, let F(a,b) be the number of linear extensions f with f(y) − f(x) = a and f(z) − f(y) = b. The cross-product conjecture (Felsner–Trotter; Conjecture 9.12 of the Chan–Pak survey) says

F(a+1,b) · F(a,b+1) ≥ F(a,b) · F(a+1,b+1) for all a, b ≥ 1.

It is proved for a = b = 1 (Brightwell–Felsner–Trotter 1995, the case their 0.2764 bound uses) and for posets of width two. A counterexample would **not** disprove the 1/3–2/3 conjecture, because that conjecture needs only the proved a = b = 1 case. The survey authors say they suspect the conjecture fails already for width three.

## 2. Result: no violation up to 9 elements

Exhaustive: every poset up to isomorphism, every ordered triple, every (a, b). Exact 128-bit integer arithmetic.

| n | posets | triples | CPC instances | **violations** | CPU s |
|---|---|---|---|---|---|
| 5 | 63 | 1,654 | 542 | **0** | 2 |
| 6 | 318 | 16,820 | 16,677 | **0** | 13 |
| 7 | 2,045 | 191,361 | 389,626 | **0** | 131 |
| 8 | 16,999 | 2,584,102 | 9,080,978 | **0** | 3,929 |
| 9 | 183,231 | 42,488,272 | 232,126,389 | **0** | 23,909 |
| total | | 45,282,209 | 241,614,212 | **0** | about 28,000 |

n = 4 has no instance with a nonzero right-hand side. The largest value of F(a,b)F(a+1,b+1) / (F(a+1,b)F(a,b+1)) is exactly 1 at every n ≥ 5, so equality occurs often and the inequality is tight. n = 10 was not run: at the cost I measured it would take several hundred core-hours.

## 3. How I know the code can see a failure

A null result means little unless the same code finds failures where they exist. Chan, Pak and Panova (arXiv:2306.09240) give related inequalities and say which hold:

| Statement | Status in that paper | What my run found |
|---|---|---|
| Theorem 1.7: at least two of CPC, CPC1, CPC2 hold for every poset, triple, k, ℓ | proved | 0 violations in all instances, n ≤ 9 |
| Theorem 1.4: F(k+1,ℓ)F(k,ℓ+1) ≤ 2kℓ(min{k,ℓ}+1)·n·F(k,ℓ)F(k+1,ℓ+1) when F(k,ℓ)F(k+1,ℓ+1) > 0 | proved | 0 violations |
| CPC1: F(k+2,ℓ)F(k,ℓ+1) ≤ F(k+1,ℓ)F(k+1,ℓ+1) | "false on infinite families" | fails: 7 instances at n = 5, 12.9 million at n = 9 |
| CPC2: F(k,ℓ+2)F(k+1,ℓ) ≤ F(k,ℓ+1)F(k+1,ℓ+1) | same | fails with identical counts |
| (9.10) with positive indices: F(a,b)F(c,d) ≤ F(c,b)F(a,d), a ≤ c, b ≤ d | proved for width two (CPP22a, Thm 1.6) | 0 violations at every width, n ≤ 9 |

Further checks of the program itself:

- `code/tests/cpc_crosscheck.py` recomputes every counter for n = 5 and 6 from scratch by brute force over all permutations, with no DP and no shared code. All nine counters are identical to the C++ program's.
- The joint distribution routine is tested against brute force in `tests.exe` (42 more checks).

## 4. A discrepancy with Corollary 7.3 of arXiv:2306.09240

That paper's Corollary 7.3 says CPC1 and CPC2 hold for posets of width two. My program finds failures at width two, and the smallest is a 5-element poset that I checked by an independent brute force (`code/tests/check_cpc1_example.py`):

- Poset: width 2, 5 elements, digraph6 `&DKOGO?`, closed relations 0<2, 0<3, 0<4, 1<2, 1<4, 2<4, 3<4. Triple (x, y, z) = (0, 2, 4).
- F(1,2) = 1, F(2,1) = 1, F(2,2) = 1, F(3,1) = 2, and the poset has 5 linear extensions.
- CPC1 with k = ℓ = 1 reads F(3,1)·F(1,2) ≤ F(2,1)·F(2,2), that is 2 ≤ 1, which is false.

Instances of CPC1 or CPC2 failing at width ≤ 2 (counting triple, k, ℓ): 14 at n = 5, 202 at n = 6, 2,148 at n = 7, 17,962 at n = 8, 130,058 at n = 9. Most involve triples that are not chains, so this is not a degenerate-case effect.

A probable cause, from reading the two papers (not from checking their proofs): the width-two theorem it relies on (arXiv:2104.09009, Theorem 1.6) is stated for indices k, ℓ, i, j ≥ 1. Proposition 7.2 of arXiv:2306.09240 turns a CPC2 failure into a failure of the generalized inequality using a **negative** index a = −k−1. A corollary that applies a positive-index theorem at a negative index would have this gap.

How firmly to take this: the brute-force example is unambiguous given the definitions I used, which are the paper's own (F, CPC1 as printed in its Theorem 1.7). What I cannot rule out is that the corollary carries a hypothesis I missed, for example a restriction on the position of x, y, z. Theorem 1.7 itself is untouched, and it is what the paper's main text uses. I have not contacted the authors. If the point stands, the consequence for the paper's Theorem 1.6 (generalized CPC fails "for an infinite family of posets of width three") is only that failure might already occur at width two for the all-integer version, which I did not investigate.

It also changes one thing in my own earlier material: the survey's remark that (9.10) "fails for width three" does not give a positive-index failure to test against, so I removed it as a validation target.

## 5. Targeted search at larger n (heuristic)

Simulated annealing over (poset of width ≤ w, triple), maximising ln of the CPC ratio. 8 seeds × 10 restarts × 20,000 steps for each of n = 9 to 16 and width caps 3 and 4: about 25 million evaluations in total, 0 violations. In every cell the search also found CPC1 failures on 8 of 8 seeds, so it can find failures that exist.

**Weak evidence only.** The CPC ratio has maximum exactly 1 (equality is common), so the search climbs to 1 at once and has nothing to guide it beyond that. It would find a violation only by landing on one. The exhaustive result for n ≤ 9 is the stronger statement.

Output: `data/cpcsearch/summary_n9-16.md`.

## 6. What this shows and does not show

- Shown: the cross-product conjecture holds for every poset with at most 9 elements, every triple and every (a, b). That agrees with its being true, and with the survey authors' remark that their own computer experiments found no counterexample.
- Not shown: anything about posets with 10 or more elements, and anything about the survey authors' suspicion that width three fails. A counterexample, if one exists, is probably larger than 9 elements or requires specific structure.
- Even a violation would leave 1/3–2/3 untouched (section 1).

## 7. Reproducing

```
cd code
powershell -File build.ps1 cpc cpcsearch
powershell -File run_tool.ps1 -Tool cpc -Ns "4,5,6,7,8,9" -Shards 8
python py\aggregate_cpc.py
python tests\cpc_crosscheck.py 5 ; python tests\cpc_crosscheck.py 6
python tests\check_cpc1_example.py "&DKOGO?" 0 2 4 1 1
python py\cpcsearch_batch.py 9 16 "3,4" 8 20000 10 3
```

Time on 8 cores: n = 9 took about 65 minutes, the search batch about 10 minutes.
