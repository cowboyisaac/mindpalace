#!/usr/bin/env python3
"""Local full-text index over source texts and gems. Stdlib only (sqlite3 FTS5); no model calls.

    python3 tools/search.py "margin of safety"                 # ranked passages from sources and gems
    python3 tools/search.py "margin of safety" --kind source --school berkshire
    python3 tools/search.py --quote "belief upon insufficient evidence"   # exact verbatim spans of <=25 words, verified
    python3 tools/search.py --reindex

The index lives in .cache/ (gitignored) and refreshes itself when a file changes.
"""
from __future__ import annotations

import argparse
import re
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gems as G  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MAX_QUOTE_WORDS = G.MAX_QUOTE_WORDS
_Y = re.compile(r"\by (ou|our|ours|ourself|ourselves)\b")
_JOIN = re.compile(r"\b(any|every|some) (thing|one|body|where)\b")
STOP = set("""a an the and or of to in on for with by at as is are was were be been it its this that these those from but not no so if
then than which who whom whose what when where how why do does did have has had can could may might will would shall should you your i we
our they their he she his her there into about over under more most such any all""".split())


def clean(s: str) -> str:
    s = _Y.sub(lambda m: "y" + m.group(1), s)
    s = _JOIN.sub(lambda m: m.group(1) + m.group(2), s)
    return re.sub(r"\s+", " ", s).strip()


def connect(root: Path) -> sqlite3.Connection:
    p = root / ".cache" / "palace.sqlite"
    p.parent.mkdir(exist_ok=True)
    con = sqlite3.connect(p)
    con.execute("create table if not exists docs(path text primary key, sig text)")
    con.execute("create virtual table if not exists p using fts5(body, raw unindexed, path unindexed, kind unindexed, "
                "school unindexed, name unindexed, loc unindexed, tokenize='porter unicode61')")
    return con


def source_files(root: Path) -> list:
    """(path, school, name) for every source text; the combined sources/<school>.txt is skipped when sources/<school>/ exists."""
    src = root / "sources"
    if not src.is_dir():
        return []
    by_path = {}
    for sid, s in G.load_schools(root).items():
        if s.get("source"):
            by_path[(root / s["source"]).resolve()] = sid
    out = []
    for p in sorted(src.rglob("*.txt")):
        rel = p.relative_to(src)
        if len(rel.parts) == 1 and (src / rel.stem).is_dir():
            continue
        school = rel.parts[0] if len(rel.parts) > 1 else by_path.get(p.resolve(), rel.stem)
        out.append((p, school, p.stem))
    return out


def chunks(text: str):
    """(page or '', passage) pieces of about 60 to 200 words, split on blank lines, then on sentences if a paragraph is huge."""
    pages = text.split("\f")
    paged = len(pages) > 1
    for i, pg in enumerate(pages, 1):
        buf, words = [], 0
        pieces = []
        for para in re.split(r"\n\s*\n", pg):
            c = clean(para)
            if not c:
                continue
            if len(c.split()) > 240:
                cur = []
                for s in re.split(r"(?<=[.!?])\s+", c):
                    cur.append(s)
                    if len(" ".join(cur).split()) > 120:
                        pieces.append(" ".join(cur)); cur = []
                if cur:
                    pieces.append(" ".join(cur))
            else:
                pieces.append(c)
        for c in pieces:
            w = len(c.split())
            if buf and words + w > 180:
                yield (str(i) if paged else "", "\n".join(buf)); buf, words = [], 0
            buf.append(c); words += w
        if buf:
            yield (str(i) if paged else "", "\n".join(buf))


def _sig(p: Path) -> str:
    st = p.stat()
    return "%d:%d" % (st.st_mtime_ns, st.st_size)


def sync(root: Path, con: sqlite3.Connection = None, force: bool = False) -> sqlite3.Connection:
    con = con or connect(root)
    have = dict(con.execute("select path, sig from docs").fetchall())
    live = {}
    for p, school, name in source_files(root):
        key = str(p)
        live[key] = _sig(p)
        if force or have.get(key) != live[key]:
            con.execute("delete from p where path = ?", (key,))
            for loc, raw in chunks(p.read_text(encoding="utf-8", errors="ignore")):
                con.execute("insert into p(body, raw, path, kind, school, name, loc) values (?,?,?,?,?,?,?)",
                            (raw, raw, key, "source", school, name, loc))
            con.execute("insert or replace into docs values (?,?)", (key, live[key]))
    gem_paths = sorted((root / "gems").rglob("*.md"))
    gsig = "%d:%s" % (len(gem_paths), max((q.stat().st_mtime_ns for q in gem_paths), default=0)) + ":%d" % sum(q.stat().st_size for q in gem_paths)
    live["gems://all"] = gsig
    if force or have.get("gems://all") != gsig:
        con.execute("delete from p where kind = 'gem'")
        gs, _ = G.load_gems(root)
        for gid, g in gs.items():
            text = " ".join([g.get("title", ""), g.get("plain", ""), g.get("prescribes", ""), g.get("applies_when", ""), g.get("quote", ""),
                             " ".join(g.get("claims", [])), " ".join(g.get("support", []))])
            con.execute("insert into p(body, raw, path, kind, school, name, loc) values (?,?,?,?,?,?,?)",
                        (clean(text), clean(g.get("title", "")), str(g["_path"]), "gem", G.school_of(gid), gid, g.get("layer") or "rule"))
        con.execute("insert or replace into docs values (?,?)", ("gems://all", gsig))
    for gone in set(have) - set(live):
        con.execute("delete from p where path = ?", (gone,)) if gone != "gems://all" else None
        con.execute("delete from docs where path = ?", (gone,))
    con.commit()
    return con


def tokens(q: str) -> list:
    return [t for t in re.findall(r"[a-z0-9]+", q.lower()) if t not in STOP and len(t) > 1]


def _match(q: str, mode: str) -> str:
    quoted = re.findall(r'"([^"]+)"', q)
    if quoted:
        return " ".join('"%s"' % " ".join(re.findall(r"[a-z0-9]+", s.lower())) for s in quoted)
    t = tokens(q)
    return (" OR " if mode == "or" else " ").join('"%s"' % x for x in t)


def search(root: Path, q: str, kind: str = None, school: str = None, n: int = 8) -> list:
    con = sync(root)
    if not tokens(q) and '"' not in q:
        return []
    for mode in ("and", "or"):
        where, args = ["p match ?"], [_match(q, mode)]
        if kind:
            where.append("kind = ?"); args.append(kind)
        if school:
            where.append("school = ?"); args.append(school)
        rows = con.execute("select kind, school, name, loc, path, snippet(p, 0, '[', ']', '…', 28), bm25(p) from p where %s order by bm25(p) limit ?" % " and ".join(where), args + [n]).fetchall()
        if len(rows) >= min(n, 3) or mode == "or":
            return [dict(kind=r[0], school=r[1], name=r[2], loc=r[3], path=r[4], snippet=r[5], score=-r[6]) for r in rows]
    return []


_text_cache: dict = {}


def _normalised(path: str) -> str:
    if path not in _text_cache:
        _text_cache[path] = G.norm(Path(path).read_text(encoding="utf-8", errors="ignore"))
    return _text_cache[path]


def _spans(raw: str, qtok: set, maxw: int) -> list:
    out = []
    for s in re.split(r"(?<=[.!?;:])\s+(?=[\"“'‘(A-Z0-9])|\n+", raw):
        s = re.sub(r"^(?:Naval|Nivi|Brett Hall|Brett|Tim Ferriss|Tim):\s*", "", s)
        words = s.split()
        if not words:
            continue
        cands = [words] if len(words) <= maxw else [words[i:i + maxw] for i in range(0, len(words) - maxw + 1)]
        for w in cands:
            toks = set(re.findall(r"[a-z0-9]+", " ".join(w).lower()))
            hit = len(qtok & toks)
            if hit:
                text = " ".join(w)
                score = hit / max(len(qtok), 1) - 0.002 * len(w) + (0.04 if text[-1] in ".!?" else 0) + (0.03 if text[0].isupper() else 0)
                out.append((score, text))
    return sorted(out, reverse=True)


def find_quote(root: Path, q: str, school: str = None, n: int = 5, maxw: int = MAX_QUOTE_WORDS) -> list:
    """Verbatim spans of at most maxw words that best match q, each checked against the file text."""
    con = sync(root)
    qtok = set(tokens(q))
    if not qtok:
        return []
    args = [" OR ".join('"%s"' % t for t in sorted(qtok))]
    sql = "select raw, path, school, name, loc from p where p match ? and kind = 'source'"
    if school:
        sql += " and school = ?"; args.append(school)
    rows = con.execute(sql + " order by bm25(p) limit 14", args).fetchall()
    found, seen = [], set()
    for raw, path, sch, name, loc in rows:
        best = _spans(raw, qtok, maxw)[:1]
        for score, text in best:
            key = G.norm(text)
            if key in seen or key not in _normalised(path):
                continue
            seen.add(key)
            found.append(dict(score=score, quote=text, school=sch, name=name, page=loc, path=path, words=len(text.split())))
    return sorted(found, key=lambda r: -r["score"])[:n]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("query", nargs="?", default="")
    ap.add_argument("--quote", action="store_true", help="find exact verbatim spans (<=25 words) that best match the query")
    ap.add_argument("--kind", choices=["source", "gem"])
    ap.add_argument("--school")
    ap.add_argument("-n", type=int, default=8)
    ap.add_argument("--reindex", action="store_true")
    ap.add_argument("--root", type=Path, default=ROOT)
    a = ap.parse_args(argv)
    if a.reindex:
        con = sync(a.root, force=True)
        print("indexed %d passages" % con.execute("select count(*) from p").fetchone()[0])
        return 0
    if not a.query:
        ap.error("give a query, or --reindex")
    if a.quote:
        res = find_quote(a.root, a.query, a.school, a.n)
        for i, r in enumerate(res, 1):
            print("[%d] %.2f  %s/%s%s  (%d words)\n    %s" % (i, r["score"], r["school"], r["name"], (" p.%s" % r["page"]) if r["page"] else "", r["words"], r["quote"]))
        if not res:
            print("no verbatim span found")
        return 0 if res else 1
    res = search(a.root, a.query, a.kind, a.school, a.n)
    for i, r in enumerate(res, 1):
        where = "%s/%s%s" % (r["school"], r["name"], (" p." + r["loc"]) if r["kind"] == "source" and r["loc"] else "")
        print("[%d] %-6s %s\n    %s" % (i, r["kind"], where, r["snippet"]))
    if not res:
        print("no matches")
    return 0 if res else 1


if __name__ == "__main__":
    sys.exit(main())
