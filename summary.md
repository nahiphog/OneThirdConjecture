# Why the 1/3–2/3 conjecture is still open

> Short version from the first pass, based on Wikipedia only. The broader search is in `literature_review.md`, which supersedes it where they differ. `audit.md` grades each claim there, and `verification.md` reports exact computations that reproduce the key numbers (Fibonacci-poset limits, all posets up to 8 elements). `results_phase1.md` extends those to a full census of all posets up to 12 elements, exhaustive width-2 results to 17 elements, and tests of the ACPP lemmas. Main updates: the Kahn–Saks width conjecture is now claimed proven in a preprint (Aires, 2026), and the 2026 ACPP paper explains the finite/infinite barrier in detail.

Source: https://en.wikipedia.org/wiki/1/3%E2%80%932/3_conjecture (fetched for this note). I did not check the cited papers. Claims below are as reported on that page.

## The statement

Take a finite partial order P that is not a total order. Look at all its linear extensions (total orders consistent with P). The conjecture says some pair of elements x, y has x before y in between 1/3 and 2/3 of those extensions. Kahn and Saks defined δ(P) as the best balance achievable by any pair, so the conjecture says δ(P) ≥ 1/3 for every non-total P.

Sorting meaning: whatever comparisons are already done, there is always a next comparison that cuts the number of remaining possible orders to at most 2/3 of the current count.

## Why 1/3 cannot be improved

Three elements a, b, c with only a < b. Linear extensions: abc, acb, cab. Pair (a, c): a is first in 2 of 3. Pair (a, b) and (b, c) are worse. So δ = 1/3 here. Any series composition of such three-element pieces and single points has the same worst case, so the constant is tight. These are the only known extreme cases. Width-two extreme cases are proven to be only these.

## What is proven

| Result | Status |
|---|---|
| Width two, height two, series-parallel, N-free, semiorders, polytrees | True |
| Each element incomparable to at most 6 others | True |
| All posets up to 13 elements (a 2026 preprint reports 14) | True by computer search |
| Almost all posets as n grows | True (proportion tends to 100%) |
| General finite posets | Only δ(P) ≥ 1/2 − √5/10 ≈ 0.2764 (Brightwell–Felsner–Trotter, 1995) |

A 2026 preprint (Aires, Chan, Pak, Panova), as reported on the page, improves the general bound by a tiny ε. Later check: I opened the arXiv abstract and the paper's HTML (arXiv:2609.30888). The paper gives no explicit ε. Igor Pak's blog states ε > 3^(−3^(16×10^18)).

## Why it is still open

1. **The gap in the general bound.** The best proof gives about 0.276, not 0.333. Closing it needs a new idea, not just tuning.

2. **The known proof technique hits a wall.** The 1995 bound comes from geometric and probabilistic arguments about the order polytope (Brunn–Minkowski style, cross-product conjecture). Per the page, the bound is optimal for *infinite* posets, where the probabilistic definition of δ extends and examples with δ = 1/2 − √5/10 exist. So any proof that works equally for infinite posets cannot beat 0.276. A proof of 1/3 must use finiteness. The recent preprint's improvement is evidence of this finite/infinite separation, and it is a small step.

3. **Computation cannot settle it.** Counting linear extensions is #P-complete, even for the proportion with x before y. Exhaustive search only reaches about 13–14 elements, while the claim covers all sizes.

4. **Extremal structure is not understood.** The conjecture is tight, but the family of extremal posets is only characterized for width two. Kahn and Saks conjectured that only width-two posets reach 1/3 and that δ tends to 1/2 as width grows. The smallest known value at width three is 14/39 ≈ 0.359. A conjectured gap says any poset with δ ≠ 1/3 has δ ≥ 0.348843. Neither is proven, so there is no complete picture to induct on.

5. **Special cases do not combine.** Each solved class (width two, height two, series-parallel, N-free, semiorders, forests) uses structure specific to that class. General posets have none of it.

6. **Stronger statements are also open.** Peczarski's gold partition conjecture (two consecutive comparisons with t0 ≥ t1 + t2 in all four outcomes) would imply 1/3–2/3 and a log base φ sorting bound. It is proven only for restricted families such as 6-thin posets.

## Short version

The conjecture is easy to state and tight on a three-element example. It is proven for many structured families and for small and almost all posets. For arbitrary finite posets the best bound is about 0.276, the main known method cannot go past that on infinite posets, and counting extensions is too hard for search to cover all sizes. That leaves a proof needing finiteness-specific tools that nobody has found.

## Page notes

The fetched text dropped square roots (for example "1/2−5/10" for 1/2 − √5/10) and the value of ε. I restored the first from the known value ≈ 0.276. Later check: the 2026 arXiv identifiers (2609.30888, 2607.23926) resolve to real preprints with matching titles and authors.

