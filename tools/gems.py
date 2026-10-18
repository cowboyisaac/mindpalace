#!/usr/bin/env python3
"""Audit tooling for mind gems: small, composable, dependency-explicit records.

Commands: check, tensions, deps, roots, gaps, summary, context. Stdlib only.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIST_KEYS = {"because", "uses", "axes", "routes", "claims", "gems"}
STATUS = {"proposed", "accepted", "superseded"}
KIND = {"invariant", "heuristic", "procedure", "empirical-claim", "definition", "value"}
LEVEL = {"top", "mid", "sub"}
EVIDENCE = {"none", "analogy", "anecdote", "asserted-observation", "data"}
FALSIFIER_REQUIRED = {"invariant", "heuristic", "empirical-claim"}
REQUIRED = ["id", "title", "status", "kind", "provenance", "level", "ref", "page",
            "quote", "applies_when", "prescribes", "evidence", "created"]
MAX_QUOTE_WORDS = 25
FINDING_CLASSES = {"contradiction", "unrouted-tension", "unfalsifiable", "circular",
                   "scope-mismatch", "unverified-claim", "routed"}

_NORM = str.maketrans({"’": "'", "‘": "'", "“": '"', "”": '"',
                       "–": "-", "—": "-"})


def _unquote(v: str) -> str:
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] == '"':
        return v[1:-1]
    return v


def parse_text(text: str) -> tuple:
    m = re.match(r"---\n(.*?)\n---\n?(.*)", text, re.S)
    if not m:
        raise ValueError("missing front matter")
    fm: dict = {}
    cur = None
    for line in m.group(1).split("\n"):
        if not line.strip():
            continue
        if line.startswith("  - ") and cur in LIST_KEYS:
            fm[cur].append(_unquote(line[4:]))
            continue
        key, sep, val = line.partition(":")
        if not sep:
            raise ValueError("bad line: %r" % line)
        key, val = key.strip(), val.strip()
        cur = key
        if key in LIST_KEYS:
            if val.startswith("[") and val.endswith("]"):
                inner = val[1:-1].strip()
                fm[key] = [x.strip() for x in inner.split(",")] if inner else []
            else:
                fm[key] = []
        else:
            fm[key] = _unquote(val)
    return fm, m.group(2).strip()


def load_dir(base: Path) -> tuple:
    records, errors = {}, []
    for p in sorted(base.rglob("*.md")):
        try:
            fm, body = parse_text(p.read_text(encoding="utf-8"))
        except ValueError as e:
            errors.append("%s: %s" % (p, e))
            continue
        fm["_path"], fm["_body"] = p, body
        records[p] = fm
    return records, errors


def load_axes(path: Path) -> dict:
    axes = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        name, _, rest = line.partition(":")
        poles = [x.strip() for x in rest.split("|")]
        axes[name.strip()] = poles
    return axes


def load_gems(root: Path) -> tuple:
    recs, errors = load_dir(root / "gems")
    gems = {}
    for p, fm in recs.items():
        if p.name == "axes.txt":
            continue
        gems[fm.get("id", str(p))] = fm
    return gems, errors


def norm(s: str) -> str:
    return re.sub(r"\s+", "", s.translate(_NORM)).lower()


def find_cycles(edges: dict) -> list:
    cycles, state, stack = [], {}, []

    def visit(n):
        state[n] = 1
        stack.append(n)
        for m in edges.get(n, ()):
            if state.get(m) == 1:
                cycles.append(stack[stack.index(m):] + [m])
            elif m not in state:
                visit(m)
        stack.pop()
        state[n] = 2

    for n in list(edges):
        if n not in state:
            visit(n)
    return cycles


def dep_edges(gems: dict) -> dict:
    return {i: [d for d in g.get("because", []) + g.get("uses", []) if d in gems]
            for i, g in gems.items()}


def cmd_check(root: Path, source: Path = None) -> int:
    gems, errors = load_gems(root)
    warnings = []
    axes = load_axes(root / "gems" / "axes.txt")
    for i, g in gems.items():
        p = g["_path"]
        for f in REQUIRED:
            if not g.get(f):
                errors.append("%s: missing %s" % (i, f))
        derived = ".".join(p.relative_to(root / "gems").with_suffix("").parts)
        if g.get("id") != derived:
            errors.append("%s: id does not match path (%s)" % (i, derived))
        for field, allowed in (("status", STATUS), ("kind", KIND), ("level", LEVEL),
                               ("evidence", EVIDENCE)):
            if g.get(field) and g[field] not in allowed:
                errors.append("%s: bad %s %r" % (i, field, g[field]))
        if len(g.get("quote", "").split()) > MAX_QUOTE_WORDS:
            errors.append("%s: quote over %d words" % (i, MAX_QUOTE_WORDS))
        po = g.get("part_of")
        if po and po not in gems:
            errors.append("%s: part_of %s not found" % (i, po))
        for d in g.get("because", []) + g.get("uses", []):
            if d not in gems:
                warnings.append("%s: pending ref %s (not yet a gem)" % (i, d))
        for t in g.get("axes", []):
            name, _, pole = t.partition(":")
            if name not in axes or pole not in axes[name]:
                errors.append("%s: unknown axis tag %s" % (i, t))
        for r in g.get("routes", []):
            if r not in axes:
                errors.append("%s: unknown routed axis %s" % (i, r))
        if g.get("kind") in FALSIFIER_REQUIRED and not g.get("falsifier"):
            warnings.append("%s: no falsifier (%s)" % (i, g["kind"]))
        elif g.get("claims") and not g.get("falsifier"):
            warnings.append("%s: claims without falsifier" % i)
    for cyc in find_cycles(dep_edges(gems)):
        errors.append("dependency cycle: " + " -> ".join(cyc))

    for p in sorted((root / "audits").rglob("findings/*.md")):
        try:
            fm, _ = parse_text(p.read_text(encoding="utf-8"))
        except ValueError as e:
            errors.append("%s: %s" % (p, e))
            continue
        if fm.get("class") not in FINDING_CLASSES:
            errors.append("%s: bad class %r" % (p.name, fm.get("class")))
        for f in ("id", "class", "confidence", "status", "gems", "steelman", "routing_rule"):
            if not fm.get(f):
                errors.append("%s: missing %s" % (p.name, f))
        for gid in fm.get("gems", []):
            if gid not in gems:
                errors.append("%s: unknown gem %s" % (p.name, gid))

    if source is not None:
        pages = [norm(pg) for pg in source.read_text(encoding="utf-8").split("\f")]
        for i, g in gems.items():
            q = norm(g.get("quote", ""))
            found = [n + 1 for n, pg in enumerate(pages) if q and q in pg]
            if not found:
                errors.append("%s: quote not found in source" % i)
            elif str(g.get("page")) not in [str(n) for n in found]:
                errors.append("%s: page %s but quote is on page %s" % (i, g.get("page"), found[0]))

    for w in warnings:
        print("warn:  " + w)
    for e in errors:
        print("ERROR: " + e)
    print("%d gems, %d errors, %d warnings%s" % (len(gems), len(errors), len(warnings),
          ", quotes verified against source" if source else ""))
    return 1 if errors else 0


def cmd_tensions(root: Path) -> int:
    gems, _ = load_gems(root)
    axes = load_axes(root / "gems" / "axes.txt")
    for name, poles in axes.items():
        by_pole = {p: [] for p in poles}
        for i, g in gems.items():
            for t in g.get("axes", []):
                n, _, pole = t.partition(":")
                if n == name:
                    by_pole[pole].append(i)
        present = [p for p in poles if by_pole[p]]
        routers = [i for i, g in gems.items() if name in g.get("routes", [])]
        status = "one-sided" if len(present) < 2 else ("routed-by-text" if routers else "NO ROUTER")
        print("%s  [%s]" % (name, status))
        for p in poles:
            print("   %-12s %s" % (p, ", ".join(s.replace("dalio.work.", "") for s in by_pole[p]) or "-"))
        if routers:
            print("   routers      " + ", ".join(s.replace("dalio.work.", "") for s in routers))
    return 0


def _dependents(gems: dict) -> dict:
    rev = {i: set() for i in gems}
    for i, ds in dep_edges(gems).items():
        for d in ds:
            rev[d].add(i)
    return rev


def _transitive(rev: dict, start: str) -> set:
    seen, todo = set(), [start]
    while todo:
        for n in rev.get(todo.pop(), ()):
            if n not in seen:
                seen.add(n)
                todo.append(n)
    return seen


def cmd_deps(root: Path, gem_id: str) -> int:
    gems, _ = load_gems(root)
    if gem_id not in gems:
        print("unknown gem " + gem_id)
        return 1
    deps = sorted(_transitive(_dependents(gems), gem_id))
    print("%d transitive dependents of %s" % (len(deps), gem_id))
    for d in deps:
        print("  " + d)
    return 0


def cmd_roots(root: Path) -> int:
    gems, _ = load_gems(root)
    rev, edges = _dependents(gems), dep_edges(gems)
    rows = [(len(_transitive(rev, i)), i) for i in gems if not edges[i]]
    for n, i in sorted(rows, reverse=True):
        if n:
            print("%3d dependents  %s  (%s)" % (n, i, gems[i]["title"]))
    return 0


def cmd_gaps(root: Path) -> int:
    gems, _ = load_gems(root)
    nof = [i for i, g in gems.items()
           if (g["kind"] in FALSIFIER_REQUIRED or g.get("claims")) and not g.get("falsifier")]
    noe = [i for i, g in gems.items() if g.get("evidence") == "none"]
    print("%d/%d gems state no falsifier though they need one" % (len(nof), len(gems)))
    print("%d/%d gems offer no evidence of any kind" % (len(noe), len(gems)))
    print("evidence mix: " + ", ".join("%s=%d" % (e, sum(1 for g in gems.values() if g["evidence"] == e))
                                       for e in sorted(EVIDENCE)))
    return 0


def cmd_summary(root: Path) -> int:
    gems, _ = load_gems(root)
    for i in sorted(gems, key=lambda s: [int(x) if x.isdigit() else x for x in re.split(r"[.]", s)]):
        g = gems[i]
        print("%s [%s] %s: %s" % (i, g["kind"], g["title"], g["prescribes"]))
    return 0


def cmd_context(root: Path) -> int:
    """Gem-only rule set (no source notes, no findings) for divergence tests."""
    gems, _ = load_gems(root)
    print("RULE SET (unattributed). Each rule: id | applies when | do | short quote from the rule text")
    print()
    for i in sorted(gems, key=lambda s: [int(x) if x.isdigit() else x for x in re.split(r"[.]", s)]):
        g = gems[i]
        print('%s | WHEN: %s | DO: %s | "%s"' % (i.replace("dalio.work.", ""), g["applies_when"],
                                                 g["prescribes"], g["quote"]))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=ROOT)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("--source", type=Path, help="source text to verify quotes and pages against")
    sub.add_parser("tensions")
    d = sub.add_parser("deps")
    d.add_argument("gem_id")
    sub.add_parser("roots")
    sub.add_parser("gaps")
    sub.add_parser("summary")
    sub.add_parser("context")
    a = ap.parse_args(argv)
    if a.cmd == "check":
        return cmd_check(a.root, a.source)
    if a.cmd == "deps":
        return cmd_deps(a.root, a.gem_id)
    return {"tensions": cmd_tensions, "roots": cmd_roots, "gaps": cmd_gaps,
            "summary": cmd_summary, "context": cmd_context}[a.cmd](a.root)


if __name__ == "__main__":
    sys.exit(main())
