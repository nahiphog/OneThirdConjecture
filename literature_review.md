# 1/3–2/3 conjecture: literature review

Compiled from sources dated up to late 2026 (the newest arXiv ID I saw was 2611.29392, and I do not have a reliable current date). Scope: work on the 1/3–2/3 conjecture itself and on the closest related problems (Kahn–Saks conjecture, cross-product conjecture, gold partition conjecture, balance constants). Papers on sorting algorithms that only use the Kahn–Saks theorem are listed in the CSV but not reviewed here.

## How this was gathered, and what that means

- Web search for the conjecture and related terms.
- arXiv API: 13 keyword queries, 70 unique hits, most of them off-topic (for example "balanced pair" in algebra and physics). Raw data in `raw/arxiv_all.json`.
- OpenAlex citation graph: every paper citing 20 core works (Kahn–Saks, Linial, Brightwell–Felsner–Trotter, Peczarski, Zaguia, Sah, and others). This gave 171 distinct citing works, which are in `citation_graph_bibliography.csv`. Many are tangential, so the "cites_core_papers" column is the best relevance signal.
- Full text downloaded from arXiv: ACPP, Chan–Pak survey, Gupta, Sah, Aires (Kahn–Saks), both Aires–Kahn papers, and Haqi. I read ACPP's introduction and final remarks and the survey's section 13 and conclusion in full. For the others I searched for and read the passages behind specific claims. I did not read any proof in full. Abstracts only: everything else cited below. `audit.md` lists, claim by claim, which level of checking each statement received.
- Not accessed: paywalled originals (Kislitsyn 1968, Linial 1984, Kahn–Saks 1984, Brightwell–Wright 1992 and others), MathSciNet, zbMATH, Google Scholar, and any non-English sources. Statements about those papers come from abstracts or from later papers that cite them.
- Coverage is therefore broad but not provably complete. In particular, work that neither cites my core papers nor matches my arXiv keywords could be missing.

Nearly all of the 2025–2026 preprints below are unrefereed. Several disclose that AI models contributed ideas or proofs (details in section 9). I report the claims as stated by the authors and have not checked any proof.

## 1. The statement and why 1/3 is the right constant

For a finite poset P that is not a chain, let P[x<y] be the fraction of linear extensions placing x before y, and let δ(P) = max over pairs of min(P[x<y], P[y<x]). The conjecture says δ(P) ≥ 1/3. The three-element poset with one relation (a 2-chain plus an isolated point) gives exactly 1/3, so the constant cannot be raised. Series compositions of that poset and single points also give 1/3 ([ACPP](https://arxiv.org/abs/2609.30888), [Chan–Pak survey](https://arxiv.org/abs/2311.02743)).

Origin: Kislitsyn (1968), then independently Fredman and Linial (1984), all motivated by sorting with partial information. The sources disagree on Fredman's date: Wikipedia and the ACPP bibliography point to his 1976 paper (ACPP cites it as "Fre75"), Aires–Kahn say "circa 1975", and Pak's blog says 1974. Kislitsyn's date is also given as 1968 or 1969 in different papers. See the history in [Igor Pak's blog post](https://igorpak.wordpress.com/author/igorpak/) and the [Brightwell–Felsner–Trotter paper](https://link.springer.com/article/10.1007/BF01110378).

## 2. Proven general bounds (the "weak" direction)

| Year | Result | Authors | Method as reported |
|---|---|---|---|
| 1984 | δ(P) ≥ 3/11 ≈ 0.2727 | Kahn, Saks | Alexandrov–Fenchel inequalities on order polytopes ([abstract](https://link.springer.com/article/10.1007/BF00565647)) |
| 1991 | δ(P) > 1/(2e) ≈ 0.184, easier proof | Kahn, Linial | Brunn–Minkowski and a Grünbaum-type argument ([Chan–Pak survey, §13.2](https://arxiv.org/abs/2311.02743)) |
| 1991 | δ(P) > 1/e² ≈ 0.135, independent easier proof | Karzanov, Khachiyan | Same Grünbaum-type idea, as reported in [Aires–Kahn](https://arxiv.org/abs/2509.11549) (their refs 18 and 21) |
| 1995 | δ(P) ≥ (5−√5)/10 ≈ 0.2764 | Brightwell, Felsner, Trotter | Kahn–Saks machinery plus a special case of the cross-product conjecture, proved with Ahlswede–Daykin ([abstract](https://link.springer.com/article/10.1007/BF01110378)) |
| 2026 | δ(P) ≥ (5−√5)/10 + ε, with ε > 3^(−3^(16×10^18)) | Aires, Chan, Pak, Panova | see section 3 ([arXiv:2609.30888](https://arxiv.org/abs/2609.30888)) |

The ε is stated in [Pak's blog post](https://igorpak.wordpress.com/author/igorpak/). The ACPP paper itself says the constant is explicit but "microscopically small" and omits its derivation.

## 3. The infinite barrier, and what the 2026 paper did

This is the main reason the problem stayed at 0.2764 for 31 years.

- The BFT argument also works for infinite posets, and for those it is sharp. The infinite Fibonacci poset (x_i < x_j iff j−i ≥ 2, from Brightwell 1988) has δ exactly (5−√5)/10. Each element is incomparable to only two others.
- In finite truncations of that poset, the pairs near the two ends are much better balanced (about 0.382), and a pair in the middle is only about 0.276. As the truncation grows, the good pairs move off to infinity. A proof of 1/3 therefore has to use finiteness, and before 2026 no known tool distinguished finite from infinite ([ACPP §1](https://arxiv.org/abs/2609.30888)).
- ACPP's tool is the displacement of an element, meaning how far its expected position in a random linear extension is from its rank in the height ordering. They pick the triple of elements in the BFT argument so that one element attains the maximal absolute displacement M. In the Fibonacci truncations F_m the displacement of every element goes to 0 as m grows, but M stays bounded away from 0, so M detects the boundary effect that disappears in the infinite limit. M in turn has a positive lower bound depending only on the range, which is why the range assumption appears.
- The proof splits posets into three classes:
  1. Small range (every element incomparable to at most D others): δ > 0.2764 + (D+1)^(−3(D+1))/12. The gain shrinks to 0 as D grows.
  2. Large width: δ > 1/e − 10^(−100), which is above 1/3, so the conjecture itself holds here. This uses Lovász–Vempala log-concavity estimates, Shepp's XYZ inequality and Haqi's proof of the Haqi–Kahn ideal inequality.
  3. Small width and large range: δ > 1/2 − ε, from [Aires–Kahn 2025](https://arxiv.org/abs/2510.26134).
- The authors say they "would be astonished" to see a full resolution and say new tools and fresh ideas are needed. Pak's blog calls the result simultaneously a breakthrough and the smallest possible contribution to a problem.
- Status: arXiv preprint (v2, 28 Oct 2026). The Rutgers seminar listing treats it as a talk topic. I found no refereed publication.

## 4. Special classes where the conjecture is proven

From the [Chan–Pak survey, Theorem 13.2](https://arxiv.org/abs/2311.02743) and the ACPP introduction, plus abstracts:

| Class | Source |
|---|---|
| Width two | Linial 1984. Aigner 1985 showed equality (δ = 1/3) in width two occurs exactly for ordinal sums of the 3-element poset and single points. |
| Posets with a symmetry (automorphism) | Ganter–Häfner–Poguntke 1987 |
| Semiorders | Brightwell 1989 |
| Height two | Trotter–Gehrlein–Fishburn 1992 |
| Min(P) larger than C·√n, very small height (no chain longer than about 2·log₂log n), and "dense" posets | Friedman 1993 |
| 5-thin | Brightwell–Wright 1992 |
| 6-thin (every element incomparable to at most 6 others) | Peczarski 2008 |
| N-free and series-parallel | Zaguia 2012 ([arXiv:1107.5626](https://arxiv.org/abs/1107.5626)) |
| Skew Young diagrams (Olson–Sagan 2018, [arXiv:1706.04985](https://arxiv.org/abs/1706.04985)), which also covers Boolean, set-partition and subspace lattices and some dimension-2 posets | Olson–Sagan 2018 |
| Cover graph a forest | Zaguia 2019 ([arXiv:1610.00809](https://arxiv.org/abs/1610.00809)) |
| Large width (new, via ACPP Theorem 1.4) | ACPP 2026 |
| Width bounded and range large (new) | Aires–Kahn 2025 |
| All posets with at most 13 elements | Peczarski 2006 reached 11. De Loof–De Baets–De Meyer 2010 reached 13. |
| All posets with at most 14 elements | Gupta 2026 preprint (section 6) |
| Almost all posets as n grows | Peczarski 2006 (via the gold partition conjecture) |

Related variants: a greedy-linear-extension version for N-free orders gives a 1/2 balanced pair ([Zaguia 2020](https://arxiv.org/abs/2002.11604)). Friedman's 1993 note shows the 1/3–2/3 property for posets with a sufficiently small number of relations ([abstract](https://doi.org/10.1137/0222007)).

## 5. Related conjectures and where they stand

**Kahn–Saks conjecture (δ → 1/2 as width → ∞).** Kahn–Saks proposed it in 1984, and it was open for 40 years. The Chan–Pak survey calls it more important than the 1/3–2/3 conjecture itself. Recent steps:
- Komlós (1990): δ → 1/2 when the number of minimal elements is n/s(n) with s(n) → ∞ (as described in [Aires–Kahn](https://arxiv.org/abs/2509.11549)).
- [Aires–Kahn 2025](https://arxiv.org/abs/2509.11549): δ → 1/2 when the width is Ω(n) or there are ω(log n) minimal elements, and δ ≥ 1/e − o(1) when width is ω(√n) or height is o(n).
- [Aires–Kahn Oct 2025](https://arxiv.org/abs/2510.26134): the conjecture implies a seemingly stronger statement, and large range plus bounded width gives balance.
- [Aires 2026, "Proof of the Kahn Saks Conjecture"](https://arxiv.org/abs/2609.30895): claims the full conjecture, with a 25-page preprint. ACPP cites it as resolved. Preprint, AI-assisted discovery, not refereed.

**Cross-product conjecture (BFT 1995).** A quadratic inequality on linear-extension counts. BFT proved the case needed for their bound. The general case is open. Proven for width two ([Chan–Pak–Panova, Trans. AMS 2022](https://arxiv.org/abs/2104.09009)). A 2023 paper by the same authors ([arXiv:2306.09240](https://arxiv.org/abs/2306.09240), Canad. J. Math. 2025) proves only a weak version for all posets, with a factor 1/2+ε where the conjecture needs 1, and disproves a generalized version of the conjecture. The [Chan–Pak survey](https://arxiv.org/abs/2311.02743) says they believe it is false already for width three and that large computer searches have not found a counterexample. My own exhaustive check (`results_trackD.md`) found no violation for any poset with at most 9 elements (241.6 million instances), and a heuristic search found none to 16 elements. I also found that Corollary 7.3 of arXiv:2306.09240 (CPC1 and CPC2 hold for width two) fails as I read it, on a 5-element width-two poset checked by brute force. A probable cause is that the width-two theorem it builds on is for positive indices only, while Proposition 7.2 uses a negative one. I have not contacted the authors and may be missing a hypothesis.

**Gold partition conjecture (Peczarski 2006).** In every non-chain poset there are two consecutive comparisons with t0 ≥ t1 + t2 in all four outcomes. This implies 1/3–2/3 and a log_φ sorting bound. Proven for width two, semiorders, ≤ 11 elements, 6-thin posets and almost all posets ([Peczarski 2006](https://link.springer.com/article/10.1007/s11083-006-9033-1), [2008](https://doi.org/10.1007/s11083-008-9081-9)). Preserved under lexicographic sums ([Dolores-Cuenca–Guzmán-Sáenz–Kim, Order 43 (2026)](https://arxiv.org/abs/2410.12494)). Reported through 14 elements by Gupta.

**Gap between 1/3 and the next balance constant.** Chen (2017) found posets with δ → 0.3489 ([arXiv:1709.05753](https://arxiv.org/abs/1709.05753)). Sah (2021) improved the family to δ → 0.348843 and proved width-two posets that are not ordinal sums of the extremal pieces have δ ≥ (−3+5√17)/52 ≈ 0.33876 ([arXiv:1811.01500](https://arxiv.org/abs/1811.01500)). Peczarski's ladders-with-broken-rungs data suggested 0.348843 is optimal. Gupta (2026) reports no balance constant between 1/3 and 37/106 ≈ 0.349056 through 14 elements. That value comes from a ten-element ladder padded with singletons, and it lies above Sah's limit 0.348843, which is a limit of an infinite family and is never attained by a finite poset. All 128 classes at order 14 with δ = 1/3 have width two, so the 14-element census confirms Aigner's characterization there and does not extend it to width three. The smallest known value for width three is 14/39 ≈ 0.359 (Saks 1985, as reported in the survey and on Wikipedia). I reproduced it, and then found it is no longer the smallest: a 7-element poset of width 3 with 39 linear extensions has δ = 14/39 exactly, and no poset of width ≥ 3 with at most 9 elements is lower, but a 10-element poset of width 3 has δ = 6/17 ≈ 0.3529 (verified three ways; see `results_phase1.md` section 5.3). The Wikipedia wording "smallest known value … 14/39" therefore looks outdated. I could not find 6/17 stated for width three in the sources I searched, and it may already be known (Gupta's census reports witnesses of width 2 or 3).

**Antimatroid generalization.** [Eppstein 2013](https://arxiv.org/abs/1302.5967): the conjecture is proposed for antimatroids and proved for convex dimension two, height two, antimatroids with an independent element, and some graph-search antimatroids. Computer search found no counterexample up to six elements. Berendsohn (2025, "Optimal Antimatroid Sorting") appears in the citation graph but I did not read it.

**Coxeter group generalization.** [Gaetz–Gao 2023](https://arxiv.org/abs/2005.09719): conjecture that the 1/3 bound holds in any finite Weyl group. Proven for weak-order intervals below fully commutative elements in acyclic Coxeter groups, and for generalized semiorders.

**Saks's conjecture on height gaps (1985).** Let η(P) be the smallest difference between the average positions (heights) of two incomparable elements. The Kahn–Saks proof rests on η(P) < 1, and a smaller upper bound on η would sharpen the balance bound. Saks (1985) built posets with η → ϑ ≈ 0.8657 and conjectured this is optimal, so the survey says this route has a limit. The survey does not say what balance bound that limit would give, and I have not worked it out ([Chan–Pak survey §13.4](https://arxiv.org/abs/2311.02743)). [Haqi 2026](https://arxiv.org/abs/2608.12678) proves gap(P) ≤ 2·width − 1 and constructs posets with large gaps. [Aires–Kahn 2025](https://arxiv.org/abs/2509.11549) introduced the gap parameter.

**Sorting probability (a related quantity).** The Chan–Pak–Panova papers study how small |P[x<y] − P[y<x]| can be made. Results for large Young diagrams ([arXiv:2005.08390](https://arxiv.org/abs/2005.08390)) and Catalan posets, δ = O(n^(−5/4)) ([arXiv:2005.13686](https://arxiv.org/abs/2005.13686)). Not the same as the balance constant, though both come from the same circle of ideas.

## 6. Computational verification

| Work | Reach | Notes |
|---|---|---|
| Peczarski 2006 | ≤ 11 elements | Gold partition conjecture, which implies 1/3–2/3 |
| De Loof–De Baets–De Meyer 2010 | ≤ 13 elements | Balance data and linear-extension majority cycles |
| Gupta 2026 ([arXiv:2607.23926](https://arxiv.org/abs/2607.23926)) | 14 elements | 1,338,193,159,771 unlabeled posets. 1,694 core-hours for the gold partition pass, 5,103 for the balance census. Exact integer arithmetic, independent recheck of extremal witnesses. |

Gupta also reports that exactly 128 classes at order 14 have balance exactly 1/3, all ordinal sums of singletons and the 3-element poset, counted by a(n)−1 with a(n) = a(n−1) + a(n−3). The paper is by an independent researcher and discloses extensive use of Claude Code and Codex. It is a preprint, and I have not re-run the code.

Counting linear extensions is #P-complete ([Brightwell–Winkler 1991](https://doi.org/10.1145/103418.103441)), including for height-two posets ([Dittmer–Pak 2020](https://doi.org/10.37236/8552)).

## 7. Why the problem is still open: evidence from the papers

1. **Finite versus infinite.** The best bound is sharp in the infinite limit, so any argument that does not use finiteness cannot reach 1/3. ACPP breaks the barrier only by a tiny amount, and only after splitting into three regimes.
2. **The small-range case gets worse as range grows.** The ACPP gain η_D = (D+1)^(−3(D+1))/12 goes to 0 as D grows, so the method does not scale. The proven 1/3 results for thin posets stop at 6-thin (Brightwell–Wright for 5-thin, Peczarski for 6-thin), and ACPP say those methods "break down" for larger D ([ACPP §1.3](https://arxiv.org/abs/2609.30888)).
3. **The Kahn–Saks route has a limit.** That route finds pairs whose average positions differ by less than 1. Saks's construction shows this difference can reach about 0.8657, so the survey says the route cannot be pushed arbitrarily far ([survey §13.4](https://arxiv.org/abs/2311.02743)). What bound on δ that implies is not stated there.
4. **Cross-product conjecture.** BFT needed only the special case a = b = 1. The general case is open, and the survey authors suspect it is false for width three. A 2023 paper by Chan, Pak and Panova proves only a weaker version for all posets and disproves a generalized version. (My inference: if the conjecture fails, a natural way to strengthen BFT's inequality is closed.)
5. **No structural theory of extremal posets.** Equality is characterized only for width two (Aigner 1985). Whether width ≥ 3 posets stay bounded away from 1/3 is conjectural. Gupta's data supports a gap up to 14 elements.
6. **The tight case is rigid.** (My inference, not a claim from the papers.) Every known poset with δ = 1/3 is an ordinal sum of singletons and the 3-element piece, so any proof must be exactly tight on those, which rules out lossy estimates.
7. **Computation covers 14 elements out of unboundedly many.** The number of posets grows super-exponentially, and counting extensions is #P-complete.
8. **Community view.** Pak's blog says that over seven years, every new tool the Chan–Pak–Panova program built was tested against this conjecture and failed. Chan and Pak write that they find Kahn–Saks more important and that both are "out of reach with existing technology" (survey, 2023). Those quotes predate the 2026 Kahn–Saks claim.

## 8. Chronology

- 1968 Kislitsyn states the conjecture.
- c.1975 Fredman, independently.
- 1984 Linial (width two). Kahn–Saks (3/11, and the Kahn–Saks conjecture).
- 1985 Aigner (width-two equality cases). Saks (unsolved-problems list).
- 1987–93 Symmetric posets, semiorders (1989), height two (1992), 5-thin (1992), Friedman 1993.
- 1991 Kahn–Linial and Karzanov–Khachiyan (easier proofs, weaker constants).
- 1995 BFT: (5−√5)/10 and the infinite barrier.
- 1999 Brightwell survey, "Balanced pairs in partial orders".
- 2006–08 Peczarski: gold partition conjecture, ≤ 11 elements, 6-thin.
- 2010 De Loof–De Baets–De Meyer: ≤ 13 elements.
- 2012 Zaguia: N-free. 2013 Eppstein: antimatroids.
- 2017–18 Chen, Olson–Sagan, Zaguia (forests), Sah, small-balance families.
- 2020–23 Chan–Pak–Panova sorting probability work; Gaetz–Gao Weyl groups; cross-product conjecture progress.
- 2023–25 Chan–Pak survey; Aires–Kahn on large width.
- 2026 Gupta (14 elements). Haqi (gap). Aires (Kahn–Saks, claimed). ACPP (infinite barrier broken, 25 Sep). Dolores-Cuenca et al. (gold partition and lexicographic sums, published in Order).

## 9. Reliability notes on the 2026 material

- ACPP discloses that generative AI helped with proof details, mainly Lemmas 4.2 and 6.4, and that v2 replaced the AI-based proof of 4.2 with a human one. Pak's blog says the result was obtained "with major AI assistance."
- Aires's Kahn–Saks paper says ChatGPT "was used primarily to aid in the discovery of the results."
- Haqi's gap paper says the key ideas "were found by ChatGPT 5.6 Sol."
- Gupta's paper discloses extensive use of Claude Code and Codex.
- Virtanen's paper ([arXiv:2610.25227](https://arxiv.org/abs/2610.25227)) claims a proof of the Chan–Pak rank inequality for all finite posets. It does not address 1/3–2/3 directly. It is listed because it cites the core papers and concerns linear-extension inequalities. Single author, not refereed.
- As of my OpenAlex check, ACPP, Aires (Kahn–Saks), Aires–Kahn (both 2025 papers), Haqi, Gupta and Virtanen each list only an arXiv version. Dolores-Cuenca et al. is published in *Order*. OpenAlex can lag behind journal acceptance, so absence is weak evidence. I found no refereed confirmation of those six results. Treat them as plausible, reported results and not as settled.

## 10. Other items found but not reviewed in depth

Applications of the conjecture or of Kahn–Saks to sorting under partial information: Kahn–Kim 1992 ("Entropy and sorting"), Cardinal–Fiorini–Joret–Jungers–Munro (2010, 2013), Haeupler–Hladík–Iacono ([arXiv:2404.04552](https://arxiv.org/abs/2404.04552)), van der Hoog–Rutschmann ([arXiv:2404.08468](https://arxiv.org/abs/2404.08468)), Rutschmann 2026. These rely on δ(P) bounds being positive, not on the exact 1/3.

Found late and not read: Max Aires' Rutgers PhD dissertation "Balancing Linear Extensions in Posets" (May 2026, advisor Jeff Kahn; https://rucore.libraries.rutgers.edu/rutgers-lib/76076/PDF/1/), which presumably collects the Aires–Kahn results.

Other works citing the core papers: Fiorini–Rexhep on poset entropy in width two ([arXiv:1402.5024](https://arxiv.org/abs/1402.5024)), Brightwell–Luczak on causal sets, Jaldevik–Snellman on two-row partition posets ([arXiv:2501.11073](https://arxiv.org/abs/2501.11073)), Rozinek 2024 (a "similarity space" approach, I only saw the title and metadata), and Olson's 2024 book chapter on the conjecture ([Springer](https://link.springer.com/chapter/10.1007/978-3-031-81217-0_1)).

## 11. Independent computations

`verification.md` (first pass, n ≤ 8) and `results_phase1.md` (second pass) report exact-arithmetic checks of numbers quoted above. In short:

- The Fibonacci-poset values behind the "infinite barrier" reproduce: the middle pair tends to 0.276393, the end pair to 0.381966, and the best pair in a central window tends to 0.276393 (m up to 26).
- Every poset with at most 12 elements (1,104,891,746 at n = 12) has δ ≥ 1/3. The classes with δ = 1/3 number 1, 2, 3, 5, 8, 12, 18, 27, 40, 59 for n = 3 to 12, and each is an ordinal sum of the 1- and 3-element posets. Gupta's Table 1 non-sum minima reproduce for n = 7 to 12.
- ACPP's section-2 lemmas on BFT triples hold on 31,437,032 triples (all posets, n ≤ 10), and ACPP's proof constants are many orders of magnitude below the values observed in real posets (with the caveat that the proof argues about hypothetical posets).
- Exhaustive width-2 minima over non-sums are now known to n = 17: 166/475, 665/1898, 1304/3737 at n = 15, 16, 17 (not found in the sources I read). Heuristic search to n = 30 (widths ≤ 4) found nothing below 1/3 or below Sah's β.
- A width-3 poset with δ = 6/17 exists at n = 10 (see section 5).
- The cross-product conjecture holds for all posets with at most 9 elements (all triples, all (a, b)); see `results_trackD.md`, which also records the discrepancy with Corollary 7.3 of arXiv:2306.09240.

Most of this recovers published values. The new items are the width-2 minima for n = 15 to 17 and the width-3 value 6/17, both of which may already be known.

## Files in this folder

- `literature_review.md`: this document
- `audit.md`: claim-by-claim check of this review, with the corrections made
- `verification.md`: first-pass independent computations (n ≤ 8, Python) and their limits
- `implementation_plan.md`: the approved plan for follow-on work
- `results_phase1.md`: results of that plan (census to n = 12, width-2 to n = 17, ACPP quantities, search, monitor)
- `monitor_log.md`, `monitor_state.json`: literature monitor output
- `summary.md`: short first-pass answer, updated with pointers
- `citation_graph_bibliography.csv`: 171 works citing the core papers, with a relevance tier
- `raw/`: API results, abstracts, downloaded paper HTML and text, and script outputs
- `tools/`: scripts for data collection (PowerShell), the first-pass Python verification, and the literature monitor
- `code/`: C++ engine, census, search programs, tests and drivers (see `results_phase1.md` section 8)
- `data/`: all census, search and test outputs, with `data/MANIFEST.md` (versions, build flags, SHA-256 of every file)
