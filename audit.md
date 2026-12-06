# Audit of `literature_review.md`

Each claim in the review is graded by the strongest check it received.

| Code | Meaning |
|---|---|
| **A** | Checked against the full text of the primary source (downloaded to `raw/papers/`). |
| **B** | Checked against the abstract, publisher page or search snippet of the primary source. |
| **C** | Reported only by a later source (survey, Wikipedia, citing paper). I did not see the primary source. |
| **D** | Reproduced by my own exact computation (`tools/`, results in `verification.md`). |
| **E** | My own inference. The review labels these as inference. |

## Corrections made during the audit

1. **Date.** The review said "Compiled 1 Dec 2026". I invented that date. It now says it is based on sources dated up to late 2026.
2. **Saks height-gap bound.** The review claimed the 0.8657 constant "caps any improvement" and gave "a bound on δ". The survey states no bound on δ. The text now says so.
3. **Cross-product conjecture.** The review said progress was "further progress" without detail. The 2023 paper proves only a weak version (factor 1/2+ε) and disproves a generalized version. Text updated.
4. **Karzanov–Khachiyan.** The review had attributed a 1/e² proof to "Linial and Saks". The Aires–Kahn reference list shows it is Karzanov–Khachiyan (1991). Fixed.
5. **Refereed status.** The review said none of the 2026 results had been refereed. OpenAlex shows an arXiv-only record for ACPP, Aires, both Aires–Kahn papers, Haqi, Gupta and Virtanen, and a published version only for Dolores-Cuenca et al. The text now says that this is weak evidence, since OpenAlex can lag.
6. **Fredman's date.** Sources disagree (1974, 1975, 1976). The review now says so instead of picking one.
7. **Gupta's 37/106.** The review gave ≈ 0.3491. The exact value is 0.349056. It also now says this comes from a ten-element ladder, and that all 128 order-14 classes at 1/3 have width two.
8. **Displacement idea.** The review's description of ACPP's displacement argument was loose. Rewritten from the paper's text.
9. **Bibliography.** `citation_graph_bibliography.csv` now has a `tier` and a `tier_basis` column (1 = about the conjecture or linear-extension inequalities, 2 = sorting applications, 3 = other). Keyword rules were applied first, then 20 manual overrides, all listed in the script output.

## Claim-by-claim

### Section 1: the statement

| Claim | Grade | Note |
|---|---|---|
| Definition of δ(P); conjecture says δ ≥ 1/3 | A | ACPP §1.1, survey §13.1 |
| The poset {a<b, c} has δ = 1/3 | A, D | Computed exactly: P[a<c] = 2/3 |
| Ordinal sums of that poset and singletons also have δ = 1/3 | A, D | Computed for several sums up to n = 9. Also checked exhaustively for n ≤ 8 (`verification.md`). |
| Origin: Kislitsyn 1968, Fredman, Linial 1984 | A | ACPP, Aires–Kahn, survey. Dates disagree, noted in review. |

### Section 2: proven general bounds

| Claim | Grade | Note |
|---|---|---|
| Kahn–Saks 3/11 via Alexandrov–Fenchel | B, A | ACM and Springer abstract. ACPP and survey describe the method. |
| Kahn–Linial 1/(2e), Brunn–Minkowski with Grünbaum-type argument | A | Survey §13.2 |
| Karzanov–Khachiyan 1/e² | A | Aires–Kahn text and reference list ([21] and [18]) |
| BFT (5−√5)/10 using a special case of the cross-product conjecture and Ahlswede–Daykin | B, A | Springer abstract. ACPP §1.1. |
| ACPP improvement ε > 3^(−3^(16×10^18)) | A (blog), B | The number appears in Pak's blog post, not in the paper. The paper omits ε and says it is "microscopically small". |

### Section 3: the infinite barrier

| Claim | Grade | Note |
|---|---|---|
| Fibonacci poset definition and δ = (5−√5)/10 in the limit | A, D | ACPP §1.3. Reproduced: middle pair → 0.27639. |
| End pairs reach (3−√5)/2 ≈ 0.382 | A, D | Reproduced: 0.38197 for m ≥ 7. |
| Best pair in a central window converges to 0.2764 | D | Not stated this way in the paper. My check: gap to 0.276393 is +0.000000 at m = 22. |
| Three-case split and the three bounds | A | ACPP Theorems 1.3, 1.4, 1.5 |
| Small-range gain η_D = (D+1)^(−3(D+1))/12 | A | ACPP Theorem 1.3 |
| Large width gives δ > 1/e − 10^(−100) | A | ACPP Theorem 1.4 |
| Case 3 comes from Aires–Kahn October 2025 | A | ACPP calls it [AK25b, Thm 1.6]. I confirmed Theorem 1.6 in that paper. |
| Tools: Lovász–Vempala, Shepp's XYZ, Haqi–Kahn ideal inequality | A | ACPP §1.4 |
| "Would be astonished" quote | A | ACPP §7.4 |
| "Smallest possible contribution" and "major AI assistance" (Pak's blog) | A | Blog text |
| No refereed publication found | C | OpenAlex only shows the arXiv version. Weak evidence. |
| "Rutgers seminar listing" | B | Search snippet only |

### Section 4: proven classes

| Claim | Grade | Note |
|---|---|---|
| Items from survey Theorem 13.2 (width two, symmetry, semiorders, height two, Friedman's three classes, 5/6-thin, N-free and series-parallel, skew Young diagrams, forests) | A | Survey §13.1 list, checked item by item |
| Olson–Sagan: Boolean, set-partition and subspace lattices, some dimension-2 posets | B | Abstract |
| ≤ 11 and ≤ 13 elements | A, C | Gupta's text for the ≤ 13 and De Loof attribution. Peczarski's 11 is from his abstract (B). |
| ≤ 14 elements | A | Gupta's full text. Not re-run. |
| Almost all posets (gold partition conjecture) | B | Peczarski 2006 abstract states it for the gold partition conjecture. The step to 1/3–2/3 follows from the implication (stated in Wikipedia, grade C). |
| Greedy extension result for N-free | B | Abstract |
| Friedman 1993 on posets with few relations | B | Abstract |

### Section 5: related conjectures

| Claim | Grade | Note |
|---|---|---|
| Kahn–Saks conjecture and its statement | A | Aires–Kahn §1, survey Conj. 13.4 |
| Survey says Kahn–Saks matters more than 1/3–2/3 | A | Survey conclusion |
| Komlós 1990 | A (as reported) | Primary paper not seen. Aires–Kahn text and survey describe it. Grade C for the exact hypothesis. |
| Aires–Kahn 2025 results | B, A | Abstract. Intro read. |
| Aires 2026 claims the full conjecture | A | Abstract and Theorem 1 in full text. ACPP cites it as resolved. Not checked by me. |
| Cross-product conjecture: width two proven, weak version for all posets, generalized version disproved, survey believes false for width three | B, A | Both abstracts. Survey conclusion. |
| Gold partition definition (t0 ≥ t1+t2) | C | Wikipedia only. Peczarski's paper not seen. |
| Dolores-Cuenca et al. | B | Abstract and journal reference |
| Chen 0.3489; Sah 0.348843 and 0.33876 | A | Abstracts and Sah's full text |
| "Peczarski's data suggested 0.348843 optimal" | A | Sah's abstract |
| Gupta's gap statement and 37/106 | A | Gupta's full text. Not re-run. |
| 14/39 as the smallest known value for width three | C → D, **superseded** | Reported by Wikipedia and the survey. Reproduced: a 7-element width-3 poset has δ = 14/39, and nothing lower exists among width ≥ 3 posets up to n = 9. **But a 10-element width-3 poset has δ = 6/17 < 14/39** (verified three ways, `results_phase1.md` 5.3), so "smallest known" is outdated or narrower than I read it. I did not find 6/17 stated in the sources I searched. |
| Eppstein antimatroids | B | Abstract |
| Gaetz–Gao Weyl groups | B | Abstract |
| Saks height-gap conjecture, ϑ ≈ 0.8657 | A | Survey §13.4. The implication for δ is not stated and is not claimed. |
| Haqi gap ≤ 2·width − 1 | B | Abstract. Aires–Kahn introduced gap(P): confirmed in their text. |
| Sorting probability results (Young diagrams, Catalan posets) | B | Abstracts |

### Section 6: computation

| Claim | Grade | Note |
|---|---|---|
| Gupta's totals, core-hours, 128 classes, sequence a(n) | A | Full text |
| a(n) sequence matches small n | D | My enumeration reproduces 1, 2, 3, 5, 8 classes at n = 3 to 7 (`verification.md`) |
| #P-completeness | B | Abstracts |
| I have not re-run Gupta's code | stated | |

### Section 7: why it is open

| Claim | Grade |
|---|---|
| Items 1, 2 (infinite barrier, shrinking gain) | A |
| Item 3 (Saks route) | A for the facts, E for any consequence |
| Item 4 (cross-product) | B, A, with an explicit inference flagged |
| Item 5 (no structure beyond width two) | A for Aigner via ACPP §7.3. Gupta's data supports it up to 14. |
| Item 6 (tight case is rigid) | E, labelled |
| Item 7 (computation limit) | A |
| Item 8 (community view) | A |

### Section 8: chronology

Dates are taken from the papers' own reference lists and abstracts, with the Fredman disagreement noted. Individual dates in 1987–93 come from the survey and ACPP (grade A/C). Not independently verified against the original papers.

### Section 9: AI disclosures

All quotes were checked in the full text of the respective paper (grade A): ACPP "Use of AI", Aires "AI Usage", Haqi acknowledgements, Gupta's acknowledgement, and Pak's blog.

## What was not checked

- No proof in any 2025–26 preprint was verified. I did not run Gupta's code.
- Primary sources behind a paywall (Kislitsyn, Linial, Kahn–Saks, Brightwell–Wright, Peczarski, Friedman, Brightwell 1989 and others) were not read. Grade B or C for those.
- Section 10 items were not read beyond their abstracts or titles.
- Coverage of the literature: not provably complete (stated in the review).


## Updates after phase 1 (`results_phase1.md`)

New claims in the review's section 11 and their grades:

| Claim | Grade | Note |
|---|---|---|
| Every poset with n ≤ 12 has δ ≥ 1/3; classes at 1/3 are 1, 2, 3, 5, 8, 12, 18, 27, 40, 59 and all are S/T ordinal sums | D | Exhaustive. nauty counts equal OEIS A000112 (checked against OEIS through n = 14). Reproduced identically on rebuilt binaries for n = 9, 10, 11. The n = 12 run was not repeated. |
| Non-sum minima 6/17, 37/106, 20/57, 97/277 at n = 9 to 12 | D, and equal to Gupta's Table 1 (A) | |
| BFT-triple lemmas of ACPP section 2 hold on 31,437,032 triples | D | Tests consequences, not proofs. (2.5) uses long double with a 1e-15 tolerance. |
| ACPP's proof constants are far below observed values | D | Applies to real posets with n ≤ 11. The proof argues about hypothetical near-extremal posets, so this is a statement about the proof's lossiness only, not about what could be proved. |
| Width-2 minima 166/475, 665/1898, 1304/3737 at n = 15, 16, 17 | D | Exhaustive over a parametrisation validated for n = 6 to 14 against two independent routes. I did not find them in the literature I read. |
| Width-3 value 6/17 at n = 10 | D | Verified by the DP, by brute force over 10! permutations, and by definition-level width and ordinal-sum tests. |
| Annealing to n = 30 finds nothing below 1/3 or below β | heuristic | Upper bounds only. For 6 of 16 values of n a wider cap did worse than a narrower one, so those cells are search failures. |
| Review section 4 / earlier text saying the result "may be known" | E | I have not exhaustively searched for the new width-2 and width-3 values. |

Corrections found while writing phase 1: the "14/39" row above; and, in my first draft of `results_phase1.md`, a gap stated as "5 to 35 orders of magnitude" (the correct range is about 2 to 3 orders at D = 2 up to more than 30 at D = 10, depending on the constant), an n = 14 cost estimate that was off by about two orders of magnitude, an n = 13 estimate that was too low, and a misleading speed comparison. All were corrected before finishing.

## Updates after Track D (`results_trackD.md`)

| Claim | Grade | Note |
|---|---|---|
| The cross-product conjecture has no violation among posets with at most 9 elements (241,614,212 instances) | D | Exhaustive and exact. Checked by `cpc_crosscheck.py`: every counter for n = 5 and 6 recomputed by brute force over permutations, all identical. |
| Theorems 1.4 and 1.7 of arXiv:2306.09240 hold on all instances, n ≤ 9 | D | Consequences of proved theorems; used to test the code. |
| CPC1 and CPC2 fail on many small posets, including width ≤ 2 | D | Smallest: 5 elements, width 2, verified by an independent brute-force script. |
| This contradicts Corollary 7.3 of arXiv:2306.09240 as I read it | D for the example, **E** for the explanation | The explanation (a positive-index theorem used at a negative index) comes from reading the two papers, not from checking proofs. I may be missing a hypothesis. Authors not contacted. |
| Annealing to n = 16 finds no CPC violation | heuristic, weak | The ratio is capped at exactly 1, so the search has no gradient at its ceiling. It did find CPC1 failures in every cell. |
| Survey's remark that (9.10) fails for width three | superseded as a test target | Its failures come via a negative index (Prop 7.2). The positive-index version had zero violations at every width up to n = 9. In an earlier draft of `cpc.cpp` I had wrongly required it to fail; that was corrected before any result was reported. |
