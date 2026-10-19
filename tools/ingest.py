#!/usr/bin/env python3
"""Fetch or read a text and store it as clean plain text under sources/<school>/, then index it. Stdlib; no model calls.

    python3 tools/ingest.py URL_OR_PATH --school a16z --name techno-optimist-manifesto
    python3 tools/ingest.py URL --school a16z --name post --start "Our Credo" --end "About the author"
    python3 tools/ingest.py combine a16z          # rebuild sources/a16z.txt from sources/a16z/*.txt
    python3 tools/ingest.py list

Handles HTML, PDF (needs pdftotext) and plain text. Downloaded files are data: this tool only reads and writes text;
it never runs anything it downloads. Sources stay in the gitignored sources/ folder.
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

ROOT = Path(__file__).resolve().parent.parent
MAX_BYTES = 40_000_000
BLOCK = {"p", "div", "br", "li", "ul", "ol", "tr", "table", "blockquote", "section", "article", "pre", "h1", "h2", "h3", "h4", "h5", "h6", "hr"}
SKIP = {"script", "style", "noscript", "nav", "header", "footer", "aside", "form", "svg", "iframe", "button", "select"}


class Extract(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in SKIP:
            self.skip += 1
        elif tag in BLOCK and not self.skip:
            self.out.append("\n\n" if tag.startswith("h") or tag in ("p", "blockquote", "li") else "\n")

    def handle_endtag(self, tag):
        if tag in SKIP and self.skip:
            self.skip -= 1
        elif tag in BLOCK and not self.skip:
            self.out.append("\n\n" if tag.startswith("h") or tag in ("p", "blockquote", "li") else "\n")

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)


def html_to_text(raw: bytes, content_type: str = "") -> str:
    m = re.search(r"charset=([\w-]+)", content_type or "") or re.search(rb"charset=[\"']?([\w-]+)", raw[:4000])
    enc = (m.group(1).decode() if m and isinstance(m.group(1), bytes) else m.group(1) if m else "utf-8")
    try:
        text = raw.decode(enc, errors="replace")
    except LookupError:
        text = raw.decode("utf-8", errors="replace")
    p = Extract()
    p.feed(text)
    return tidy("".join(p.out))


def tidy(text: str) -> str:
    text = text.replace("\xa0", " ").replace("\r", "")
    lines = [re.sub(r"[ \t]+", " ", l).strip() for l in text.split("\n")]
    out, blank = [], 0
    for l in lines:
        if l:
            out.append(l); blank = 0
        else:
            blank += 1
            if blank == 1:
                out.append("")
    return "\n".join(out).strip() + "\n"


def pdf_to_text(raw: bytes) -> str:
    if not shutil.which("pdftotext"):
        raise SystemExit("pdftotext is needed for PDFs (brew install poppler)")
    r = subprocess.run(["pdftotext", "-layout", "-", "-"], input=raw, capture_output=True, check=False)
    if r.returncode != 0:
        raise SystemExit("pdftotext failed: " + r.stderr.decode(errors="replace")[:200])
    return r.stdout.decode("utf-8", errors="replace")


def load(src: str) -> tuple:
    if re.match(r"https?://", src):
        req = urllib.request.Request(src, headers={"User-Agent": "mindpalace-ingest/1.0 (personal research)"})
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read(MAX_BYTES + 1)
            ctype = r.headers.get("Content-Type", "")
    else:
        raw, ctype = Path(src).expanduser().read_bytes(), ""
    if len(raw) > MAX_BYTES:
        raise SystemExit("file is over %d MB" % (MAX_BYTES // 1_000_000))
    return raw, ctype


def to_text(raw: bytes, ctype: str) -> str:
    if raw[:5] == b"%PDF-":
        return pdf_to_text(raw)
    head = raw[:2000].lower()
    if b"<html" in head or b"<!doctype html" in head or "html" in ctype.lower():
        return html_to_text(raw, ctype)
    return tidy(raw.decode("utf-8", errors="replace"))


def cut(text: str, start: str, end: str) -> str:
    low = text.lower()
    a = low.find(start.lower()) if start else 0
    if a < 0:
        raise SystemExit("--start phrase not found: %r" % start)
    b = low.find(end.lower(), a + len(start)) if end else len(text)
    if b < 0:
        raise SystemExit("--end phrase not found after start: %r" % end)
    return text[a:b].strip() + "\n"


def combine(root: Path, school: str) -> Path:
    d = root / "sources" / school
    files = sorted(d.glob("*.txt"))
    out = root / "sources" / (school + ".txt")
    out.write_text("\n\n".join("=== %s ===\n%s" % (p.name, p.read_text(errors="ignore").replace("\f", "\n")) for p in files), encoding="utf-8")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", help="URL or file path; or 'combine' or 'list'")
    ap.add_argument("school_arg", nargs="?", help="school id (for 'combine')")
    ap.add_argument("--school")
    ap.add_argument("--name")
    ap.add_argument("--start", default="", help="keep text from the first occurrence of this phrase")
    ap.add_argument("--end", default="", help="drop text from the first occurrence of this phrase after --start")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--root", type=Path, default=ROOT)
    a = ap.parse_args(argv)
    root = a.root
    if a.what == "list":
        for d in sorted((root / "sources").glob("*/")):
            for p in sorted(d.glob("*.txt")):
                print("%-14s %-40s %7d words" % (d.name, p.name, len(p.read_text(errors="ignore").split())))
        return 0
    if a.what == "combine":
        if not a.school_arg:
            ap.error("combine needs a school id")
        out = combine(root, a.school_arg)
        print("wrote %s" % out)
        return 0
    if not (a.school and a.name):
        ap.error("--school and --name are required")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", a.name) or not re.fullmatch(r"[a-z][a-z0-9]*", a.school):
        ap.error("--school and --name must be lowercase letters, digits and hyphens")
    dest = root / "sources" / a.school / (a.name + ".txt")
    if dest.exists() and not a.force:
        print("%s already exists (use --force)" % dest)
        return 1
    raw, ctype = load(a.what)
    text = to_text(raw, ctype)
    if a.start or a.end:
        text = cut(text, a.start, a.end)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(text, encoding="utf-8")
    combine(root, a.school)
    import search as S
    S.sync(root)
    print("saved %s: %d words. Preview:\n  %s" % (dest.relative_to(root), len(text.split()), " ".join(text.split()[:40])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
