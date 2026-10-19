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

OUTLINE_SOURCES = {"dalio": "sources/principles.txt"}

GEM_FIELDS = ["id", "title", "layer", "status", "kind", "provenance", "level", "ref", "page", "quote", "part_of",
              "applies_when", "prescribes", "evidence", "falsifier", "created"]
GEM_LISTS = ["because", "uses", "axes", "routes", "claims", "opposes", "readings"]
FINDING_FIELDS = ["id", "class", "confidence", "status", "steelman", "routing_rule"]


def tree_version(root: Path) -> str:
    h = hashlib.sha1()
    paths = list((root / "gems").rglob("*")) + list((root / "audits").rglob("*.md")) + list((root / "outline").rglob("*"))
    src = root / "sources" / "principles.txt"
    paths.append(src)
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
        src = root / OUTLINE_SOURCES.get(school, "-")
        titles = OL.load_titles(src) if school in OUTLINE_SOURCES and src.is_file() else {}
        pls = OL.load_placements(pf)
        items = [{"ref": i["ref"], "level": i["level"], "parent": i["parent"], "title": titles.get(i["ref"], ""),
                  "placement": pls.get(i["ref"])} for i in OL.load_index(root / "outline" / (school + ".txt"))]
        out[school] = {"items": items, "has_titles": bool(titles)}
    return out


def placed_edges(gems: dict, outline: dict) -> list:
    """A rule gem relies on the core its nearest placed outline ancestor sits under (derived, never authored)."""
    edges = []
    for school, o in outline.items():
        idx = {i["ref"]: i for i in o["items"]}
        for gid, g in gems.items():
            parts = gid.split(".")
            if (g.get("layer") or "rule") != "rule" or parts[0] != school or len(parts) < 3:
                continue
            cur = idx.get("%s:%s" % (parts[1], ".".join(parts[2:])))
            while cur and not (cur["placement"] and cur["placement"]["primary"]):
                cur = idx.get(cur["parent"]) if cur["parent"] else None
            if cur:
                edges.append({"source": gid, "target": "%s.core.%s" % (school, cur["placement"]["primary"]), "type": "placed"})
    return edges


def build_data(root: Path) -> dict:
    gems, load_errors = G.load_gems(root)
    axes = G.load_all_axes(root)
    questions = G.load_all_questions(root)
    schools = G.load_schools(root)
    pairs, _ = G.clash_pairs(gems, axes)
    findings, _ = G.load_findings(root)
    source = root / "sources" / "principles.txt"
    errors, warnings, _ = G.check_problems(root, source if source.exists() else None)

    by_gem_warn = {}
    for w in warnings:
        gid, _, msg = w.partition(": ")
        by_gem_warn.setdefault(gid, []).append(msg)

    out_gems = []
    for i, g in gems.items():
        rec = {k: g.get(k, "") for k in GEM_FIELDS}
        rec["layer"] = g.get("layer") or "rule"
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

    edges = []
    for i, g in gems.items():
        if g.get("part_of"):
            edges.append({"source": i, "target": g["part_of"], "type": "part_of"})
        for t in g.get("because", []):
            edges.append({"source": i, "target": t, "type": "because"})
        for t in g.get("uses", []):
            edges.append({"source": i, "target": t, "type": "uses"})

    outline = outline_payload(root)
    edges.extend(placed_edges(gems, outline))

    out_findings = []
    for f in findings:
        rec = {k: f.get(k, "") for k in FINDING_FIELDS}
        rec["gems"] = list(f.get("gems", []))
        rec["body"] = f.get("_body", "")
        rec["path"] = str(f["_path"].relative_to(root))
        out_findings.append(rec)

    return {
        "version": tree_version(root),
        "gems": out_gems,
        "edges": edges,
        "axes": G.axis_table(gems, axes, questions),
        "pairs": pairs,
        "schools": list(schools.values()),
        "outline": outline,
        "findings": out_findings,
        "problems": {"errors": errors + load_errors, "warnings": warnings},
        "quotes_verified": source.exists(),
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
