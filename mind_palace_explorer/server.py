#!/usr/bin/env python3
"""mind_palace_explorer: local, read-only server for exploring gems in a browser.

    python3 mind_palace_explorer/server.py [--port 8765] [--open]

Serves static/ and a JSON API rebuilt from the markdown files whenever they change.
Binds to 127.0.0.1 only and accepts GET/HEAD only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import threading
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "tools"))
import gems as G  # noqa: E402
import outline as OL  # noqa: E402
import search as SE  # noqa: E402

SEARCH_LOCK = threading.Lock()


GEM_FIELDS = ["id", "title", "name", "plain", "layer", "grounding", "source_kind", "reopen_if", "where", "status", "kind", "provenance", "level", "ref", "page", "quote", "part_of",
              "applies_when", "prescribes", "evidence", "falsifier", "created"]
GEM_LISTS = ["because", "uses", "axes", "routes", "claims", "opposes", "readings", "support", "assumes", "undercutters", "credence_log", "checked_by", "revises"]
FINDING_FIELDS = ["id", "class", "confidence", "status", "steelman", "routing_rule"]


def tree_version(root: Path) -> str:
    h = hashlib.sha1()
    paths = list((root / "gems").rglob("*")) + list((root / "audits").rglob("*.md")) + list((root / "outline").rglob("*"))
    paths += list((root / "sources").rglob("*.txt"))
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
    pairs, _ = G.clash_pairs(gems, axes)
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


class Cache:
    def __init__(self, root: Path):
        self.root, self.lock, self.version, self.data = root, threading.Lock(), None, None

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

        def _json(self, obj):
            body = json.dumps(obj).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            route = self.path.split("?", 1)[0]
            if route == "/api/version":
                with cache.lock:
                    v = tree_version(cache.root)
                return self._json({"version": v})
            if route == "/api/data":
                return self._json(cache.current())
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
