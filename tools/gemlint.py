#!/usr/bin/env python3
"""Mechanical quality lint for gems, driven by tools/rubric.json. Stdlib only; no model calls; fixes nothing.

    python3 tools/gemlint.py --summary            # how many gems fail each mechanical criterion
    python3 tools/gemlint.py --gem ID             # what one gem fails, and why it matters
    python3 tools/gemlint.py                      # one line per flagged gem

Only criteria marked "mechanical" in the rubric are checked here; "judgment" criteria need a reader. A flag is a
prompt to look, not a verdict: tools/rubric.py report tests whether each flag predicts a reviewer sending a gem back.
Separate from `gems.py check`, which enforces structure and never reads this rubric.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gems as G  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RUBRIC_PATH = Path(__file__).resolve().with_name("rubric.json")
_ID_RE = re.compile(r"\b[a-z0-9]+\.(?:tenets|rules)\.[a-z0-9._-]+|\bfoundation\.[a-z][a-z0-9-]*|\b[Tt]enet \d+\b")
_HUMAN_FIELDS = ("title", "name", "plain", "prescribes", "applies_when")


def load_rubric(path: Path = RUBRIC_PATH) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def criteria_by_id(rubric: dict = None) -> dict:
    return {c["id"]: c for c in (rubric or load_rubric())["criteria"]}


def layer_of(g: dict) -> str:
    return g.get("layer") or G.layer_of_id(str(g.get("id", "")))


def _wc(s) -> int:
    return len(str(s or "").split())


def _s(g: dict, k: str) -> str:
    v = g.get(k)
    return v.strip() if isinstance(v, str) else ""


def _condition_and_action(g, layer, gems):
    aw, pr = _s(g, "applies_when"), _s(g, "prescribes")
    return not aw or not pr or _wc(aw) < 3 or _wc(pr) < 3 or G.norm(aw) == G.norm(pr)


def _has_falsifier(g, layer, gems):
    kind = g.get("kind")
    needs = kind == "empirical-claim" if layer == "rule" else kind not in ("value", "definition")
    fals = _s(g, "falsifier")
    if needs and (not fals or _wc(fals) < 5):
        return True
    return layer == "foundation" and not g.get("assumes")


def _paraphrase_not_copy(g, layer, gems):
    q = G.norm(_s(g, "quote"))
    if not q:
        return False
    for k in ("title", "prescribes"):
        text = _s(g, k)
        t = G.norm(text)
        if t and (t == q or (_wc(text) >= 4 and t in q)):
            return True
    return False


def _short_verbatim_quote(g, layer, gems):
    q = _s(g, "quote")
    return not q or _wc(q) > G.MAX_QUOTE_WORDS or not (g.get("page") or _s(g, "where"))


def _crisp_name(g, layer, gems):
    name = _s(g, "name")
    return not name or _wc(name) > 3 or G.norm(name) == G.norm(_s(g, "title"))


def _plain_one_liner(g, layer, gems):
    plain = _s(g, "plain")
    return not plain or not 4 <= _wc(plain) <= 30 or G.norm(plain) == G.norm(_s(g, "title"))


def _grounding_explained(g, layer, gems):
    gr = g.get("grounding")
    found = [d for d in (g.get("because") or []) if d.startswith("foundation.") and (not gems or d in gems)]
    if gr not in G.GROUNDING or _wc(g.get("_body")) < 12:
        return True
    if (gr == "derived") != bool(found):
        return True
    return gr == "native" and not re.search(r"closest foundation principle\s*:", _s(g, "_body"), re.I)


def _evidence_backed(g, layer, gems):
    ev = g.get("evidence")
    if ev not in G.EVIDENCE:
        return True
    return ev in ("data", "proof") and not (g.get("support") or g.get("readings"))


def _no_ids_in_text(g, layer, gems):
    return any(_ID_RE.search(_s(g, k)) for k in _HUMAN_FIELDS)


CHECKS = {
    "condition-and-action": _condition_and_action,
    "has-falsifier": _has_falsifier,
    "paraphrase-not-copy": _paraphrase_not_copy,
    "short-verbatim-quote": _short_verbatim_quote,
    "crisp-name": _crisp_name,
    "plain-one-liner": _plain_one_liner,
    "grounding-explained": _grounding_explained,
    "evidence-backed": _evidence_backed,
    "no-ids-in-text": _no_ids_in_text,
}


def lint_gem(g: dict, gems: dict) -> list:
    """Ids of the mechanical criteria this gem fails, in rubric order. Never changes the gem."""
    layer = layer_of(g)
    out = []
    for c in load_rubric()["criteria"]:
        fn = CHECKS.get(c["id"])
        if c["check"] == "mechanical" and fn and layer in c["applies"] and fn(g, layer, gems):
            out.append(c["id"])
    return out


def lint_all(root: Path) -> dict:
    gs, _ = G.load_gems(Path(root))
    out = {}
    for gid, g in gs.items():
        g.setdefault("id", gid)
        flags = lint_gem(g, gs)
        if flags:
            out[gid] = flags
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--gem", help="lint one gem and explain each flag")
    ap.add_argument("--summary", action="store_true", help="counts per criterion")
    a = ap.parse_args(argv)
    crit = criteria_by_id()
    if a.gem:
        gs, _ = G.load_gems(a.root)
        if a.gem not in gs:
            print("unknown gem " + a.gem)
            return 1
        gs[a.gem].setdefault("id", a.gem)
        flags = lint_gem(gs[a.gem], gs)
        if not flags:
            print("%s: no mechanical flags (judgment criteria still need a reader: see tools/rubric.json)" % a.gem)
        for f in flags:
            rest = ", ".join(gs[i].get("name") or i for i in crit[f].get("rests_on", []) if i in gs)
            print("%s: %s\n    %s%s" % (a.gem, crit[f]["title"], crit[f]["why"], ("\n    rests on: " + rest) if rest else ""))
        return 0
    flagged = lint_all(a.root)
    if a.summary:
        gs, _ = G.load_gems(a.root)
        print("%d of %d gems have at least one mechanical flag" % (len(flagged), len(gs)))
        for c in load_rubric()["criteria"]:
            if c["check"] != "mechanical":
                continue
            n = sum(1 for fl in flagged.values() if c["id"] in fl)
            print("  %-22s %-20s %4d flagged" % (c["id"], c["title"], n))
        return 0
    for gid, fl in sorted(flagged.items()):
        print("%s: %s" % (gid, ", ".join(fl)))
    print("%d gems flagged" % len(flagged))
    return 0


if __name__ == "__main__":
    sys.exit(main())
