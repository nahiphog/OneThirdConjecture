"""Add a relevance tier to the citation-graph bibliography.

Tier 1: about balance constants, the 1/3-2/3 conjecture, or linear-extension inequalities for posets.
Tier 2: uses partial-order information for sorting/selection/search (applications).
Tier 3: everything else (cites a core paper in passing).

The rules are keyword based on title + OpenAlex abstract, then checked by eye
(see the printout). They are a triage aid, not a judgement of quality.
"""
import csv, json, re, pathlib

root = pathlib.Path(__file__).resolve().parent.parent
rows = list(csv.DictReader(open(root / "citation_graph_bibliography.csv", encoding="utf-8-sig")))
abstracts = {a["id"]: a.get("abstract") or "" for a in json.load(open(root / "raw" / "openalex_abstracts.json", encoding="utf-8-sig"))}

T1 = re.compile(r"1/3|2/3|balanc|linear extension|poset|partially ordered|ordered set|gold(en)? partition|"
                r"kahn|saks|cross.?product|sorting probab|semiorder|order polytope|poset prob|poset inequal", re.I)
T2 = re.compile(r"sorting|partial information|selection|comparison|search problems|merging|decision tree|"
                r"partial order|heap|imprecise|DAG|directed acyclic", re.I)

# Manual overrides after reading the keyword output. Keys are title substrings.
# Keyword matching missed LaTeX titles and a few core sources, and matched
# several papers that only share the word "poset" or "order".
FORCE = {
    1: ["Breaking the Infinite Barrier", "Unsolved problems", "A strange pigeon-hole principle"],
    2: ["Sorting and Selection in Posets", "Posets with seven linear extensions",
        "Exact Exponential Algorithms for Two Poset Problems",
        "Faster polynomial-space algorithms for poset problems"],
    3: ["Rényi and Tsallis", "A'Campo-Gusein-Zade", "Double posets and real invariant varieties",
        "Two Double Poset Polytopes", "Minimal representation of semiorders",
        "Ordered Sets, Induction, and the Axiom of Choice",
        "Order polytopes of generalized snake posets",
        "Linear extensions and directed clique counts",
        "Combinatorics and Partially Ordered Sets: Dimension Theory",
        "Generating uniform linear extensions using few random bits"],
}

out = []
for r in rows:
    text = r["title"] + " " + abstracts.get(r["openalex"].replace("https://openalex.org/", ""), "")
    # Title is a stronger signal than abstract for tier 1.
    if T1.search(r["title"]) or (T1.search(text) and int(r["n_core_cited"]) >= 3):
        tier = 1
    elif T2.search(text):
        tier = 2
    else:
        tier = 3
    basis = "keyword"
    for t, subs in FORCE.items():
        if any(s in r["title"] for s in subs):
            if t != tier:
                basis = f"manual (keyword said {tier})"
            else:
                basis = "keyword, manually confirmed"
            tier = t
    if not r["title"].strip():
        basis = "no title in OpenAlex record, unclassified"
        tier = 3
    r["tier"] = tier
    r["tier_basis"] = basis
    out.append(r)

out.sort(key=lambda r: (r["tier"], int(r["year"] or 0), r["title"]))
fields = ["tier", "tier_basis"] + [f for f in rows[0].keys() if f not in ("tier", "tier_basis")]
with open(root / "citation_graph_bibliography.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    w.writerows(out)

for t in (1, 2, 3):
    print(f"Tier {t}: {sum(1 for r in out if r['tier'] == t)}")
print("Manual changes:")
for r in out:
    if r["tier_basis"].startswith("manual") or r["tier_basis"].startswith("no title"):
        print(" ", r["tier"], r["year"], r["title"][:80], "|", r["tier_basis"])
