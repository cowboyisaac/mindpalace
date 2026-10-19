#!/usr/bin/env python3
"""Decision ledger: pre-registered predictions, resolved later and scored. Stdlib; no model calls.

    python3 tools/ledger.py add --claim "..." --p 0.7 --resolve-by 2026-12-01 --criteria "..." \\
        --principles berkshire.tenets.margin-of-safety,foundation.survival [--domain investing] [--why "reasoning"]
    python3 tools/ledger.py resolve ID yes|no [--note "..."]
    python3 tools/ledger.py due              # unresolved predictions that are due or due within 14 days
    python3 tools/ledger.py score            # Brier score and calibration, overall and by school, principle and domain
    python3 tools/ledger.py progress         # per school: right calls so far against fixes that patched findings

A ledger entry records, at decision time, a claim, a probability, how it will be judged, and which principles were used. It is
append-only in spirit: git history is the tamper evidence, and a resolution can be written once.
"""
from __future__ import annotations

import argparse
import datetime
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gems as G  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
MIN_RESOLVED = 10


def load(root: Path) -> list:
    out = []
    d = root / "ledger"
    if not d.is_dir():
        return out
    for p in sorted(d.glob("*.md")):
        try:
            fm, body = G.parse_text(p.read_text(encoding="utf-8"))
        except ValueError as e:
            fm, body = {"_error": str(e)}, ""
        fm["_path"], fm["_body"], fm["_stem"] = p, body, p.stem
        out.append(fm)
    return out


def validate(root: Path, gems: dict) -> list:
    errors = []
    for r in load(root):
        n = r["_path"].name
        if "_error" in r:
            errors.append("ledger/%s: %s" % (n, r["_error"]))
            continue
        if r.get("id") != "ledger." + r["_stem"]:
            errors.append("ledger/%s: id must be ledger.%s" % (n, r["_stem"]))
        for f in ("claim", "criteria", "domain"):
            if not r.get(f):
                errors.append("ledger/%s: missing %s" % (n, f))
        try:
            if not 0 < float(r.get("p", "")) < 1:
                raise ValueError
        except ValueError:
            errors.append("ledger/%s: p must be a number strictly between 0 and 1" % n)
        for f in ("created", "resolve_by"):
            if not DATE.fullmatch(r.get(f, "")):
                errors.append("ledger/%s: %s must be YYYY-MM-DD" % (n, f))
        if not r.get("principles"):
            errors.append("ledger/%s: name the principles used (a prediction with no principle cannot test one)" % n)
        for pid in r.get("principles", []):
            if pid not in gems:
                errors.append("ledger/%s: unknown principle %s" % (n, pid))
        out = r.get("outcome", "")
        if out not in ("", "yes", "no"):
            errors.append("ledger/%s: outcome must be yes or no" % n)
        if out and not DATE.fullmatch(r.get("resolved_on", "")):
            errors.append("ledger/%s: a resolved prediction needs resolved_on: YYYY-MM-DD" % n)
    return errors


def resolved(rows: list) -> list:
    return [r for r in rows if r.get("outcome") in ("yes", "no") and "_error" not in r]


def brier(rows: list) -> float:
    return sum((float(r["p"]) - (1.0 if r["outcome"] == "yes" else 0.0)) ** 2 for r in rows) / len(rows)


def right_call(r: dict) -> bool:
    return (float(r["p"]) >= 0.5) == (r["outcome"] == "yes")


def groups(rows: list):
    by = {"school": defaultdict(list), "principle": defaultdict(list), "domain": defaultdict(list)}
    for r in rows:
        by["domain"][r.get("domain", "")].append(r)
        for pid in r.get("principles", []):
            by["principle"][pid].append(r)
            by["school"][G.school_of(pid)].append(r)
    return by


def cmd_score(root: Path) -> int:
    rows = resolved(load(root))
    print("%d predictions resolved of %d logged" % (len(rows), len(load(root))))
    if not rows:
        return 0
    print("Brier score (0 is perfect, 0.25 is always saying 50%%): %.3f   right calls: %d of %d" % (brier(rows), sum(right_call(r) for r in rows), len(rows)))
    bins = [(0.0, 0.2), (0.2, 0.4), (0.4, 0.6), (0.6, 0.8), (0.8, 1.0001)]
    print("calibration (said / happened):")
    for lo, hi in bins:
        b = [r for r in rows if lo <= float(r["p"]) < hi]
        if b:
            print("   %.1f to %.1f   n=%-3d  %.2f" % (lo, min(hi, 1.0), len(b), sum(r["outcome"] == "yes" for r in b) / len(b)))
    by = groups(rows)
    for label in ("school", "principle", "domain"):
        print("by %s:" % label)
        for k, v in sorted(by[label].items()):
            print("   %-52s n=%-3d Brier %.3f" % (k, len(v), brier(v)))
    return 0


def cmd_due(root: Path) -> int:
    today = datetime.date.today()
    rows = [r for r in load(root) if r.get("outcome", "") == "" and "_error" not in r]
    soon = []
    for r in rows:
        try:
            days = (datetime.date.fromisoformat(r["resolve_by"]) - today).days
        except (KeyError, ValueError):
            continue
        if days <= 14:
            soon.append((days, r))
    for days, r in sorted(soon, key=lambda x: x[0]):
        print("%s  %s  p=%s  %s" % ("OVERDUE" if days < 0 else "in %d days" % days, r["id"], r["p"], r["claim"]))
    print("%d unresolved, %d due or due within 14 days" % (len(rows), len(soon)))
    return 0


def progress_rows(root: Path) -> list:
    """A school is progressive while it makes predictions that come true; fixes that only patch findings do not count in its favour."""
    findings, _ = G.load_findings(root)
    by = groups(resolved(load(root)))["school"]
    out = []
    for sid in sorted(s for s in G.load_schools(root) if s != "foundation"):
        mine = by.get(sid, [])
        patches = sum(1 for f in findings if f.get("status") == "applied" and f.get("gems") and G.school_of(f["gems"][0]) == sid)
        right = sum(right_call(r) for r in mine)
        if len(mine) < MIN_RESOLVED:
            verdict = "insufficient data (needs %d resolved predictions)" % MIN_RESOLVED
        elif right > patches:
            verdict = "progressive (right calls outnumber patches)"
        else:
            verdict = "degenerating (patches outnumber right calls)"
        out.append({"school": sid, "resolved": len(mine), "right": right, "brier": brier(mine) if mine else None, "patches": patches, "verdict": verdict})
    return out


def cmd_progress(root: Path) -> int:
    print("%-14s %8s %9s %11s %8s   verdict" % ("school", "resolved", "right", "Brier", "patches"))
    for r in progress_rows(root):
        print("%-14s %8d %9d %11s %8d   %s" % (r["school"], r["resolved"], r["right"], ("%.3f" % r["brier"]) if r["brier"] is not None else "-", r["patches"], r["verdict"]))
    return 0


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:48]


def add_entry(root: Path, claim: str, p: float, resolve_by: str, criteria: str, principles: list, domain: str = "general", why: str = "") -> tuple:
    """Write a new prediction. Returns (ok, lines, path); lines are the messages the CLI prints."""
    for label, v in (("claim", claim), ("criteria", criteria), ("domain", domain)):
        if "\n" in v or "\r" in v:
            return False, ["ERROR: %s must be one line" % label], None
    gems, _ = G.load_gems(root)
    pids = [x.strip() for x in principles if x.strip()]
    stem = "%s-%s" % (datetime.date.today().isoformat(), slug(claim))
    path = root / "ledger" / (stem + ".md")
    if path.exists():
        return False, ["already exists: %s" % path], None
    text = "---\nid: ledger.%s\nclaim: \"%s\"\np: %s\nresolve_by: %s\ncriteria: \"%s\"\nprinciples: [%s]\ndomain: %s\ncreated: %s\noutcome:\nresolved_on:\n---\n\n%s\n" % (
        stem, claim.replace('"', "'"), p, resolve_by, criteria.replace('"', "'"), ", ".join(pids), domain, datetime.date.today().isoformat(), why or "")
    path.parent.mkdir(exist_ok=True)
    path.write_text(text, encoding="utf-8")
    errs = [e for e in validate(root, gems) if path.name in e]
    if errs:
        path.unlink()
        return False, ["ERROR: " + e for e in errs] + ["not written"], None
    return True, ["wrote %s" % path.relative_to(root)], path


def cmd_add(a) -> int:
    ok, lines, _ = add_entry(a.root, a.claim, a.p, a.resolve_by, a.criteria, a.principles.split(","), a.domain, a.why)
    print("\n".join(lines))
    return 0 if ok else 1


def resolve_entry(root: Path, entry_id: str, outcome: str, note: str = "") -> tuple:
    """Resolve an open prediction, once. Returns (ok, message)."""
    for r in load(root):
        if r.get("id") == entry_id or r["_stem"] == entry_id:
            if r.get("outcome"):
                return False, "already resolved (%s); a resolution is written once" % r["outcome"]
            p = r["_path"]
            t = p.read_text(encoding="utf-8")
            t = re.sub(r"^outcome:.*$", "outcome: " + outcome, t, count=1, flags=re.M)
            t = re.sub(r"^resolved_on:.*$", "resolved_on: " + datetime.date.today().isoformat(), t, count=1, flags=re.M)
            if note:
                t = t.rstrip("\n") + "\n\nResolved %s: %s %s\n" % (datetime.date.today().isoformat(), outcome, note)
            p.write_text(t, encoding="utf-8")
            return True, "resolved %s: %s (said %s)" % (r["id"], outcome, r["p"])
    return False, "no ledger entry %r" % entry_id


def cmd_resolve(a) -> int:
    ok, msg = resolve_entry(a.root, a.id, a.outcome, a.note)
    print(msg)
    return 0 if ok else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, default=ROOT)
    sub = ap.add_subparsers(dest="cmd", required=True)
    ad = sub.add_parser("add")
    ad.add_argument("--claim", required=True)
    ad.add_argument("--p", required=True, type=float)
    ad.add_argument("--resolve-by", required=True, dest="resolve_by")
    ad.add_argument("--criteria", required=True)
    ad.add_argument("--principles", required=True)
    ad.add_argument("--domain", default="general")
    ad.add_argument("--why", default="")
    rs = sub.add_parser("resolve")
    rs.add_argument("id")
    rs.add_argument("outcome", choices=["yes", "no"])
    rs.add_argument("--note", default="")
    for name in ("due", "score", "progress"):
        sub.add_parser(name)
    a = ap.parse_args(argv)
    return {"add": cmd_add, "resolve": cmd_resolve}.get(a.cmd, lambda x: {"due": cmd_due, "score": cmd_score, "progress": cmd_progress}[a.cmd](x.root))(a)


if __name__ == "__main__":
    sys.exit(main())
