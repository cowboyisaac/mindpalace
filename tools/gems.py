#!/usr/bin/env python3
"""Audit tooling for mind gems: small, composable, dependency-explicit records.

Commands: check, tensions, clashes, weighs, doubts, deps, roots, gaps, usage, coverage, summary, context. Stdlib only.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import outline as OL  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
LIST_KEYS = {"because", "uses", "axes", "routes", "claims", "gems", "opposes", "weighs", "readings", "support", "principles", "assumes", "undercutters", "credence_log", "checked_by", "revises"}
STATUS = {"proposed", "accepted", "superseded"}
KIND = {"invariant", "heuristic", "procedure", "empirical-claim", "definition", "value"}
LEVEL = {"top", "mid", "sub"}
EVIDENCE = {"none", "analogy", "anecdote", "asserted-observation", "data", "proof"}
LAYER = {"foundation", "tenet", "rule"}
GROUNDING = {"derived", "native"}
SOURCE_KIND = {"primary", "transcript", "secondary"}
REVISION_OF = {"principle", "judgment"}
DRAFTER = "claude"
FALSIFIER_REQUIRED = {"invariant", "heuristic", "empirical-claim"}
REQUIRED = ["id", "title", "status", "kind", "provenance", "ref", "applies_when", "prescribes", "evidence", "created"]
REQUIRED_RULE = ["quote"]
MAX_QUOTE_WORDS = 25
FINDING_CLASSES = {"incomplete", "contradiction", "unrouted-tension", "unfalsifiable", "circular",
                   "scope-mismatch", "unverified-claim", "routed"}

_NORM = str.maketrans({"’": "'", "‘": "'", "“": '"', "”": '"',
                       "–": "-", "—": "-"})


def _unquote(v: str) -> str:
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] == '"':
        return v[1:-1]
    return v


DOUBT_BELOW = 0.7


def parse_doubt(value) -> tuple:
    """`0.55 :: one-line reason` -> (0.55, 'one-line reason'). Raises ValueError with a plain message."""
    parts = [x.strip() for x in str(value).split("::")]
    if len(parts) != 2:
        raise ValueError("want '<confidence> :: <one-line reason>', with one '::'")
    try:
        conf = float(parts[0])
    except ValueError:
        raise ValueError("the confidence %r is not a number" % parts[0])
    if not 0 < conf < DOUBT_BELOW:
        raise ValueError("the confidence must be above 0 and below %s (at %s or more no marker is needed)" % (DOUBT_BELOW, DOUBT_BELOW))
    if not parts[1]:
        raise ValueError("the reason is empty: say why you are unsure")
    return conf, parts[1]


def doubt_of(g: dict):
    """(confidence, reason) for a gem with a valid `doubt:`, else None. Never raises."""
    if not g.get("doubt"):
        return None
    try:
        return parse_doubt(g["doubt"])
    except ValueError:
        return None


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
        rest, _, _question = rest.partition("::")
        poles = [x.strip() for x in rest.split("|")]
        axes[name.strip()] = poles
    return axes


def axes_files(root: Path) -> list:
    return sorted((root / "gems").rglob("axes.txt"))


def load_all_axes(root: Path) -> dict:
    out = {}
    for f in axes_files(root):
        out.update(load_axes(f))
    return out


def axes_school(root: Path) -> dict:
    out = {}
    for f in axes_files(root):
        for name in load_axes(f):
            out[name] = f.parent.name
    return out


def load_all_questions(root: Path) -> dict:
    out = {}
    for f in axes_files(root):
        out.update(load_axis_questions(f))
    return out


def voice_of(layer: str, source_kind: str = "") -> str:
    """Whose words a gem holds: a rule is the author's (or a summary of the author, if its source is secondary); a tenet is
    my reading of the school; the foundation is my own."""
    if layer == "rule" and source_kind == "secondary":
        return "summary"
    return {"rule": "author", "tenet": "reading", "foundation": "mine"}.get(layer, "author")


def school_of(gem_id: str) -> str:
    return gem_id.split(".")[0]


def layer_of_id(gem_id: str) -> str:
    """The layer a gem's folder puts it in: foundation/, <school>/tenets/, or anything else under <school>/ (rules)."""
    parts = gem_id.split(".")
    if parts[0] == "foundation":
        return "foundation"
    return "tenet" if len(parts) > 1 and parts[1] == "tenets" else "rule"


def load_schools(root: Path) -> dict:
    """gems/schools.txt: id | name | one-line description | source (optional local file, relative to the repo).
    'foundation' (my own meta principles) is always present."""
    out = {"foundation": {"id": "foundation", "name": "My foundation", "about": "My own meta principles. Every school may rest on them.", "source": ""}}
    f = root / "gems" / "schools.txt"
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                sid, name, about, src = ([x.strip() for x in line.split("|")] + ["", "", ""])[:4]
                out[sid] = {"id": sid, "name": name, "about": about, "source": src}
    return out


def load_axis_questions(path: Path) -> dict:
    """Plain-language question per axis: the text after '::' on its line in axes.txt."""
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        name, _, rest = line.partition(":")
        _, _, question = rest.partition("::")
        out[name.strip()] = question.strip()
    return out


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


def placed_edges(root: Path, gems: dict) -> list:
    """(rule, tenet) pairs: a written rule rests on the tenet its nearest placed outline ancestor sits under. Derived, never authored."""
    out = []
    for pf in sorted((root / "gems").rglob("placement.txt")):
        school = pf.parent.name
        idx = {i["ref"]: i for i in OL.load_index(root / "outline" / (school + ".txt"))}
        pls = OL.load_placements(pf)
        for gid, g in gems.items():
            parts = gid.split(".")
            if (g.get("layer") or "rule") != "rule" or parts[0] != school or len(parts) < 4 or parts[1] != "rules":
                continue
            cur = idx.get("%s:%s" % (parts[2], ".".join(parts[3:])))
            while cur and not (pls.get(cur["ref"]) and pls[cur["ref"]]["primary"]):
                cur = idx.get(cur["parent"]) if cur["parent"] else None
            if cur:
                out.append((gid, "%s.tenets.%s" % (school, pls[cur["ref"]]["primary"])))
    return out


def dep_edges(gems: dict, extra=()) -> dict:
    out = {i: [d for d in g.get("because", []) + g.get("uses", []) if d in gems]
           for i, g in gems.items()}
    for src, dst in extra:
        if src in out and dst in gems and dst not in out[src]:
            out[src].append(dst)
    return out


def load_findings(root: Path) -> tuple:
    out, errors = [], []
    for p in sorted((root / "audits").rglob("findings/*.md")):
        try:
            fm, body = parse_text(p.read_text(encoding="utf-8"))
        except ValueError as e:
            errors.append("%s: %s" % (p, e))
            continue
        fm["_path"], fm["_body"] = p, body
        out.append(fm)
    return out, errors


RELATIONS = (("opposes", "clash"), ("weighs", "tension"))


def relation_pairs(gems: dict, axes: dict) -> tuple:
    """Authored `opposes:` (a clash: the two cannot both be followed) and `weighs:` (a tension: both can be followed
    but pull different ways and need weighing) links, as [id: reason]. Each pair must sit on opposite poles of a shared
    axis, and a pair may be one kind only. Every pair carries its kind."""
    pairs, errors, seen = [], [], {}
    for i, g in gems.items():
        for field, kind in RELATIONS:
            for item in g.get(field, []):
                target, _, reason = item.partition(": ")
                target, reason = target.strip(), reason.strip()
                if target not in gems:
                    errors.append("%s: %s (%s) names unknown gem %s" % (i, kind, field, target))
                    continue
                if not reason:
                    errors.append("%s: %s (%s) with %s has no reason" % (i, kind, field, target))
                    continue
                if not re.match(r"case:\s*\S+(?:\s+\S+){6,}", reason, re.I):
                    errors.append("%s: %s (%s) with %s must start its reason with 'Case:' and name one concrete situation where both passages apply at once; if you cannot write that case, there is no %s" % (i, kind, field, target, kind))
                    continue
                key = frozenset((i, target))
                if key in seen:
                    if seen[key] != kind:
                        errors.append("%s and %s are asserted as both a clash (opposes) and a tension (weighs); a pair is one or the other" % (i, target))
                    continue
                seen[key] = kind
                shared = []
                for name, poles in axes.items():
                    if len(poles) < 2:
                        continue
                    mine = {t.partition(":")[2] for t in g.get("axes", []) if t.partition(":")[0] == name}
                    theirs = {t.partition(":")[2] for t in gems[target].get("axes", []) if t.partition(":")[0] == name}
                    if poles[0] in mine and poles[1] in theirs:
                        shared.append({"name": name, "left": i, "right": target})
                    elif poles[1] in mine and poles[0] in theirs:
                        shared.append({"name": name, "left": target, "right": i})
                if not shared:
                    errors.append("%s: %s (%s) with %s but they sit on opposite poles of no shared axis" % (i, kind, field, target))
                    continue
                pairs.append({"a": i, "b": target, "reason": reason, "axes": shared, "kind": kind})
    return pairs, errors


def clash_pairs(gems: dict, axes: dict) -> tuple:
    """Only the clashes (opposes:); the errors cover both kinds."""
    pairs, errors = relation_pairs(gems, axes)
    return [p for p in pairs if p["kind"] == "clash"], errors


def tension_pairs(gems: dict, axes: dict) -> tuple:
    """Only the tensions to weigh (weighs:); the errors cover both kinds."""
    pairs, errors = relation_pairs(gems, axes)
    return [p for p in pairs if p["kind"] == "tension"], errors


def axis_table(gems: dict, axes: dict, questions: dict = None) -> list:
    rows = []
    for name, poles in axes.items():
        by_pole = {p: [] for p in poles}
        for i, g in gems.items():
            for t in g.get("axes", []):
                n, _, pole = t.partition(":")
                if n == name and pole in by_pole:
                    by_pole[pole].append(i)
        routers = [i for i, g in gems.items() if name in g.get("routes", [])]
        present = [p for p in poles if by_pole[p]]
        status = "one-sided" if len(present) < 2 else ("routed-by-text" if routers else "NO ROUTER")
        rows.append({"name": name, "poles": poles, "by_pole": by_pole, "routers": routers, "status": status,
                     "question": (questions or {}).get(name, "")})
    return rows


def source_texts(root: Path, override: Path = None) -> dict:
    """school -> list of normalised pages of its local source text. An override applies to every school."""
    if override is not None:
        return {"*": [norm(pg) for pg in override.read_text(encoding="utf-8").split("\f")]}
    out = {}
    for sid, s in load_schools(root).items():
        f = root / s["source"] if s.get("source") else None
        if f is not None and f.is_file():
            out[sid] = [norm(pg) for pg in f.read_text(encoding="utf-8").split("\f")]
    return out


def verified_schools(root: Path) -> set:
    return set(source_texts(root))


def check_problems(root: Path, source: Path = None) -> tuple:
    gems, errors = load_gems(root)
    warnings = []
    axes = load_all_axes(root)
    schools = load_schools(root)
    revised_by: dict = {}
    dependents = _dependents(gems, placed_edges(root, gems))
    for i, g in gems.items():
        p = g["_path"]
        layer = g.get("layer") or "rule"
        if layer not in LAYER:
            errors.append("%s: bad layer %r" % (i, layer))
        elif layer != layer_of_id(i):
            errors.append("%s: layer %r does not match its folder (expected %r)" % (i, layer, layer_of_id(i)))
        for f in REQUIRED + (REQUIRED_RULE if layer == "rule" else []):
            if not g.get(f):
                errors.append("%s: missing %s" % (i, f))
        if school_of(i) not in schools:
            errors.append("%s: school %r not listed in gems/schools.txt" % (i, school_of(i)))
        for d in g.get("because", []) + g.get("uses", []):
            if d not in gems:
                continue
            if school_of(i) == "foundation" and school_of(d) != "foundation":
                errors.append("%s: a foundation principle may not rely on school gem %s" % (i, d))
            elif school_of(d) not in ("foundation", school_of(i)):
                errors.append("%s: relies on %s from another school; route it through the foundation" % (i, d))
            elif layer == "tenet" and layer_of_id(d) == "rule":
                errors.append("%s: a tenet may not rest on a rule (%s); rules rest on tenets" % (i, d))
        if layer == "tenet":
            gr = g.get("grounding")
            found = [d for d in g.get("because", []) if d in gems and school_of(d) == "foundation"]
            if gr not in GROUNDING:
                errors.append("%s: tenet needs grounding: derived or native" % i)
            elif gr == "derived" and not found:
                errors.append("%s: grounding is derived but it rests on no foundation principle" % i)
            elif gr == "native" and found:
                errors.append("%s: grounding is native but it rests on foundation %s; mark it derived" % (i, found[0]))
            elif gr == "native" and not g.get("_body"):
                errors.append("%s: a native tenet must say, in its notes, why it is not derived" % i)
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
        if g.get("source_kind") and g["source_kind"] not in SOURCE_KIND:
            errors.append("%s: bad source_kind %r" % (i, g["source_kind"]))
        if layer == "rule" and not g.get("source_kind"):
            errors.append("%s: a rule needs source_kind: primary, transcript or secondary (whose words the quote is)" % i)
        last_day = ""
        for item in g.get("credence_log", []):
            parts = [x.strip() for x in item.split("|")]
            try:
                day, p_, basis = parts[0], float(parts[1]), parts[2] if len(parts) > 2 else ""
                assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", day) and 0 <= p_ <= 1 and basis and day >= last_day
                last_day = day
            except (ValueError, IndexError, AssertionError):
                errors.append("%s: bad credence_log entry %r (want 'YYYY-MM-DD | 0.7 | basis', dates in order)" % (i, item))
        if g.get("doubt"):
            try:
                parse_doubt(g["doubt"])
            except ValueError as e:
                errors.append("%s: bad doubt %r: %s" % (i, g["doubt"], e))
        checks = []
        for item in g.get("checked_by", []):
            parts = [x.strip() for x in item.split("::")]
            if len(parts) < 2 or not parts[0] or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", parts[1]):
                errors.append("%s: bad checked_by entry %r (want 'name :: YYYY-MM-DD :: note')" % (i, item))
            else:
                checks.append(parts[0])
        for item in g.get("revises", []):
            parts = [x.strip() for x in item.split("::")]
            if len(parts) < 3 or parts[0] not in gems or parts[1] not in REVISION_OF or not parts[2]:
                errors.append("%s: bad revises entry %r (want 'gem-id :: principle|judgment :: reason', gem must exist)" % (i, item))
            else:
                revised_by.setdefault(parts[0], []).append(i)
                if parts[0] == i:
                    errors.append("%s: revises itself" % i)
        if g.get("status") == "accepted":
            if not g.get("credence_log"):
                errors.append("%s: accepted needs a credence_log entry (a stated credence and its basis)" % i)
            if not g.get("reopen_if"):
                errors.append("%s: accepted needs reopen_if: the kind of evidence that would reopen it" % i)
            if not [c for c in checks if c != DRAFTER]:
                errors.append("%s: accepted needs a check by someone other than the drafter (%s)" % (i, DRAFTER))
        if layer == "tenet" and not [r for r in dependents.get(i, ()) if layer_of_id(r) == "rule"] and not g.get("quote"):
            warnings.append("%s: tenet has no anchor (no rule or quote under it); a coherent set can float free of the world" % i)
        if layer in ("foundation", "tenet") and not g.get("plain"):
            warnings.append("%s: no plain one-liner (plain:) for a non-expert" % i)
        if layer in ("foundation", "tenet") and not g.get("name"):
            warnings.append("%s: no crisp name (name:, one to three words) to lead with" % i)
        for item in g.get("support", []):
            if " :: " not in item:
                warnings.append("%s: support item has no source (write 'claim :: source')" % i)
        if g.get("kind") in FALSIFIER_REQUIRED and not g.get("falsifier"):
            warnings.append("%s: no falsifier (%s)" % (i, g["kind"]))
        elif g.get("claims") and not g.get("falsifier"):
            warnings.append("%s: claims without falsifier" % i)
    for target, by in revised_by.items():
        if gems[target].get("status") != "superseded":
            warnings.append("%s: revised by %s but not marked superseded (takes effect once the revision is accepted)" % (target, ", ".join(by)))
    for i, g in gems.items():
        if g.get("status") == "superseded" and i not in revised_by:
            errors.append("%s: superseded but no gem revises it (add revises: to the replacement)" % i)
    import ledger as LG
    errors.extend(LG.validate(root, gems))
    for cyc in find_cycles(dep_edges(gems, placed_edges(root, gems))):
        errors.append("dependency cycle: " + " -> ".join(cyc))
    errors.extend(relation_pairs(gems, axes)[1])
    for pf in sorted((root / "gems").rglob("placement.txt")):
        school = pf.parent.name
        index = {i["ref"]: i for i in OL.load_index(root / "outline" / (school + ".txt"))}
        cores = {i for i, g in gems.items() if g.get("layer") == "tenet"}
        for ref, pl in OL.load_placements(pf).items():
            if ref not in index:
                errors.append("%s: placement for unknown outline ref %s" % (pf.name, ref))
            for c in (pl["primary"], pl["secondary"]):
                if c and "%s.tenets.%s" % (school, c) not in cores:
                    errors.append("%s: %s placed under unknown tenet %s" % (pf.name, ref, c))

    findings, ferrors = load_findings(root)
    errors.extend(ferrors)
    for fm in findings:
        name = fm["_path"].name
        if fm.get("class") not in FINDING_CLASSES:
            errors.append("%s: bad class %r" % (name, fm.get("class")))
        for f in ("id", "class", "confidence", "status", "gems", "steelman", "routing_rule"):
            if not fm.get(f):
                errors.append("%s: missing %s" % (name, f))
        for gid in fm.get("gems", []):
            if gid not in gems:
                errors.append("%s: unknown gem %s" % (name, gid))

    for school, texts in source_texts(root, source).items():
        for i, g in gems.items():
            q = norm(g.get("quote", ""))
            if not q or (source is None and school_of(i) != school):
                continue
            found = [n + 1 for n, pg in enumerate(texts) if q in pg]
            if not found:
                errors.append("%s: quote not found in source" % i)
            elif len(texts) > 1 and g.get("page") and str(g.get("page")) not in [str(n) for n in found]:
                errors.append("%s: page %s but quote is on page %s" % (i, g.get("page"), found[0]))
    for i, g in gems.items():
        if (g.get("layer") or "rule") == "rule" and not (g.get("page") or g.get("where")):
            errors.append("%s: a rule needs a page or a 'where' pointer into its source" % i)

    return errors, warnings, len(gems)


def cmd_check(root: Path, source: Path = None) -> int:
    errors, warnings, n = check_problems(root, source)
    for w in warnings:
        print("warn:  " + w)
    for e in errors:
        print("ERROR: " + e)
    ver = sorted(verified_schools(root)) if source is None else ["all"]
    print("%d gems, %d errors, %d warnings%s" % (n, len(errors), len(warnings),
          ", quotes verified against source for: " + ", ".join(ver) if ver else ""))
    return 1 if errors else 0


def cmd_tensions(root: Path) -> int:
    gems, _ = load_gems(root)
    for row in axis_table(gems, load_all_axes(root)):
        print("%s  [%s]" % (row["name"], row["status"]))
        for p in row["poles"]:
            print("   %-12s %s" % (p, ", ".join(s.replace("dalio.rules.work.", "") for s in row["by_pole"][p]) or "-"))
        if row["routers"]:
            print("   routers      " + ", ".join(s.replace("dalio.rules.work.", "") for s in row["routers"]))
    return 0


def _dependents(gems: dict, extra=()) -> dict:
    rev = {i: set() for i in gems}
    for i, ds in dep_edges(gems, extra).items():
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
    deps = sorted(_transitive(_dependents(gems, placed_edges(root, gems)), gem_id))
    print("%d transitive dependents of %s" % (len(deps), gem_id))
    for d in deps:
        print("  " + d)
    return 0


def cmd_roots(root: Path) -> int:
    gems, _ = load_gems(root)
    pe = placed_edges(root, gems)
    rev, edges = _dependents(gems, pe), dep_edges(gems, pe)
    rows = [(len(_transitive(rev, i)), i) for i in gems if not edges[i]]
    for n, i in sorted(rows, reverse=True):
        if n:
            print("%3d dependents  %s  (%s)" % (n, i, gems[i]["title"]))
    return 0


def cmd_gaps(root: Path) -> int:
    gems, _ = load_gems(root)
    nof_a = [i for i, g in gems.items() if g.get("falsifier") and g.get("kind") == "empirical-claim" and not g.get("assumes")]
    print("%d empirical claims state a falsifier but not the assumptions its test depends on" % len(nof_a))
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


def cmd_clashes(root: Path) -> int:
    gems, _ = load_gems(root)
    pairs, errors = clash_pairs(gems, load_all_axes(root))
    for p in pairs:
        print("%s  vs  %s   [%s]" % (p["a"].replace("dalio.rules.work.", ""), p["b"].replace("dalio.rules.work.", ""),
                                     ", ".join(a["name"] for a in p["axes"])))
        print("    " + p["reason"])
    for e in errors:
        print("ERROR: " + e)
    print("%d clashes" % len(pairs))
    return 1 if errors else 0


def cmd_weighs(root: Path) -> int:
    gems, _ = load_gems(root)
    pairs, errors = tension_pairs(gems, load_all_axes(root))
    for p in pairs:
        print("%s  and  %s   [%s]" % (p["a"].replace("dalio.rules.work.", ""), p["b"].replace("dalio.rules.work.", ""),
                                      ", ".join(a["name"] for a in p["axes"])))
        print("    " + p["reason"])
    for e in errors:
        print("ERROR: " + e)
    print("%d tensions to weigh" % len(pairs))
    return 1 if errors else 0


def doubt_items(root: Path) -> list:
    """[(gem id, confidence, reason)] for every gem with a valid `doubt:`, least sure first."""
    gems, _ = load_gems(root)
    rows = [(i, d[0], d[1]) for i, g in gems.items() for d in [doubt_of(g)] if d]
    return sorted(rows, key=lambda r: (r[1], r[0]))


def cmd_doubts(root: Path) -> int:
    """Gems I am unsure about, least sure first, each with why."""
    rows = doubt_items(root)
    for i, conf, reason in rows:
        print("%.2f  %s\n      %s" % (conf, i, reason))
    print("%d gems carry a doubt" % len(rows))
    return 0


def cmd_coverage(root: Path) -> int:
    from collections import Counter
    gems, _ = load_gems(root)
    for pf in sorted((root / "gems").rglob("placement.txt")):
        school = pf.parent.name
        index = OL.load_index(root / "outline" / (school + ".txt"))
        pls = OL.load_placements(pf)
        want = [i for i in index if i["level"] in ("top", "mid")]
        placed = [i for i in want if pls.get(i["ref"], {}).get("primary")]
        print("%s: %d of %d top and mid-level principles placed under a tenet" % (school, len(placed), len(want)))
        print("agreement among judges: " + ", ".join("%s=%d" % kv for kv in sorted(Counter(pls[i["ref"]]["agreement"] for i in want if i["ref"] in pls).items(), reverse=True)))
        per = Counter(pls[i["ref"]]["primary"] for i in want if pls.get(i["ref"], {}).get("primary") and i["level"] == "mid")
        for c, n in per.most_common():
            print("  %3d mid-level  %s" % (n, c))
        for i in want:
            pl = pls.get(i["ref"])
            if not pl or not pl["primary"]:
                print("  unplaced: %s  (judges named: %s)" % (i["ref"], ", ".join(pl["candidates"]) if pl else "-"))
    return 0


def cmd_usage(root: Path) -> int:
    """Which tenets of which school rest on each foundation principle, and how many rules sit under each tenet. No model calls."""
    gems, _ = load_gems(root)
    rev = _dependents(gems, placed_edges(root, gems))
    schools = {s: v["name"] for s, v in load_schools(root).items() if s != "foundation"}
    for fid in sorted(i for i, g in gems.items() if g.get("layer") == "foundation"):
        print("%s  (%d gems rest on it in all)" % (fid, len(_transitive(rev, fid))))
        for sid, name in schools.items():
            kids = sorted(k for k in rev[fid] if gems[k].get("layer") == "tenet" and school_of(k) == sid)
            if kids:
                print("   %-22s %d tenets" % (name, len(kids)))
                pl = OL.load_placements(root / "gems" / sid / "placement.txt")
                for k in kids:
                    rules = [r for r in rev[k] if gems[r].get("layer", "rule") == "rule"]
                    slug = k.split(".")[-1]
                    placed = sum(1 for p in pl.values() if p["primary"] == slug)
                    extra = ("%3d book principles placed, " % placed) if pl else ""
                    print("      %-34s %s%2d written as gems  %s" % (slug, extra, len(rules), gems[k].get("grounding", "")))
    native = [i for i, g in gems.items() if g.get("grounding") == "native"]
    print("native (not derived from the foundation): " + (", ".join(sorted(native)) or "none"))
    return 0


def unchecked_items(root: Path) -> tuple:
    """(todo, rows): ids of tenets, foundation principles and findings with no check by anyone but the drafter, and every such record as (id, record)."""
    gems, _ = load_gems(root)
    findings, _ = load_findings(root)
    rows = [(i, g) for i, g in gems.items() if g.get("layer") in ("tenet", "foundation")] + [(f["id"], f) for f in findings]
    todo = []
    for i, g in rows:
        who = {x.split("::")[0].strip() for x in g.get("checked_by", [])} - {DRAFTER}
        if not who:
            todo.append(i)
    return todo, rows


def cmd_unchecked(root: Path) -> int:
    """Tenets and findings with no check by anyone but the drafter, and foundation principles likewise."""
    todo, rows = unchecked_items(root)
    per = {}
    for i in todo:
        per.setdefault(i.split(".")[0], []).append(i)
    for k, v in sorted(per.items()):
        print("%-14s %d unchecked" % (k, len(v)))
    print("%d of %d tenets, foundation principles and findings have no check by anyone but the drafter (%s)" % (len(todo), len(rows), DRAFTER))
    return 0


def cmd_history(root: Path) -> int:
    """Revisions: which gem replaced or amended which, what was revised (a principle or a judgment), and why."""
    gems, _ = load_gems(root)
    n = 0
    for i, g in sorted(gems.items()):
        for item in g.get("revises", []):
            tgt, kind, why = [x.strip() for x in item.split("::")][:3]
            print("%s revises %s\n    revised the %s: %s\n    now: %s / was: %s" % (i, tgt, kind, why, g.get("status", ""), gems.get(tgt, {}).get("status", "?")))
            n += 1
    print("%d revisions" % n if n else "no revisions recorded yet")
    return 0


def cmd_context(root: Path) -> int:
    """Gem-only rule set (no source notes, no findings) for divergence tests."""
    gems, _ = load_gems(root)
    print("RULE SET (unattributed). Each rule: id | applies when | do | short quote from the rule text")
    print()
    for i in sorted(gems, key=lambda s: [int(x) if x.isdigit() else x for x in re.split(r"[.]", s)]):
        g = gems[i]
        print('%s | WHEN: %s | DO: %s | "%s"' % (i.replace("dalio.rules.work.", ""), g["applies_when"],
                                                 g["prescribes"], g["quote"]))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=ROOT)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("--source", type=Path, help="override: verify every quote against this one file (default: each school's own source in gems/schools.txt)")
    sub.add_parser("tensions")
    d = sub.add_parser("deps")
    d.add_argument("gem_id")
    sub.add_parser("roots")
    sub.add_parser("gaps")
    sub.add_parser("summary")
    sub.add_parser("context")
    sub.add_parser("clashes")
    sub.add_parser("weighs")
    sub.add_parser("doubts")
    sub.add_parser("coverage")
    sub.add_parser("usage")
    sub.add_parser("unchecked")
    sub.add_parser("history")
    a = ap.parse_args(argv)
    if a.cmd == "check":
        return cmd_check(a.root, a.source)
    if a.cmd == "deps":
        return cmd_deps(a.root, a.gem_id)
    return {"tensions": cmd_tensions, "roots": cmd_roots, "gaps": cmd_gaps,
            "summary": cmd_summary, "context": cmd_context, "clashes": cmd_clashes, "weighs": cmd_weighs, "doubts": cmd_doubts, "coverage": cmd_coverage, "usage": cmd_usage, "unchecked": cmd_unchecked, "history": cmd_history}[a.cmd](a.root)


if __name__ == "__main__":
    sys.exit(main())
