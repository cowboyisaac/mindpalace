#!/usr/bin/env python3
"""Does the rubric work? Tests each mechanical lint rule against what reviewers actually decided. Stdlib; no model calls.

    python3 tools/rubric.py report             # per-criterion precision/recall, uncovered reasons, Goodhart guard
    python3 tools/rubric.py propose [--write]  # DRAFT rubric edits for the owner; never edits tools/rubric.json

Reads audits/reviews/log.jsonl, one JSON object per line, appended by the explorer's review queue:
  {"ts", "gem", "reviewer", "verdict": "checked"|"sent_back", "reason": criterion id | "other" | "", "note",
   "rubric_version", "lint": [criterion ids flagged at review time], "my_confidence": 0.55 | null}
my_confidence is my own confidence in the gem as I had it (from its `doubt:`), recorded so it can be scored against the
reviewer's verdict (see "My calibration" in the report). Older lines without it are ignored there.

Like `ledger.py progress`, it gives no verdict below 10 reviews. Nothing here changes the rubric: the owner reads the
proposals and bumps the version by hand. Known risk (Goodhart): a gem can be edited to pass the lint without getting
better, so the report checks whether a rising lint pass rate is matched by rising reviewer acceptance.
"""
from __future__ import annotations

import argparse
import datetime
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gemlint as L  # noqa: E402
import gems as G  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MIN_REVIEWS = 10
MIN_FLAGGED = 3
CAL_BINS = ((0.0, 0.3, "under 0.3"), (0.3, 0.5, "0.3 to 0.5"), (0.5, 0.7, "0.5 to 0.7"), (0.7, 1.01, "0.7 or more"))
LOG_REL = Path("audits") / "reviews" / "log.jsonl"
VERDICTS = ("checked", "sent_back")


def load_log(root: Path) -> tuple:
    """(entries, malformed_line_count). A missing log is an empty log."""
    p = Path(root) / LOG_REL
    if not p.is_file():
        return [], 0
    out, bad = [], 0
    for line in p.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            e = json.loads(line)
        except ValueError:
            bad += 1
            continue
        if isinstance(e, dict) and e.get("verdict") in VERDICTS and e.get("gem"):
            out.append(e)
        else:
            bad += 1
    return out, bad


def _rate(num: int, den: int):
    return num / den if den else None


def _pct(x) -> str:
    return "-" if x is None else "%d%%" % round(x * 100)


def _note_key(note: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", (note or "").lower())).strip()


def calibration(log: list) -> dict:
    """My stated confidence against the reviewer's verdict. Outcome 1 = checked (they agreed with the gem as I had it),
    0 = sent back. Entries without a numeric my_confidence are ignored. Gives no verdict below MIN_REVIEWS."""
    rows = []
    for e in log:
        c = e.get("my_confidence")
        if isinstance(c, (int, float)) and not isinstance(c, bool) and 0 < c < 1:
            rows.append((float(c), 1 if e["verdict"] == "checked" else 0))
    n = len(rows)
    out = {"n": n, "enough": n >= MIN_REVIEWS, "mean_conf": None, "agreed": None, "brier": None, "bins": []}
    if n:
        out["mean_conf"] = sum(c for c, _ in rows) / n
        out["agreed"] = sum(o for _, o in rows) / n
        out["brier"] = sum((c - o) ** 2 for c, o in rows) / n
    for lo, hi, label in CAL_BINS:
        b = [(c, o) for c, o in rows if lo <= c < hi]
        if b:
            out["bins"].append({"label": label, "n": len(b), "mean_conf": sum(c for c, _ in b) / len(b), "agreed": sum(o for _, o in b) / len(b)})
    return out


def analyse(root: Path) -> dict:
    root = Path(root)
    log, bad = load_log(root)
    rubric = L.load_rubric()
    crit = {c["id"]: c for c in rubric["criteria"]}
    mech = [c["id"] for c in rubric["criteria"] if c["check"] == "mechanical"]
    n = len(log)
    sent = [e for e in log if e["verdict"] == "sent_back"]
    res = {"n": n, "bad_lines": bad, "checked": n - len(sent), "sent_back": len(sent), "rubric_version": rubric["version"],
           "enough": n >= MIN_REVIEWS, "base_rate": _rate(len(sent), n), "criteria": {}, "uncovered": [], "halves": None, "current": None,
           "calibration": calibration(log)}
    for cid in mech:
        flagged = [e for e in log if cid in (e.get("lint") or [])]
        tp = sum(1 for e in flagged if e["verdict"] == "sent_back")
        for_it = [e for e in sent if e.get("reason") == cid]
        caught = sum(1 for e in for_it if cid in (e.get("lint") or []))
        res["criteria"][cid] = {"flagged": len(flagged), "sent_back": tp, "checked": len(flagged) - tp,
                                "precision": _rate(tp, len(flagged)), "reason_total": len(for_it), "reason_caught": caught,
                                "recall": _rate(caught, len(for_it))}
    judg = {c["id"] for c in rubric["criteria"] if c["check"] == "judgment"}
    res["judgment_reasons"] = {cid: sum(1 for e in sent if e.get("reason") == cid) for cid in judg}
    groups, codes = Counter(), Counter()
    for e in sent:
        r = e.get("reason") or ""
        if r in crit or r == "":
            continue
        if r == "other":
            groups[_note_key(e.get("note", "")) or "(no note)"] += 1
        else:
            codes[r] += 1
    res["uncovered"] = [("note", k, v) for k, v in groups.most_common()] + [("code", k, v) for k, v in codes.most_common()]
    ordered = sorted(log, key=lambda e: e.get("ts") or "")
    if n >= MIN_REVIEWS:
        h = n // 2
        parts = (ordered[:h], ordered[h:])
        res["halves"] = [{"n": len(p), "accept": _rate(sum(1 for e in p if e["verdict"] == "checked"), len(p)),
                          "lint_pass": _rate(sum(1 for e in p if not e.get("lint")), len(p))} for p in parts]
    if (root / "gems").is_dir():
        gs, _ = G.load_gems(root)
        flagged = L.lint_all(root)
        res["current"] = {"gems": len(gs), "flagged": len(flagged), "pass_rate": _rate(len(gs) - len(flagged), len(gs))}
    return res


def goodhart_warning(res: dict):
    h = res.get("halves")
    if not h:
        return None
    a, b = h
    if a["lint_pass"] is None or b["lint_pass"] is None:
        return None
    if b["lint_pass"] > a["lint_pass"] and b["accept"] <= a["accept"]:
        return ("Goodhart risk: the lint pass rate rose (%s to %s) but reviewer acceptance did not (%s to %s). "
                "Gems may be changing to satisfy the lint without getting better. Read recent sent-back notes before trusting the lint."
                % (_pct(a["lint_pass"]), _pct(b["lint_pass"]), _pct(a["accept"]), _pct(b["accept"])))
    return None


def cmd_report(root: Path) -> int:
    res = analyse(root)
    print("%d reviews (%d checked, %d sent back) under rubric v%d%s" % (
        res["n"], res["checked"], res["sent_back"], res["rubric_version"],
        ("; %d unreadable log lines skipped" % res["bad_lines"]) if res["bad_lines"] else ""))
    if res["current"]:
        c = res["current"]
        print("palace now: %d of %d gems pass every mechanical check (%s)" % (c["gems"] - c["flagged"], c["gems"], _pct(c["pass_rate"])))
    cal = res["calibration"]
    print("\nMy calibration (how sure I said I was, against what you decided)")
    if not cal["enough"]:
        print("  insufficient data (needs %d reviews with a stated confidence); %d so far" % (MIN_REVIEWS, cal["n"]))
    else:
        print("  %d reviews with a stated confidence: I averaged %s sure, you agreed with the gem as I had it %s of the time, Brier %.3f (always saying 50%% scores 0.250; lower is better)"
              % (cal["n"], _pct(cal["mean_conf"]), _pct(cal["agreed"]), cal["brier"]))
        gap = cal["mean_conf"] - cal["agreed"]
        print("  reading: " + ("I am overconfident: I claim more certainty than you confirm." if gap > 0.1 else
                              "I am underconfident: you confirm more than I claim." if gap < -0.1 else "my stated confidence is about right so far."))
        print("  %-14s %4s %12s %16s" % ("confidence", "n", "I said", "you agreed"))
        for b in cal["bins"]:
            print("  %-14s %4d %12s %16s" % (b["label"], b["n"], _pct(b["mean_conf"]), _pct(b["agreed"])))
    if not res["enough"]:
        print("\nverdict: insufficient data (needs %d reviews)" % MIN_REVIEWS)
        return 0
    print("\nDo the mechanical flags predict being sent back? (base rate of sent back: %s)" % _pct(res["base_rate"]))
    print("%-22s %7s %9s %10s %8s %8s   reading" % ("criterion", "flagged", "sent back", "precision", "caught", "recall"))
    for cid, s in res["criteria"].items():
        if s["flagged"] < MIN_FLAGGED:
            reading = "too few flagged to judge"
        elif s["precision"] is not None and res["base_rate"] is not None and s["precision"] > res["base_rate"]:
            reading = "predicts rejection"
        else:
            reading = "no better than chance"
        print("%-22s %7d %9d %10s %4d/%-3d %8s   %s" % (cid, s["flagged"], s["sent_back"], _pct(s["precision"]), s["reason_caught"], s["reason_total"], _pct(s["recall"]), reading))
    if any(res["judgment_reasons"].values()):
        print("\nSent back for judgment criteria (no lint can catch these yet):")
        for cid, k in sorted(res["judgment_reasons"].items(), key=lambda x: -x[1]):
            if k:
                print("  %-22s %d" % (cid, k))
    print("\nReasons reviewers give that no criterion covers (candidate new criteria):")
    for kind, k, v in res["uncovered"] or [("", "none", 0)]:
        print("  %s%s" % (k, ("  x%d  (%s)" % (v, "note under other" if kind == "note" else "unknown reason code")) if v else ""))
    a, b = res["halves"]
    print("\nOver time (earlier half -> later half): lint pass %s -> %s, reviewer acceptance %s -> %s" % (_pct(a["lint_pass"]), _pct(b["lint_pass"]), _pct(a["accept"]), _pct(b["accept"])))
    w = goodhart_warning(res)
    print(w if w else "no sign that the lint is being gamed")
    return 0


def proposals(res: dict) -> list:
    out = []
    for cid, s in res["criteria"].items():
        if s["flagged"] >= 5 and s["precision"] is not None and res["base_rate"] is not None:
            if s["precision"] <= res["base_rate"]:
                out.append(("Reconsider %s" % cid, "Its flag was raised %d times and the gem was sent back %s of the time, no better than the base rate of %s. Consider removing the mechanical check, or rewriting it. Read the checked gems it flagged first." % (s["flagged"], _pct(s["precision"]), _pct(res["base_rate"]))))
            elif s["precision"] >= 0.7:
                out.append(("Promote %s toward a hard check" % cid, "Flagged gems were sent back %s of the time (%d of %d). If the owner agrees it is always a defect, move it into gems.py check as an error." % (_pct(s["precision"]), s["sent_back"], s["flagged"])))
    for cid, k in res["judgment_reasons"].items():
        if k >= 3:
            out.append(("Look for a mechanical proxy for %s" % cid, "Reviewers sent gems back for this %d times and no lint rule catches it. Read their notes for a pattern a script could test; if none exists, keep it as judgment." % k))
    for kind, k, v in res["uncovered"]:
        if v >= 2:
            out.append(("Draft a new criterion: %s" % k, "Reviewers sent gems back for this %d times under %s, and no criterion covers it. Needs an id, a one-sentence why, and a real good and bad example from the palace." % (v, "'other'" if kind == "note" else "an unknown code")))
    return out


def cmd_propose(root: Path, write: bool) -> int:
    res = analyse(root)
    if not res["enough"]:
        print("insufficient data (needs %d reviews); %d logged. No proposals." % (MIN_REVIEWS, res["n"]))
        return 0
    props = proposals(res)
    if not props:
        print("No proposals: no criterion stands out yet.")
        return 0
    head = "DRAFT rubric changes for the owner (rubric v%d, %d reviews). Not applied: the rubric version is bumped by hand." % (res["rubric_version"], res["n"])
    body = "\n".join("%d. %s\n   %s" % (i, t, d) for i, (t, d) in enumerate(props, 1))
    print(head + "\n\n" + body)
    w = goodhart_warning(res)
    if w:
        print("\n" + w)
    if write:
        d = Path(root) / "audits" / "rubric" / "proposals"
        d.mkdir(parents=True, exist_ok=True)
        base = "%s-rubric-v%d" % (datetime.date.today().isoformat(), res["rubric_version"])
        p, i = d / (base + ".md"), 2
        while p.exists():
            p, i = d / ("%s-%d.md" % (base, i)), i + 1
        p.write_text("# Draft: rubric changes\n\nStatus: draft, written by a script from the review log. Not reviewed and not applied.\n\n%s\n\n%s\n%s\n" % (head, body, ("\n" + w) if w else ""), encoding="utf-8")
        print("\nwrote %s" % p.relative_to(root))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, default=ROOT)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("report")
    pp = sub.add_parser("propose")
    pp.add_argument("--write", action="store_true", help="also write the drafts to audits/rubric/proposals/")
    a = ap.parse_args(argv)
    return cmd_report(a.root) if a.cmd == "report" else cmd_propose(a.root, a.write)


if __name__ == "__main__":
    sys.exit(main())
