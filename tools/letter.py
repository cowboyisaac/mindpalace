#!/usr/bin/env python3
"""Draft a letter to a school's author from the audit: the author's own words, my questions, and my suggested improvements,
kept apart. Deterministic: it assembles files, it does not write prose.

    python3 tools/letter.py dalio [--out letters/dalio.md]
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gems as G  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def sections(body: str) -> dict:
    out, cur = {}, "_"
    out[cur] = []
    for ln in body.split("\n"):
        m = re.match(r"## (.+)", ln)
        if m:
            cur = m.group(1).strip()
            out[cur] = []
        else:
            out[cur].append(ln)
    return {k: "\n".join(v).strip() for k, v in out.items()}


def build(root: Path, school: str) -> str:
    gems, _ = G.load_gems(root)
    schools = G.load_schools(root)
    if school not in schools or school == "foundation":
        raise SystemExit("unknown school %r" % school)
    findings, _ = G.load_findings(root)
    mine = [f for f in findings if f.get("gems") and G.school_of(f["gems"][0]) == school and f.get("status") == "open"]
    pairs, _ = G.clash_pairs(gems, G.load_all_axes(root))
    pairs = [p for p in pairs if G.school_of(p["a"]) == school]
    L = ["# Notes for the author of %s" % schools[school]["name"], "",
         "Three kinds of text appear below and are kept apart. **YOUR WORDS** are quotations from the source with a location. "
         "**OUR READING** is what we understood the text to say. **OUR SUGGESTION** is ours, not the author's, offered for discussion.",
         "Everything here is a draft to be checked against the text before it is sent.", ""]
    def words(gid):
        g = gems.get(gid)
        if not g:
            return None
        if not g.get("quote"):
            return None
        loc = ("p.%s" % g["page"]) if g.get("page") else g.get("where", "")
        label = g.get("ref", "") if (g.get("layer") or "rule") == "rule" else schools[school]["name"]
        note = "; a summary by the reference work, not the author's own words" if g.get("source_kind") == "secondary" else ""
        return "> %s\n> (%s%s%s)" % (g.get("quote", "").strip(), label, (", " + loc) if loc else "", note)
    if pairs:
        L += ["## Passages that seem to pull against each other", ""]
        for p in pairs:
            L += ["### %s and %s" % (gems[p["a"]]["ref"], gems[p["b"]]["ref"]), "", "**YOUR WORDS**", ""]
            for gid in (p["a"], p["b"]):
                w = words(gid)
                if w:
                    L += [w, ""]
            L += ["**OUR READING**: %s" % p["reason"], "", "**QUESTION**: How should a reader choose between them when both apply?", ""]
    if mine:
        L += ["## Findings", ""]
        for f in sorted(mine, key=lambda x: x["id"]):
            sec = sections(f["_body"])
            L += ["### %s (%s)" % (f["id"], f.get("class", "")), "", "**OUR READING**: %s" % sec.get("Claim", "").replace("\n", " "), ""]
            quoted = [w for w in (words(g) for g in f["gems"]) if w]
            if quoted:
                L += ["**YOUR WORDS** (the passages involved)", ""] + [q + "\n" for q in quoted]
            L += ["**WHAT WE THINK YOU MIGHT SAY**: %s" % f.get("steelman", ""), "",
                  "**OUR SUGGESTION** (not the author's): %s" % f.get("routing_rule", ""), ""]
            if sec.get("Unverified"):
                L += ["**WHAT WE COULD NOT CHECK**: %s" % sec["Unverified"].replace("\n", " "), ""]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("school")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--root", type=Path, default=ROOT)
    a = ap.parse_args(argv)
    text = build(a.root, a.school)
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(text, encoding="utf-8")
        print("wrote %s" % a.out)
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
