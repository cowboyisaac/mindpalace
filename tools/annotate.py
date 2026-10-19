#!/usr/bin/env python3
"""Append a logged event to a gem: a credence with its basis, or a second-reader check. Stdlib; no model calls.

    python3 tools/annotate.py credence GEM_ID 0.7 --basis "why this number, from what evidence"
    python3 tools/annotate.py check GEM_ID --by isaac [--note "read against the source"]

Both only append (a credence changes only by a dated, reasoned entry), and the checker validates the format. Git history is the audit trail.
"""
from __future__ import annotations

import argparse
import datetime
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gems as G  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def append_item(path: Path, key: str, item: str) -> None:
    lines = path.read_text(encoding="utf-8").split("\n")
    end = next(i for i in range(1, len(lines)) if lines[i] == "---")
    head = next((i for i in range(1, end) if lines[i].startswith(key + ":")), None)
    if head is None:
        at = next((i for i in range(1, end) if lines[i].startswith("created:")), end)
        lines[at:at] = [key + ":", "  - " + item]
    else:
        last = head
        while last + 1 < end and lines[last + 1].startswith("  - "):
            last += 1
        lines.insert(last + 1, "  - " + item)
    path.write_text("\n".join(lines), encoding="utf-8")


def record_check(root: Path, target: str, by: str, note: str = "") -> tuple:
    """Append a second-reader check to a gem or an audit finding. Returns (ok, message). Undoes the write if it breaks the file."""
    if "::" in note or "::" in by or "\n" in note or "\n" in by:
        return False, "'::' and line breaks are reserved"
    gems, _ = G.load_gems(root)
    findings, _ = G.load_findings(root)
    path = gems[target]["_path"] if target in gems else next((f["_path"] for f in findings if f.get("id") == target), None)
    if path is None:
        return False, "unknown gem or finding %s" % target
    before = path.read_text(encoding="utf-8")
    append_item(path, "checked_by", "%s :: %s :: %s" % (by, datetime.date.today().isoformat(), note))
    errors, _, _ = G.check_problems(root)
    mine = [e for e in errors if target in e]
    if mine:
        path.write_text(before, encoding="utf-8")
        return False, "; ".join(mine)
    return True, "recorded on %s" % target


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, default=ROOT)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("credence")
    c.add_argument("gem")
    c.add_argument("p", type=float)
    c.add_argument("--basis", required=True)
    k = sub.add_parser("check")
    k.add_argument("gem")
    k.add_argument("--by", required=True)
    k.add_argument("--note", default="")
    a = ap.parse_args(argv)
    gems, _ = G.load_gems(a.root)
    if a.gem not in gems:
        print("unknown gem %s" % a.gem)
        return 1
    today = datetime.date.today().isoformat()
    if a.cmd == "credence":
        if not 0 <= a.p <= 1 or "|" in a.basis:
            print("p must be between 0 and 1 and the basis must not contain '|'")
            return 1
        append_item(gems[a.gem]["_path"], "credence_log", "%s | %s | %s" % (today, a.p, a.basis))
    else:
        if "::" in a.note or "::" in a.by:
            print("'::' is reserved")
            return 1
        append_item(gems[a.gem]["_path"], "checked_by", "%s :: %s :: %s" % (a.by, today, a.note))
    errors, _, _ = G.check_problems(a.root)
    mine = [e for e in errors if a.gem in e]
    for e in mine:
        print("ERROR: " + e)
    print("recorded on %s" % a.gem)
    return 1 if mine else 0


if __name__ == "__main__":
    sys.exit(main())
