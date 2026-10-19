#!/usr/bin/env python3
"""Outline of a source book: refs, levels and parents (committed), headings (read from a local copy, display only).

    python3 tools/outline.py build --source sources/principles.txt --out outline/dalio.txt
    python3 tools/outline.py show  --source sources/principles.txt [--levels top,mid]
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SECTIONS = {
    "life": (r"^\s*PART II: LIFE PRINCIPLES\s*$", r"^\s*PART III"),
    "work": (r"^\s*PART III: WORK PRINCIPLES\s*$", r"^\s*Work Principles is written for those"),
}
TOP = re.compile(r"^\s*(\d{1,2})\s+(\S.*)$")
MID = re.compile(r"^\s*(\d{1,2}\.\d{1,2})\s+(\S.*)$")
SUB = re.compile(r"^\s*([a-z])\.\s+(\S.*)$")
HEADER = re.compile(r"^\s*(TO [A-Z ]+\.|PART |SUMMARY|LIFE PRINCIPLES|WORK PRINCIPLES)")

_JOIN = re.compile(r"\b(any|every|some) (thing|one|body|where)\b")
_Y = re.compile(r"\by (ou|our|ours|ourself|ourselves)\b")
_WORDS = None


def _words() -> set:
    global _WORDS
    if _WORDS is None:
        p = Path("/usr/share/dict/words")
        _WORDS = {w.strip().lower() for w in p.read_text(errors="ignore").splitlines()} if p.exists() else set()
    return _WORDS


def normalize(text: str) -> str:
    """Undo pdf-extraction artifacts like 'y ou', 'sy stem', 'any thing'. Display only."""
    text = _Y.sub(lambda m: "y" + m.group(1), text)
    text = _JOIN.sub(lambda m: m.group(1) + m.group(2), text)
    words = _words()
    if words:
        toks, out, i = text.split(" "), [], 0
        while i < len(toks):
            a = toks[i]
            if i + 1 < len(toks):
                core_a = re.sub(r"\W", "", a).lower()
                b = toks[i + 1]
                core_b = re.sub(r"\W", "", b).lower()
                if core_a.endswith("y") and core_b and (core_a + core_b) in words and (core_a not in words or core_b not in words):
                    out.append(a + b)
                    i += 2
                    continue
            out.append(a)
            i += 1
        text = " ".join(out)
    return text.replace("’", "'").strip()


def parse_outline(text: str) -> list:
    lines = text.replace("\f", "").split("\n")
    items = []
    for prefix, (start, end) in SECTIONS.items():
        s = next((i for i, l in enumerate(lines) if re.match(start, l)), None)
        if s is None:
            continue
        e = next((i for i in range(s + 1, len(lines)) if re.match(end, lines[i])), len(lines))
        top = mid = None
        last = None
        for raw in lines[s + 1:e]:
            line = raw.rstrip()
            if not line.strip() or HEADER.match(line):
                continue
            m = MID.match(line)
            if m and top is not None:
                mid = m.group(1)
                last = {"ref": "%s:%s" % (prefix, mid), "level": "mid", "parent": "%s:%s" % (prefix, top), "title": m.group(2)}
                items.append(last)
                continue
            m = SUB.match(line)
            if m and mid is not None:
                last = {"ref": "%s:%s.%s" % (prefix, mid, m.group(1)), "level": "sub", "parent": "%s:%s" % (prefix, mid), "title": m.group(2)}
                items.append(last)
                continue
            m = TOP.match(line)
            if m:
                top, mid = m.group(1), None
                last = {"ref": "%s:%s" % (prefix, top), "level": "top", "parent": "", "title": m.group(2)}
                items.append(last)
                continue
            if last is not None:
                last["title"] += " " + line.strip()
    for it in items:
        it["title"] = normalize(it["title"])
    return items


def write_index(items: list, out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    lines = ["# ref level parent  (ids only; headings are read from a local copy of the source)"]
    lines += ["%s %s %s" % (i["ref"], i["level"], i["parent"] or "-") for i in items]
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")


def load_index(path: Path) -> list:
    items = []
    if not path.exists():
        return items
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        ref, level, parent = line.split()
        items.append({"ref": ref, "level": level, "parent": "" if parent == "-" else parent})
    return items


def load_titles(source: Path) -> dict:
    if not source.exists():
        return {}
    return {i["ref"]: i["title"] for i in parse_outline(source.read_text(encoding="utf-8"))}


def load_placements(path: Path) -> dict:
    """ref | primary | secondary | agreement | candidates ; '-' means none."""
    out = {}
    if not path.exists():
        return out
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [x.strip() for x in line.split("|")]
        parts += ["-"] * (5 - len(parts))
        ref, primary, secondary, agree, cands = parts[:5]
        out[ref] = {"ref": ref, "primary": None if primary == "-" else primary,
                    "secondary": None if secondary == "-" else secondary, "agreement": agree,
                    "candidates": [] if cands in ("-", "") else cands.split(",")}
    return out


def merge_judges(files: list, refs: list) -> list:
    """Majority vote over independent judges. A primary needs at least 2 votes; otherwise the item is unplaced."""
    import json
    from collections import Counter
    judges = []
    for f in files:
        rows = {}
        for line in Path(f).read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line:
                r = json.loads(line)
                rows[r["ref"]] = r
        judges.append(rows)
    n = len(judges)
    lines = ["# ref | primary | secondary | agreement | candidates   (merged from %d independent judges; '-' = none)" % n]
    for ref in refs:
        rows = [j[ref] for j in judges if ref in j]
        prim = Counter(r.get("primary") for r in rows)
        top, k = prim.most_common(1)[0] if prim else (None, 0)
        if top and top != "none" and k >= 2:
            mentions = Counter()
            for r in rows:
                if r.get("primary") != top and r.get("primary") not in (None, "none"):
                    mentions[r["primary"]] += 1
                if r.get("secondary") and r["secondary"] != top:
                    mentions[r["secondary"]] += 1
            sec = next((c for c, m in mentions.most_common() if m >= 2), "-")
            lines.append("%s | %s | %s | %d/%d | -" % (ref, top, sec, k, n))
        else:
            cands = sorted({r.get("primary") or "none" for r in rows})
            lines.append("%s | - | - | %d/%d | %s" % (ref, k, n, ",".join(cands)))
    return lines


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--source", type=Path, required=True)
    b.add_argument("--out", type=Path, required=True)
    s = sub.add_parser("show")
    s.add_argument("--source", type=Path, required=True)
    s.add_argument("--levels", default="top,mid,sub")
    pl = sub.add_parser("place")
    pl.add_argument("--judges", nargs="+", required=True)
    pl.add_argument("--index", type=Path, required=True)
    pl.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    if a.cmd == "place":
        refs = [i["ref"] for i in load_index(a.index) if i["level"] in ("top", "mid")]
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text("\n".join(merge_judges(a.judges, refs)) + "\n", encoding="utf-8")
        print("wrote %s (%d items)" % (a.out, len(refs)))
        return 0
    items = parse_outline(a.source.read_text(encoding="utf-8"))
    if a.cmd == "build":
        write_index(items, a.out)
        counts = {}
        for i in items:
            k = i["ref"].split(":")[0] + "/" + i["level"]
            counts[k] = counts.get(k, 0) + 1
        print("wrote %s: %s" % (a.out, ", ".join("%s=%d" % kv for kv in sorted(counts.items()))))
    else:
        want = set(a.levels.split(","))
        for i in items:
            if i["level"] in want:
                print("%-12s %s" % (i["ref"], i["title"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
