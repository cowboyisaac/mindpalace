#!/usr/bin/env python3
"""mind_palace_explorer: local server for exploring gems in a browser.

    python3 mind_palace_explorer/server.py [--port 8765] [--open]

Serves static/ and a JSON API rebuilt from the markdown files whenever they change.
Binds to 127.0.0.1 only. Reading is open to the page; there are exactly three write paths, all append-only and all going
through the repo's own scripts: a review verdict (/api/review: records a second-reader check or a send-back, and logs it),
a new prediction and its one-time resolution (/api/ledger/add, /api/ledger/resolve). Every write needs a per-run token, a
local Host and no foreign Origin.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import hmac
import json
import re
import secrets
import subprocess
import sys
import threading
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "tools"))
import annotate as AN  # noqa: E402
import gems as G  # noqa: E402
import ledger as LG  # noqa: E402
import outline as OL  # noqa: E402
import search as SE  # noqa: E402

SEARCH_LOCK = threading.Lock()
WRITE_LOCK = threading.Lock()
MAX_BODY = 64 * 1024
REVIEW_LOG = ("audits", "reviews", "log.jsonl")

GEM_FIELDS = ["id", "title", "name", "plain", "layer", "grounding", "source_kind", "reopen_if", "where", "status", "kind", "provenance", "level", "ref", "page", "quote", "part_of",
              "applies_when", "prescribes", "evidence", "falsifier", "created"]
GEM_LISTS = ["because", "uses", "axes", "routes", "claims", "opposes", "weighs", "readings", "support", "assumes", "undercutters", "credence_log", "checked_by", "revises"]
FINDING_FIELDS = ["id", "class", "confidence", "status", "steelman", "routing_rule"]


def tree_version(root: Path) -> str:
    h = hashlib.sha1()
    paths = list((root / "gems").rglob("*")) + list((root / "audits").rglob("*.md")) + list((root / "outline").rglob("*"))
    paths += list((root / "sources").rglob("*.txt")) + list((root / "ledger").glob("*.md")) + [root.joinpath(*REVIEW_LOG)]
    for p in sorted(paths):
        try:
            st = p.stat()
        except OSError:
            continue
        if p.is_file():
            h.update(("%s:%d:%d;" % (p.relative_to(root), st.st_mtime_ns, st.st_size)).encode())
    return h.hexdigest()[:16]


def outline_payload(root: Path) -> dict:
    out = {}
    for pf in sorted((root / "gems").rglob("placement.txt")):
        school = pf.parent.name
        src_rel = G.load_schools(root).get(school, {}).get("source", "")
        src = root / src_rel if src_rel else None
        titles = OL.load_titles(src) if src is not None and src.is_file() else {}
        pls = OL.load_placements(pf)
        items = [{"ref": i["ref"], "level": i["level"], "parent": i["parent"], "title": titles.get(i["ref"], ""),
                  "placement": pls.get(i["ref"])} for i in OL.load_index(root / "outline" / (school + ".txt"))]
        out[school] = {"items": items, "has_titles": bool(titles)}
    return out


def build_data(root: Path) -> dict:
    gems, load_errors = G.load_gems(root)
    axes = G.load_all_axes(root)
    questions = G.load_all_questions(root)
    schools = G.load_schools(root)
    verified = G.verified_schools(root)
    for s in schools.values():
        s["verified"] = s["id"] in verified
        s["n_gems"] = sum(1 for i in gems if G.school_of(i) == s["id"])
    pairs, _ = G.relation_pairs(gems, axes)
    a_school = G.axes_school(root)
    findings, _ = G.load_findings(root)
    errors, warnings, _ = G.check_problems(root)

    by_gem_warn = {}
    for w in warnings:
        gid, _, msg = w.partition(": ")
        by_gem_warn.setdefault(gid, []).append(msg)

    out_gems = []
    for i, g in gems.items():
        rec = {k: g.get(k, "") for k in GEM_FIELDS}
        rec["layer"] = g.get("layer") or "rule"
        rec["voice"] = G.voice_of(rec["layer"], g.get("source_kind", ""))
        rec["school"] = G.school_of(i)
        for k in GEM_LISTS:
            rec[k] = list(g.get(k, []))
        try:
            rec["page"] = int(rec["page"])
        except (TypeError, ValueError):
            pass
        rec["body"] = g.get("_body", "")
        rec["path"] = str(g["_path"].relative_to(root))
        rec["warnings"] = by_gem_warn.get(i, [])
        rec["doubt"] = _doubt(g)
        out_gems.append(rec)

    revised_by: dict = {}
    for i, g in gems.items():
        for item in g.get("revises", []):
            revised_by.setdefault(item.split("::")[0].strip(), []).append(i)
    for rec in out_gems:
        rec["revised_by"] = revised_by.get(rec["id"], [])
    edges = []
    for i, g in gems.items():
        if g.get("part_of"):
            edges.append({"source": i, "target": g["part_of"], "type": "part_of"})
        for t in g.get("because", []):
            edges.append({"source": i, "target": t, "type": "because"})
        for t in g.get("uses", []):
            edges.append({"source": i, "target": t, "type": "uses"})

    outline = outline_payload(root)
    edges.extend({"source": s_, "target": t_, "type": "placed"} for s_, t_ in G.placed_edges(root, gems))

    out_findings = []
    for f in findings:
        rec = {k: f.get(k, "") for k in FINDING_FIELDS}
        rec["gems"] = list(f.get("gems", []))
        rec["school"] = G.school_of(rec["gems"][0]) if rec["gems"] else ""
        rec["body"] = f.get("_body", "")
        rec["path"] = str(f["_path"].relative_to(root))
        out_findings.append(rec)

    return {
        "version": tree_version(root),
        "gems": out_gems,
        "edges": edges,
        "axes": [dict(r, school=a_school.get(r["name"], "")) for r in G.axis_table(gems, axes, questions)],
        "pairs": [dict(p, school=G.school_of(p["a"])) for p in pairs],
        "schools": list(schools.values()),
        "outline": outline,
        "findings": out_findings,
        "problems": {"errors": errors + load_errors, "warnings": warnings},
        "quotes_verified": bool(verified),
    }


# ---------- rubric and lint (the rubric fork supplies tools/rubric.json and tools/gemlint.py; both are optional) ----------

def load_rubric(root: Path) -> dict:
    try:
        data = json.loads((root / "tools" / "rubric.json").read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("criteria"), list):
            mech = data.get("mechanisms")
            return {"version": int(data.get("version", 0)), "criteria": data["criteria"], "mechanisms": mech if isinstance(mech, list) else []}
    except (OSError, ValueError, TypeError):
        pass
    return {"version": 0, "criteria": [], "mechanisms": []}


def lint_ids(gem: dict, gems: dict) -> list:
    """Criterion ids a gem fails, or [] when the linter is not there."""
    try:
        import gemlint  # noqa: WPS433
        return [str(x) for x in gemlint.lint_gem(gem, gems)]
    except Exception:  # missing module or a linter bug must never break reviewing
        return []


# ---------- review queue ----------

def reviewer_from_git(root: Path) -> str:
    try:
        out = subprocess.run(["git", "config", "user.name"], cwd=str(root), capture_output=True, text=True, timeout=3)
        return out.stdout.strip() if out.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def read_review_log(root: Path) -> list:
    p = root.joinpath(*REVIEW_LOG)
    out = []
    if p.is_file():
        for line in p.read_text(encoding="utf-8").splitlines():
            try:
                e = json.loads(line)
            except ValueError:
                continue
            if isinstance(e, dict) and e.get("gem"):
                out.append(e)
    return out


def append_review_log(root: Path, entry: dict) -> None:
    p = root.joinpath(*REVIEW_LOG)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        f.flush()


def _name(rec: dict) -> str:
    return rec.get("name") or rec.get("title") or rec.get("id", "")


def _brief(names: list, width: int = 48) -> str:
    """The first name, shortened, and how many more: findings are about gems whose full titles are sentences."""
    if not names:
        return ""
    first = names[0] if len(names[0]) <= width else names[0][:width].rsplit(" ", 1)[0] + "…"
    return first + (" and %d more" % (len(names) - 1) if len(names) > 1 else "")


def _doubt(g: dict):
    """{'confidence': 0.55, 'reason': '...'} for a gem with a valid `doubt:`, else None."""
    d = G.doubt_of(g)
    return {"confidence": d[0], "reason": d[1]} if d else None


def build_review(root: Path, reviewer: str = "") -> dict:
    """The drafts nobody but the drafter has checked: the ones I am unsure about first (least sure first), then biggest blast radius first; sent-back ones sink to the end."""
    gems, _ = G.load_gems(root)
    findings, _ = G.load_findings(root)
    todo, _ = G.unchecked_items(root)
    fby = {f["id"]: f for f in findings}
    rev = G._dependents(gems, G.placed_edges(root, gems))
    last = {}
    for e in read_review_log(root):
        last[e["gem"]] = e
    rubric = load_rubric(root)
    items = []
    for i in todo:
        if i in gems:
            g = gems[i]
            kind = g.get("layer")
            blast = len(G._transitive(rev, i))
            rules = []
            if kind == "tenet":
                rules = [gems[r] for r in sorted(rev.get(i, ())) if r in gems and (gems[r].get("layer") or "rule") == "rule"]
            item = {
                "id": i, "kind": kind, "name": _name(g), "plain": g.get("plain", ""), "title": g.get("title", ""),
                "rests_on": [{"id": b, "name": _name(gems[b])} for b in g.get("because", []) if b in gems],
                "blast": blast, "falsifier": g.get("falsifier", ""), "assumes": list(g.get("assumes", [])),
                "grounding": g.get("grounding", ""),
                "rules_total": len(rules),
                "rules": [{"id": r["id"], "ref": r.get("ref", ""), "title": r.get("title", ""), "quote": r.get("quote", "")} for r in rules[:12]],
                "lint": lint_ids(g, gems), "doubt": _doubt(g),
            }
        else:
            f = fby[i]
            about = [x for x in f.get("gems", []) if x in gems]
            blast = len(set().union(*[G._transitive(rev, x) | {x} for x in about])) if about else 0
            cls = str(f.get("class", "finding")).replace("-", " ")
            item = {
                "id": i, "kind": "finding", "name": "%s: %s" % (cls.capitalize(), _brief([_name(gems[x]) for x in about]) or i),
                "plain": f.get("steelman", ""), "title": f.get("routing_rule", ""),
                "rests_on": [{"id": x, "name": _name(gems[x])} for x in about],
                "blast": blast, "falsifier": "", "assumes": [], "grounding": "", "rules_total": 0, "rules": [], "lint": [], "doubt": _doubt(f),
                "finding_class": f.get("class", ""), "confidence": f.get("confidence", ""),
            }
        e = last.get(i)
        item["sent_back"] = {k: e.get(k, "") for k in ("ts", "reviewer", "reason", "note")} if e and e.get("verdict") == "sent_back" else None
        items.append(item)
    items.sort(key=lambda x: (x["sent_back"] is not None, x["doubt"] is None, x["doubt"]["confidence"] if x["doubt"] else 0, -x["blast"], x["id"]))
    return {"reviewer": reviewer, "items": items, "rubric_version": rubric["version"]}


# ---------- ledger ----------

def build_ledger(root: Path) -> dict:
    today = datetime.date.today()
    entries = []
    for r in LG.load(root):
        if "_error" in r:
            continue
        try:
            days = (datetime.date.fromisoformat(r["resolve_by"]) - today).days
        except (KeyError, ValueError):
            days = None
        entries.append({
            "id": r.get("id", ""), "claim": r.get("claim", ""), "p": float(r.get("p", 0) or 0), "resolve_by": r.get("resolve_by", ""),
            "criteria": r.get("criteria", ""), "principles": list(r.get("principles", [])), "domain": r.get("domain", ""),
            "created": r.get("created", ""), "outcome": r.get("outcome", ""), "resolved_on": r.get("resolved_on", ""),
            "why": r.get("_body", "").strip(), "days_left": days,
        })
    open_ = sorted([e for e in entries if not e["outcome"]], key=lambda e: e["resolve_by"])
    done = sorted([e for e in entries if e["outcome"]], key=lambda e: e["resolved_on"], reverse=True)
    rows = LG.resolved(LG.load(root))
    return {
        "open": open_, "resolved": done, "progress": LG.progress_rows(root), "min_resolved": LG.MIN_RESOLVED,
        "due_count": sum(1 for e in open_ if e["days_left"] is not None and e["days_left"] <= 14),
        "brier": LG.brier(rows) if rows else None, "right": sum(LG.right_call(r) for r in rows), "n_resolved": len(rows),
    }


class ApiError(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status, self.message = status, message


def _text(body: dict, key: str, lo: int, hi: int, multiline: bool = False, required: bool = True) -> str:
    v = body.get(key, "")
    if v is None:
        v = ""
    if not isinstance(v, str):
        raise ApiError(400, "%s must be text" % key)
    v = v.strip() if multiline else " ".join(v.split())
    bad = [c for c in v if ord(c) < 32 and not (multiline and c in "\n\t")]
    if bad:
        raise ApiError(400, "%s has control characters" % key)
    if required and len(v) < lo:
        raise ApiError(400, "%s needs at least %d characters" % (key, lo))
    if len(v) > hi:
        raise ApiError(400, "%s is too long (at most %d characters)" % (key, hi))
    return v


def parse_probability(v) -> float:
    try:
        if isinstance(v, bool):
            raise ValueError
        p = float(v[:-1]) / 100 if isinstance(v, str) and v.strip().endswith("%") else float(v)
    except (TypeError, ValueError):
        raise ApiError(400, "p must be a number between 0 and 1 (or a percent like 70%)")
    if not 0 < p < 1:
        raise ApiError(400, "p must be strictly between 0 and 1: 0 and 1 mean you cannot be wrong")
    return round(p, 4)


def do_review(cache: "Cache", body: dict) -> dict:
    root = cache.root
    gid = _text(body, "gem", 1, 300)
    verdict = body.get("verdict")
    if verdict not in ("checked", "sent_back"):
        raise ApiError(400, "verdict must be checked or sent_back")
    reviewer = cache.reviewer if cache.reviewer is not None else reviewer_from_git(root)
    if not reviewer:
        reviewer = _text(body, "reviewer", 2, 60)
    if "::" in reviewer or reviewer.lower() == G.DRAFTER:
        raise ApiError(400, "the reviewer must be a person other than the drafter (%s) and may not contain '::'" % G.DRAFTER)
    note = _text(body, "note", 1 if verdict == "sent_back" else 0, 1000, required=verdict == "sent_back")
    rubric = load_rubric(root)
    reason = ""
    if verdict == "sent_back":
        reason = _text(body, "reason", 1, 80)
        if reason != "other" and reason not in {str(c.get("id")) for c in rubric["criteria"]}:
            raise ApiError(400, "reason must be a rubric criterion or other")
    with WRITE_LOCK:
        queue = {it["id"]: it for it in build_review(root)["items"]}
        if gid not in queue:
            raise ApiError(404, "that item is not in the review queue (unknown, or already checked)")
        if verdict == "checked":
            ok, msg = AN.record_check(root, gid, reviewer, note)
            if not ok:
                raise ApiError(422, msg)
        entry = {"ts": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "gem": gid, "reviewer": reviewer,
                 "verdict": verdict, "reason": reason, "note": note, "rubric_version": rubric["version"], "lint": queue[gid]["lint"],
                 "my_confidence": queue[gid]["doubt"]["confidence"] if queue[gid]["doubt"] else None}
        try:
            append_review_log(root, entry)
        except OSError as e:
            raise ApiError(500, "the check was recorded on the gem but the review log could not be written: %s" % e)
        return {"ok": True, "message": "recorded", "review": build_review(root, reviewer)}


def do_ledger_add(cache: "Cache", body: dict) -> dict:
    root = cache.root
    claim = _text(body, "claim", 8, 280)
    criteria = _text(body, "criteria", 8, 400)
    domain = _text(body, "domain", 0, 30, required=False) or "general"
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,29}", domain):
        raise ApiError(400, "domain must be lowercase letters, digits and dashes")
    why = _text(body, "why", 0, 2000, multiline=True, required=False)
    p = parse_probability(body.get("p"))
    try:
        resolve_by = datetime.date.fromisoformat(str(body.get("resolve_by", "")))
    except ValueError:
        raise ApiError(400, "resolve_by must be a date, YYYY-MM-DD")
    if resolve_by < datetime.date.today():
        raise ApiError(400, "resolve_by cannot be in the past: a prediction is written before the outcome is known")
    pr = body.get("principles")
    if not isinstance(pr, list) or not 1 <= len(pr) <= 8 or not all(isinstance(x, str) for x in pr):
        raise ApiError(400, "name between 1 and 8 principles used")
    gems, _ = G.load_gems(root)
    for x in pr:
        if x not in gems:
            raise ApiError(400, "unknown principle %s" % x)
    with WRITE_LOCK:
        ok, lines, path = LG.add_entry(root, claim, p, resolve_by.isoformat(), criteria, list(dict.fromkeys(pr)), domain, why)
    if not ok:
        raise ApiError(409 if lines and lines[0].startswith("already exists") else 422, "; ".join(l for l in lines if l != "not written"))
    return {"ok": True, "message": lines[0], "ledger": build_ledger(root)}


def do_ledger_resolve(cache: "Cache", body: dict) -> dict:
    root = cache.root
    eid = _text(body, "id", 1, 120)
    if not re.fullmatch(r"(ledger\.)?[0-9]{4}-[0-9]{2}-[0-9]{2}-[a-z0-9-]*", eid):
        raise ApiError(400, "not a ledger id")
    outcome = body.get("outcome")
    if outcome not in ("yes", "no"):
        raise ApiError(400, "outcome must be yes or no")
    note = _text(body, "note", 0, 500, required=False)
    with WRITE_LOCK:
        ok, msg = LG.resolve_entry(root, eid, outcome, note)
    if not ok:
        raise ApiError(409 if msg.startswith("already") else 404, msg)
    return {"ok": True, "message": msg, "ledger": build_ledger(root)}


POST_ROUTES = {"/api/review": do_review, "/api/ledger/add": do_ledger_add, "/api/ledger/resolve": do_ledger_resolve}


class Cache:
    def __init__(self, root: Path, reviewer: str = None):
        self.root, self.lock, self.version, self.data = root, threading.Lock(), None, None
        self.token = secrets.token_urlsafe(24)
        self.reviewer = reviewer

    def current(self) -> dict:
        with self.lock:
            v = tree_version(self.root)
            if v != self.version:
                self.data, self.version = build_data(self.root), v
            return self.data


def make_handler(cache: Cache, verbose: bool):
    class Handler(SimpleHTTPRequestHandler):
        def __init__(self, *a, **kw):
            super().__init__(*a, directory=str(HERE / "static"), **kw)

        def _json(self, obj, status=200):
            body = json.dumps(obj).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _fail(self, status, message, close=False):
            if close:
                self.close_connection = True
            self._json({"error": message}, status)

        def _local(self) -> bool:
            """Defeats DNS rebinding (Host) and cross-site pages (Origin, Sec-Fetch-Site). No CORS headers are ever sent."""
            port = self.server.server_address[1]
            hosts = {"127.0.0.1:%d" % port, "localhost:%d" % port}
            if self.headers.get("Host", "") not in hosts:
                return False
            origin = self.headers.get("Origin")
            if origin is not None and origin not in {"http://" + h for h in hosts}:
                return False
            return self.headers.get("Sec-Fetch-Site", "same-origin") in ("same-origin", "none")

        def do_HEAD(self):
            if not self._local():
                return self._fail(403, "not a local request")
            return super().do_HEAD()

        def do_GET(self):
            if not self._local():
                return self._fail(403, "not a local request")
            route = self.path.split("?", 1)[0]
            if route == "/api/version":
                with cache.lock:
                    v = tree_version(cache.root)
                return self._json({"version": v})
            if route == "/api/data":
                return self._json(cache.current())
            if route == "/api/token":
                return self._json({"token": cache.token})
            if route == "/api/review":
                return self._json(build_review(cache.root, cache.reviewer if cache.reviewer is not None else reviewer_from_git(cache.root)))
            if route == "/api/rubric":
                return self._json(load_rubric(cache.root))
            if route == "/api/ledger":
                return self._json(build_ledger(cache.root))
            if route in ("/api/search", "/api/quote"):
                from urllib.parse import parse_qs, urlparse
                q = parse_qs(urlparse(self.path).query)
                text = (q.get("q") or [""])[0][:300]
                school = (q.get("school") or [""])[0] or None
                kind = (q.get("kind") or [""])[0] or None
                with SEARCH_LOCK:
                    if route == "/api/quote":
                        res = SE.find_quote(cache.root, text, school, n=6)
                    else:
                        res = SE.search(cache.root, text, kind, school, n=12)
                return self._json({"q": text, "results": res})
            return super().do_GET()

        def do_POST(self):
            route = self.path.split("?", 1)[0]
            fn = POST_ROUTES.get(route)
            if fn is None:
                return self._fail(404, "no such endpoint", close=True)
            if not self._local():
                return self._fail(403, "not a local request", close=True)
            if not hmac.compare_digest(self.headers.get("X-MP-Token", ""), cache.token):
                return self._fail(403, "missing or wrong token", close=True)
            if not self.headers.get("Content-Type", "").startswith("application/json"):
                return self._fail(415, "send application/json", close=True)
            try:
                n = int(self.headers.get("Content-Length", ""))
            except ValueError:
                return self._fail(411, "Content-Length is required", close=True)
            if not 0 < n <= MAX_BODY:
                return self._fail(413, "body must be between 1 byte and %d bytes" % MAX_BODY, close=True)
            try:
                body = json.loads(self.rfile.read(n).decode("utf-8"))
            except (ValueError, UnicodeDecodeError):
                return self._fail(400, "body is not valid JSON")
            if not isinstance(body, dict):
                return self._fail(400, "body must be a JSON object")
            try:
                return self._json(fn(cache, body))
            except ApiError as e:
                return self._fail(e.status, e.message)

        def end_headers(self):
            self.send_header("Cache-Control", "no-store")
            super().end_headers()

        def log_message(self, fmt, *args):
            if verbose:
                super().log_message(fmt, *args)

    return Handler


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--open", action="store_true", help="open the browser")
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args(argv)
    server = ThreadingHTTPServer(("127.0.0.1", a.port), make_handler(Cache(a.root), a.verbose))
    url = "http://127.0.0.1:%d/" % a.port
    print("mind_palace_explorer on " + url + "  (Ctrl-C to stop)", flush=True)
    if a.open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
