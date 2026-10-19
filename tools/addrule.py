#!/usr/bin/env python3
"""Write a rule gem from a verified quote found in the sources. Stdlib; no model calls.

    python3 tools/addrule.py --school berkshire --tenet mr-market --find "market is there to serve you" \\
        --ref "Buffett, 1987 letter" --where "1987 Chairman's letter" \\
        --title "Use the market's offers, never its verdicts" --when "the price moves" --do "decide from your own value estimate"

If several spans match, they are listed and nothing is written; choose one with --pick N. The quote is always copied from the
source text by the index, never typed, so it is verbatim by construction. The title, when and do are yours: they are the
reading of the author's words, and the gem says so.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gems as G  # noqa: E402
import search as S  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--school", required=True)
    ap.add_argument("--tenet", required=True, help="slug of the tenet this rule follows from")
    ap.add_argument("--find", required=True, help="approximate words of the quote")
    ap.add_argument("--ref", required=True, help="short label shown in the UI, e.g. 'Buffett, 1987 letter'")
    ap.add_argument("--where", required=True, help="human pointer into the source (document, section)")
    ap.add_argument("--title", required=True)
    ap.add_argument("--when", required=True)
    ap.add_argument("--do", required=True)
    ap.add_argument("--slug")
    ap.add_argument("--kind", default="heuristic", choices=sorted(G.KIND))
    ap.add_argument("--source-kind", dest="source_kind", default="primary", choices=sorted(G.SOURCE_KIND), help="whose words the quote is: primary (the author), transcript, or secondary (a summary of the author)")
    ap.add_argument("--evidence", default="asserted-observation", choices=sorted(G.EVIDENCE))
    ap.add_argument("--doc", help="only consider this source file (name without .txt)")
    ap.add_argument("--pick", type=int, help="which candidate to use when several match")
    ap.add_argument("--root", type=Path, default=ROOT)
    a = ap.parse_args(argv)
    root = a.root
    tenet_id = "%s.tenets.%s" % (a.school, a.tenet)
    gems, _ = G.load_gems(root)
    if tenet_id not in gems:
        print("unknown tenet %s" % tenet_id)
        return 1
    cands = S.find_quote(root, a.find, a.school, n=6)
    if a.doc:
        cands = [c for c in cands if c["name"] == a.doc]
    if not cands:
        print("no verbatim span found for %r" % a.find)
        return 1
    if len(cands) > 1 and not a.pick:
        for i, c in enumerate(cands, 1):
            print("[%d] %.2f %s%s\n    %s" % (i, c["score"], c["name"], (" p." + c["page"]) if c["page"] else "", c["quote"]))
        print("several candidates: rerun with --pick N")
        return 2
    c = cands[(a.pick or 1) - 1]
    slug = a.slug or slugify(a.title)
    gid = "%s.rules.%s" % (a.school, slug)
    path = root / "gems" / a.school / "rules" / (slug + ".md")
    if path.exists() or gid in gems:
        print("%s already exists" % gid)
        return 1
    page = c["page"]
    pairs = [("id", gid), ("title", '"%s"' % a.title), ("status", "proposed"), ("kind", a.kind), ("provenance", a.school), ("ref", a.ref), ("source_kind", a.source_kind),
             ("where", '"%s"' % a.where)]
    if page:
        pairs.append(("page", page))
    pairs += [("quote", '"%s"' % c["quote"]), ("applies_when", a.when), ("prescribes", a.do), ("evidence", a.evidence),
              ("because", "[%s]" % tenet_id), ("uses", "[]"), ("axes", "[]"), ("routes", "[]")]
    body = "Source: %s (%s). The principle is stated here in my own words; the quote is the author's." % (a.where, c["name"])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("---\n" + "\n".join("%s: %s" % kv for kv in pairs) + "\nclaims:\nfalsifier:\ncreated: %s\n---\n\n%s\n" % (
        __import__("datetime").date.today().isoformat(), body), encoding="utf-8")
    errors, _, _ = G.check_problems(root)
    mine = [e for e in errors if gid in e]
    for e in mine:
        print("ERROR: " + e)
    print("%s %s\n   “%s”" % ("wrote" if not mine else "wrote (with errors)", path.relative_to(root), c["quote"]))
    return 1 if mine else 0


if __name__ == "__main__":
    sys.exit(main())
