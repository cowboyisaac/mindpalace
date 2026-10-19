#!/usr/bin/env python3
"""Scaffold a new school: folders, tension list, and its line in gems/schools.txt.

    python3 tools/new_school.py munger "Charlie Munger" "Latticework of mental models" [--source sources/munger.txt]
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("id", help="short id, lowercase letters and digits, used in every gem id")
    ap.add_argument("name")
    ap.add_argument("about")
    ap.add_argument("--source", default="", help="optional local source text (gitignored) to verify quotes against")
    ap.add_argument("--root", type=Path, default=ROOT)
    a = ap.parse_args(argv)
    if not re.fullmatch(r"[a-z][a-z0-9]*", a.id) or a.id in ("foundation", "universal"):
        print("id must be lowercase letters/digits and not 'foundation'")
        return 1
    sch = a.root / "gems" / "schools.txt"
    existing = sch.read_text(encoding="utf-8") if sch.exists() else ""
    if re.search(r"^%s\s*\|" % re.escape(a.id), existing, re.M):
        print("school %r already exists" % a.id)
        return 1
    for d in ("tenets", "rules"):
        (a.root / "gems" / a.id / d).mkdir(parents=True, exist_ok=True)
    axes = a.root / "gems" / a.id / "axes.txt"
    if not axes.exists():
        axes.write_text("# axis-name: pole | pole :: the plain question a reader is asking\n", encoding="utf-8")
    with sch.open("a", encoding="utf-8") as f:
        if existing and not existing.endswith("\n"):
            f.write("\n")
        f.write("%s | %s | %s | %s\n" % (a.id, a.name, a.about, a.source))
    print("created gems/%s/{tenets,rules,axes.txt} and listed it in gems/schools.txt" % a.id)
    print("next: write tenets (derived from the foundation, or native), then rules; run: python3 tools/gems.py check")
    return 0


if __name__ == "__main__":
    sys.exit(main())
