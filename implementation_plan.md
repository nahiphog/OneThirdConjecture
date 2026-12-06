# Implementation plan: follow-on work on the 1/3–2/3 conjecture

**Status: Tracks 0, A, B, C and E executed (`results_phase1.md`); Track D executed later at your request (`results_trackD.md`).** Track F (optional) was not run. Decisions taken: all recommended tracks approved; 8 cores for several hours approved; nauty approved (Apache-2.0, license checked); output as Markdown and CSV. Deviations from this plan are listed in `results_phase1.md` section 2: steps 1 to 4 ran as one batch rather than stopping after each, Track A reached n = 12, and Track B changed shape once the proof's structure was clear. The original plan text follows unchanged.

---

*Original plan, written before any code existed:*

Status: **proposed, not started.** Nothing in this plan has been run. It needs your decisions on scope and compute (section 9).

## 1. Assumptions and framing

- I read "implementation plan based on your latest findings" as: what to build and run next, given the literature review (`literature_review.md`), the audit (`audit.md`) and the computations (`verification.md`). If you meant something else, for example a plan for the Last Flap game, say so and I will redo this.
- **No track in this plan can be expected to prove or disprove the conjecture.** Every piece of evidence found so far says it is true. Success here means reproducible, independently checked data, and a clear statement of what was and was not covered.
- This work stays inside `OneThirdConjecture/`. It does not touch the Last Flap project files. I will not commit, push or send anything anywhere.

## 2. What the findings imply

| Finding | Consequence for the plan |
|---|---|
| Every known poset with δ = 1/3 is an ordinal sum of singletons and the 3-element poset. Confirmed by me for n ≤ 8, and by Gupta for n ≤ 14. | The interesting question is the gap above 1/3 and the structure of the minimizers among non-sums (Gupta's Questions 16 and 17). |
| The only independent check of the n ≤ 14 census is the same author's second program. His own AI-assisted preprint is unrefereed. | A second implementation reaching n = 11 or 12 has real reproducibility value, even though it adds no new theorem. |
| The proven small-range gain over 0.2764 is (D+1)^(−3(D+1))/12, which is microscopic. | Compute how far the true minimum is from this bound. This shows how much slack the method has. |
| The survey suspects the cross-product conjecture fails at width three, and its authors' searches found nothing. | A concrete, testable search target. Note that a failure would **not** refute 1/3–2/3, because BFT used only the proven case a = b = 1. |
| Width ≥ 3 minima: 14/39 at n = 7. Non-sum minima follow Peczarski's broken-rung ladders from n = 9 to 14. | Large structured posets (n of 15 to 30, width ≤ 4) can be searched with the same ideal-lattice method, and the search validated against known values. |
| The 2026 results are unrefereed preprints that may be revised. | A cheap monitor so the review does not go stale. |
| Gupta's n = 14 run took 5,103 core-hours for the census and 1,694 for the Gold Partition pass. On this machine (8 cores) that is about 27 and 9 days of continuous use. | Re-running n = 14 is out of scope. The reachable frontier here is about n = 11 to 12. |

## 3. Scope

**In scope (tracks):**

| Track | What | Recommended |
|---|---|---|
| 0 | Fast, tested C++ core and test harness | Required by A to D |
| A | Independent exhaustive census, n = 9 up to 11 (12 if benchmarks allow) | Yes |
| B | Measure the slack in the ACPP small-range bound | Yes |
| C | Structured search for small-δ posets at n = 15 to 30, width ≤ 4 | Yes |
| D | Cross-product conjecture counterexample search | Optional |
| E | Literature monitor | Yes |
| F | Annotated walkthrough of the ACPP proof | Optional |

**Out of scope:** attempting a proof, formal verification in Lean, re-running Gupta's n = 14 census, general-purpose poset software, and anything outside this folder.

## 4. Environment

Measured on this machine: 8 logical cores, 7.8 GB RAM, g++ (WinLibs, MinGW) and Python 3.13 present, Node present. No nauty tools on PATH.

- Poset generation up to isomorphism needs `genposetg` from [nauty](https://users.cecs.anu.edu.au/~bdm/nauty/) (Gupta used 2.9.1). Plan: download and build from source. **Check the license before use.** If building under MinGW fails, fallbacks are WSL (if present) or my own orderly generator (feasible to n = 9, too slow beyond).
- Exact arithmetic: `unsigned __int128` with explicit overflow checks. Since e(P) ≤ n!, and 34! < 2^128, counts are safe for n ≤ 34. Python big integers are used for cross-checks.
- RAM limit: stream results, never hold all posets in memory. n = 12 has about 1.1 billion classes (to confirm against OEIS A000112).

## 5. Architecture

```
OneThirdConjecture/
  code/
    cpp/
      ideal_dp.hpp      counts via order-ideal DP: total, all-pair counts, layers
      balance.hpp       delta, best pair, ordinal-sum test, width, range (max #incomparable)
      census.cpp        read genposetg output (sharded), write per-shard aggregates
      search.cpp        local search over fixed-width posets (Track C)
      cpc.cpp           F_xyz(a,b) and the cross-product test (Track D)
    py/                 reference implementation (the existing tools/ code, unchanged) and aggregators
    tests/              golden files, property tests, differential tests
  data/
    MANIFEST.md         parameters, tool versions, SHA-256 of every output file
    census/ search/ cpc/
  tools/                existing data-collection scripts (unchanged)
```

Design rules: exact integers only in decisions; shard by residue (`res/mod`) so runs can be stopped and resumed; every output records the command line, tool versions and seed.

## 6. Tracks in detail

### Track 0: core library and test harness (gate for everything else)

**Build:** C++ port of `tools/enumerate_small.py` and `tools/balance.py` (ideal-lattice DP, all pair probabilities in one pass, ordinal-sum test via single-ideal layers, width, range π(P)).

**Tests (all must pass before any data is trusted):**
1. Golden tests: reproduce `raw/enumerate_n2_7_output.txt` and `raw/enumerate_n8_output.txt` row by row, including the class counts 1, 2, 3, 5, 8, 12 and the values 14/39 and 16/45.
2. Counts: labelled posets 2, 7, 40, 357, 4824, 96428, 2800472 (OEIS A006455). Fibonacci posets F_m with extension counts 3, 8, 21, …, 121393.
3. Property tests on random posets: δ(P) = δ(dual of P); δ is invariant under relabelling; δ(P ⊕ Q) = max(δ(P), δ(Q)) for ordinal sums.
4. Differential tests: 10,000 random posets per n from 5 to 12, C++ against the Python reference, and against brute-force enumeration of permutations for n ≤ 8.
5. Overflow: a deliberate case near n = 34 must trip the guard rather than wrap.

**Benchmark:** measure microseconds per poset for n = 8 to 11. This replaces the guesses in section 7.

**Done when:** all tests pass and the benchmark is recorded in `data/MANIFEST.md`.

### Track A: independent census to n = 9 to 11 (12 if affordable)

**Method:** `genposetg` for each n; shard over 8 cores; for each poset compute δ exactly. Keep only: the global minimum, the count of classes at exactly 1/3 (with a check that each is an ordinal sum of the 1- and 3-element posets), the smallest value above 1/3, the minimum among non-sums, the minimum among width ≥ 3, and every **non-sum** poset with δ < 0.36 (as a canonical string). Ordinal sums with a low-δ component are only counted, not stored, since their number grows quickly and they add no information beyond their components.

**Acceptance (all derived from Gupta's published tables, checked by me against his text):**

| n | classes at 1/3 | min over non-sums |
|---|---|---|
| 9 | 18 | 6/17 |
| 10 | 27 | 37/106 |
| 11 | 40 | 20/57 |
| 12 | 59 | 97/277 |

Also: the number of unlabelled posets per order matches OEIS A000112; the smallest value above 1/3 at n = 9 is 6/17, and at n = 10 is 37/106 (my derivation from the non-sum minima, since an ordinal sum inherits the larger component δ). Any mismatch means a bug in my code, in Gupta's, or in my reading, and I stop and resolve it before continuing.

**Deliverable:** `data/census/` plus an update to `verification.md`.

### Track B: slack in the ACPP small-range bound

**Question:** ACPP prove δ(P) > C_BFT + (D+1)^(−3(D+1))/12 when every element is incomparable to at most D others. How large is the true minimum of δ over posets with range ≤ D?

**Steps:**
1. Read ACPP §3 and §4 and extract the exact intermediate statements, including the inequality of the form δ(P) ≥ C_BFT + M/6, where M is the maximum absolute displacement (the proof text near line 835 of the downloaded paper). I will not code them from memory.
2. Using Track A data, tabulate for each D the minimum δ over non-chains with π(P) ≤ D and n ≤ 11.
3. For each poset, compute M and test the extracted inequality directly.

**Acceptance:** every poset satisfies the published bounds. A violation would be either my bug or a paper error, and gets triple-checked before anything is reported.

**Deliverable:** a table in `verification.md` and a short note on what it says. Expected outcome: the true minima are far above the proven bound, which quantifies the weakness of the method. This is a hypothesis, not a result.

### Track C: structured search at n = 15 to 30

**Why:** exhaustive search stops near n = 12, but low-δ posets known so far have small width, and for width w the ideal lattice has at most about (n/w + 1)^w elements. That is 1,331 for w = 3, n = 30, so exact δ is cheap.

**Method:** represent a poset as w chains plus cross relations (Dilworth). Local moves add or remove one relation and re-close transitively. Objective: minimize δ among non-ordinal-sums. Use simulated annealing with restarts, and a tabu variant for comparison. Also include seeded families: Peczarski's broken-rung ladders and Sah's T_n family.

**Validation first:** the search must rediscover Gupta's non-sum minima at n = 9 to 14 (6/17, 37/106, 20/57, 97/277, 157/448, 254/725) and the 7-element 14/39 within a fixed budget. If it does not, the search is not trusted at larger n.

**Then:** run n = 15 to 30 for width 2, 3, 4. Record the best δ found per (n, width) and the coverage (number of distinct posets evaluated, restarts, seeds).

**Questions this can inform:**
- Does the non-sum minimum keep following the ladder family toward Sah's limit 0.348843, or does anything go lower?
- Does width ≥ 3 stay at or above 14/39, as the Kahn–Saks width conjecture's weaker form suggests?
- Does anything go below 1/3? (Almost certainly not. A hit would be verified by exact recomputation in Python and brute-force extension counting where n allows.)

**Honest limit:** a negative result from a heuristic search is weak evidence and will be reported with its coverage, never as support for a theorem.

### Track D (optional): cross-product conjecture search

**Statement (survey Conjecture 9.12):** for distinct x, y, z let F(a, b) be the number of linear extensions with f(y) − f(x) = a and f(z) − f(y) = b. The conjecture says F(a+1, b) · F(a, b+1) ≥ F(a, b) · F(a+1, b+1). Known true: a = b = 1 (BFT 1995), width two (Chan–Pak–Panova), and the weak version with factor 1/2 + ε.

**Method:** a DP over ideals that also tracks the positions of x, y, z. Exhaustively test all posets for n ≤ 9 (and 10 if cheap), all ordered triples and all (a, b). Then run targeted width-3 and width-4 searches up to n of about 16.

**Verification protocol for any hit:** recompute with Python big integers, then brute-force the extensions for n ≤ 10. Only after both agree is it a counterexample.

**Scope reminder:** a counterexample would be interesting, but would say nothing about 1/3–2/3, because only the case a = b = 1 is used there.

### Track E: literature monitor

**Build:** a script that re-queries the arXiv API and OpenAlex for works citing the 20 core papers and for title keywords, compares to the stored snapshot, and logs new items, new journal versions (for example ACPP, Aires, Gupta), and any withdrawal or revision notes.

**Constraint:** OpenAlex's anonymous quota is shared and small. A free API key would help but needs your email confirmation, so I will not request one without your say-so. Without it the monitor uses fewer calls.

**Deliverable:** `tools/monitor.py` and `monitor_log.md`. Run on demand.

### Track F (optional): annotated ACPP walkthrough

A written guide to the proof of Theorem 1.2: the three cases, the displacement idea, which lemmas use which inequality, and where AI assistance is disclosed (Lemmas 4.2 and 6.4). Each step marked with my confidence. It explains the argument, and I would not claim to have verified it.

## 7. Effort and compute (estimates, replaced after the Track 0 benchmark)

| Track | My effort | Compute | Notes |
|---|---|---|---|
| 0 | moderate | minutes | Gate |
| A to n = 10 | small | minutes to under an hour | 2.57 million classes |
| A, n = 11 | small | assumed 10 to 100 µs per poset: roughly 1 to 10 core-hours (about 10 to 80 minutes on 8 cores) | 46.7 million classes |
| A, n = 12 | small | same assumption: roughly 3 to 30 core-hours per 1.1 billion classes (0.4 to 4 hours on 8 cores), possibly more for posets with many ideals | Decide after benchmark |
| B | small | negligible | Uses Track A data |
| C | moderate | hours | Budget set during validation |
| D | moderate | hours | Optional |
| E | small | negligible | |
| F | moderate | none | Optional |

The per-poset cost is an assumption. Python managed about 1,800 labelled posets per second, and I am assuming a hundredfold or larger gain in C++. I have not measured it.

## 8. Risks

| Risk | Likelihood | Mitigation |
|---|---|---|
| nauty will not build under MinGW | Medium | Try WSL or a different compiler. Fall back to my own generator for n ≤ 9 and report that n = 10 and above is not reached. |
| Run time much longer than assumed | Medium | Benchmark first, shard by residue, stop and report the largest completed n. |
| My code has a bug that agrees with itself | Low to medium | Independent anchors: OEIS counts, Gupta's tables, the 14/39 value, Fibonacci counts, property and differential tests. |
| A "counterexample" appears | Very low | Treat as a bug until two independent recomputations and brute force agree. |
| Gupta's numbers are wrong and mine disagree | Low | Stop, find the cause, report the discrepancy with evidence. Do not pick a side without a third check. |
| Literature changes (revisions, withdrawals) | High over time | Track E, plus re-reading the cited statements before any final report. |
| Scope creep | Medium | Tracks approved individually. Each has its own acceptance test. |

The same caveat applies to my work as to the AI-assisted papers I reviewed: I wrote this code and I can be wrong. The tests above are the defence.

## 9. Decisions I need from you

1. **Tracks:** approve all recommended tracks (0, A, B, C, E), or choose a subset. D and F are optional.
2. **Compute budget:** are several hours of heavy use of all 8 cores acceptable, possibly overnight? If not, I stop at n = 10 or 11.
3. **Third-party code:** may I download and build nauty (check the license first)? If not, Track A stops at n = 9.
4. **OpenAlex key:** do you want to supply an email for a free API key for Track E? Otherwise I use the anonymous quota.
5. **Deliverable format:** should results continue as Markdown plus CSV in this folder, or do you want something else (for example a PDF write-up)?

## 10. Proposed order

1. Track 0, then a go/no-go on benchmark numbers.
2. Tracks A (to n = 10) and E in parallel.
3. Track A extension (n = 11, then 12 if affordable), then B.
4. Track C validation, then the n = 15 to 30 runs.
5. Track D, if approved.
6. Final report: update `literature_review.md`, `audit.md` and `verification.md`, and re-read every cited statement that the new data touches.

Each step ends with a stop point where I report results and wait before starting the next.
