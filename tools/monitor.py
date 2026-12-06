"""Literature monitor for the 1/3-2/3 conjecture.

usage: python monitor.py            # compare against monitor_state.json, append to monitor_log.md
       python monitor.py --dry-run  # print the report, do not write state or log

What it checks
  1. Watched arXiv papers: new version, journal reference, DOI, or a "withdrawn" comment.
  2. New arXiv papers matching the keyword queries (first page, newest first).
  3. New works citing the core papers (OpenAlex, first page of 25, newest first).

The first run only records a baseline. Uses only the standard library. Requests are spaced out
(arXiv asks for >= 3 s between calls). OpenAlex is used without a key; if you set the environment
variable OPENALEX_MAILTO to your email address it is passed as the polite-pool 'mailto' parameter.
A failed request is logged and skipped, never treated as "no change".
"""
import datetime
import json
import os
import pathlib
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
STATE = ROOT / "monitor_state.json"
LOG = ROOT / "monitor_log.md"
UA = "OneThirdConjecture-monitor/1.0 (research notes; contact via repository owner)"

WATCH = {  # arXiv id -> short label
    "2609.30888": "Aires-Chan-Pak-Panova, Breaking the Infinite Barrier",
    "2609.30895": "Aires, Proof of the Kahn-Saks Conjecture",
    "2509.11549": "Aires-Kahn, Balancing Extensions in Posets of Large Width",
    "2510.26134": "Aires-Kahn, Variance vs. range",
    "2608.12678": "Haqi, On the Gap of Finite Posets",
    "2607.23926": "Gupta, Balance constants ... through fourteen elements",
    "2610.25227": "Virtanen, inclusion coupling / Chan-Pak rank inequality",
    "2410.12494": "Dolores-Cuenca et al., gold partition and lexicographic sums",
    "2311.02743": "Chan-Pak, Linear extensions of finite posets (survey)",
    "1811.01500": "Sah, Improving the 1/3-2/3 conjecture for width two",
    "1709.05753": "Chen, small balance constant family",
    "2306.09240": "Chan-Pak-Panova, cross-product conjecture (weak version)",
}
QUERIES = [
    'all:"1/3-2/3 conjecture"',
    'all:"balance constant" AND all:poset',
    'all:"balanced pair" AND all:"linear extensions"',
    'all:"gold partition conjecture"',
    'all:"Kahn-Saks" AND all:poset',
    'all:"cross-product conjecture"',
    'all:"sorting probability" AND all:poset',
]
CORE_OPENALEX = {
    "KahnSaks1984": "W2072370430", "BFT1995": "W2057647623", "Linial1984": "W2007732780",
    "Peczarski2006": "W2118192091", "Brightwell1999": "W2061329886", "KahnLinial1991": "W1984115717",
    "Brightwell1989": "W2000348430", "TGF1992": "W2077568529", "Zaguia2012": "W1735124671",
    "Zaguia2019": "W2529205146", "Sah2021": "W2899242329", "Aigner1985": "W192584734",
    "Peczarski2008": "W2019922946", "Peczarski2019": "W2761423259", "Chen2018": "W2962861651",
    "AiresKahn2025": "W4415088586", "CPP2022": "W3155029394", "CPP2024": "W4391029864",
}
NS = {"a": "http://www.w3.org/2005/Atom", "x": "http://arxiv.org/schemas/atom"}
problems = []


def fetch(url, retries=2):
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001 - report and continue
            if attempt == retries:
                problems.append(f"request failed: {url[:120]} ({e})")
                return None
            time.sleep(5 * (attempt + 1))


def arxiv_entries(params):
    time.sleep(3.2)
    data = fetch("https://export.arxiv.org/api/query?" + urllib.parse.urlencode(params))
    if data is None:
        return None
    out = []
    for e in ET.fromstring(data).findall("a:entry", NS):
        eid = e.find("a:id", NS).text.rsplit("/abs/", 1)[-1]
        base, _, ver = eid.partition("v")
        jr = e.find("x:journal_ref", NS)
        doi = e.find("x:doi", NS)
        com = e.find("x:comment", NS)
        out.append({
            "id": base, "version": int(ver) if ver else 1,
            "title": " ".join(e.find("a:title", NS).text.split()),
            "updated": e.find("a:updated", NS).text[:10], "published": e.find("a:published", NS).text[:10],
            "journal_ref": jr.text.strip() if jr is not None and jr.text else "",
            "doi": doi.text.strip() if doi is not None and doi.text else "",
            "comment": " ".join(com.text.split()) if com is not None and com.text else "",
        })
    return out


def openalex_citing(wid):
    q = {"filter": f"cites:{wid}", "sort": "publication_date:desc", "per-page": "25",
         "select": "id,title,publication_date,doi"}
    if os.environ.get("OPENALEX_MAILTO"):
        q["mailto"] = os.environ["OPENALEX_MAILTO"]
    time.sleep(0.5)
    data = fetch("https://api.openalex.org/works?" + urllib.parse.urlencode(q))
    if data is None:
        return None
    return {w["id"].rsplit("/", 1)[-1]: {"title": w.get("title") or "", "date": w.get("publication_date") or "",
                                         "doi": w.get("doi") or ""} for w in json.loads(data)["results"]}


def main():
    dry = "--dry-run" in sys.argv
    old = json.loads(STATE.read_text()) if STATE.exists() else None
    baseline = old is None
    state = old or {"watched": {}, "search_seen": {}, "citing": {}}
    changes = []

    # 1. Watched papers
    ids = list(WATCH)
    got = arxiv_entries({"id_list": ",".join(ids), "max_results": len(ids)})
    if got is not None:
        for e in got:
            prev = state["watched"].get(e["id"])
            state["watched"][e["id"]] = {k: e[k] for k in ("version", "updated", "journal_ref", "doi", "title")}
            label = WATCH.get(e["id"], e["title"])
            if "withdraw" in e["comment"].lower():
                changes.append(f"WITHDRAWAL NOTE on {e['id']} ({label}): {e['comment']}")
            if prev is None:
                continue
            if e["version"] != prev["version"]:
                changes.append(f"new version v{prev['version']} -> v{e['version']}: {e['id']} ({label}), updated {e['updated']}")
            if e["journal_ref"] and e["journal_ref"] != prev["journal_ref"]:
                changes.append(f"journal reference now given: {e['id']} ({label}): {e['journal_ref']}")
            if e["doi"] and e["doi"] != prev["doi"]:
                changes.append(f"DOI now given: {e['id']} ({label}): {e['doi']}")
    missing = set(WATCH) - set(state["watched"])
    if missing:
        problems.append(f"watched ids not returned by arXiv: {sorted(missing)}")

    # 2. Keyword searches
    for q in QUERIES:
        res = arxiv_entries({"search_query": q, "sortBy": "submittedDate", "sortOrder": "descending", "max_results": 30})
        if res is None:
            continue
        seen = state["search_seen"].setdefault(q, [])
        for e in res:
            if e["id"] not in seen:
                seen.append(e["id"])
                if not baseline:
                    changes.append(f"new arXiv paper [{q}]: {e['id']} {e['title']} ({e['published']})")

    # 3. Citations of core papers
    for key, wid in CORE_OPENALEX.items():
        res = openalex_citing(wid)
        if res is None:
            continue
        seen = state["citing"].setdefault(key, {})
        for w, meta in res.items():
            if w not in seen:
                seen[w] = meta
                if not baseline:
                    changes.append(f"new work citing {key}: {meta['title']} ({meta['date']}) {meta['doi']}")

    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [f"## Run {now}" + (" (baseline)" if baseline else "")]
    if baseline:
        lines.append(f"Recorded {len(state['watched'])} watched papers, {sum(len(v) for v in state['search_seen'].values())} "
                     f"search hits and {sum(len(v) for v in state['citing'].values())} citing works as the baseline.")
        for i, v in sorted(state["watched"].items()):
            lines.append(f"- {i} v{v['version']} updated {v['updated']}" +
                         (f", journal: {v['journal_ref']}" if v["journal_ref"] else ", no journal reference") + f" | {v['title'][:80]}")
    else:
        # Deduplicate: the same new paper can match several queries.
        uniq = list(dict.fromkeys(changes))
        lines += [f"- {c}" for c in uniq] if uniq else ["No changes found."]
    if problems:
        lines.append("Problems (these checks did NOT complete, so 'no change' does not apply to them):")
        lines += [f"- {p}" for p in problems]
    report = "\n".join(lines) + "\n"
    print(report)
    if not dry:
        STATE.write_text(json.dumps(state, indent=1))
        if not LOG.exists():
            LOG.write_text("# Literature monitor log\n\nGenerated by `tools/monitor.py`. Newest run at the bottom.\n\n")
        with LOG.open("a", encoding="utf-8") as f:
            f.write(report + "\n")


if __name__ == "__main__":
    main()
