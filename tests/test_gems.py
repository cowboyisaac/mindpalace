import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import gems  # noqa: E402

GEM = """---
id: t.a.{n}
title: "T"
status: proposed
kind: {kind}
provenance: test
level: top
ref: T {n}
page: {page}
quote: "{quote}"
applies_when: w
prescribes: p
evidence: none
because: [{because}]
uses: []
axes: [{axes}]
routes: []
claims:
falsifier:
created: 2026-10-18
---
body
"""


def make_repo(specs, source=None):
    d = Path(tempfile.mkdtemp())
    (d / "gems" / "t" / "a").mkdir(parents=True)
    (d / "audits").mkdir()
    (d / "gems" / "axes.txt").write_text("x-vs-y: x | y\n")
    for n, kw in specs.items():
        args = dict(kind="procedure", page=1, quote="hello world", because="", axes="")
        args.update(kw)
        (d / "gems" / "t" / "a" / (n + ".md")).write_text(GEM.format(n=n, **args))
    if source is not None:
        (d / "src.txt").write_text(source)
    return d


class Tests(unittest.TestCase):
    def test_parse_lists_and_colons(self):
        fm, body = gems.parse_text('---\nid: a\nquote: "x: y"\naxes: [p:q, r:s]\nclaims:\n  - one, two\n  - three\n---\nhi\n')
        self.assertEqual(fm["quote"], "x: y")
        self.assertEqual(fm["axes"], ["p:q", "r:s"])
        self.assertEqual(fm["claims"], ["one, two", "three"])
        self.assertEqual(body, "hi")

    def test_norm_ignores_extraction_artifacts(self):
        self.assertEqual(gems.norm("If y ou can’t do it"), gems.norm("If you can't do it"))

    def test_cycle_detected(self):
        self.assertTrue(gems.find_cycles({"a": ["b"], "b": ["a"]}))
        self.assertFalse(gems.find_cycles({"a": ["b"], "b": []}))

    def test_clean_repo_passes(self):
        d = make_repo({"1": {}, "2": {"because": "t.a.1"}}, source="hello world")
        self.assertEqual(gems.cmd_check(d, d / "src.txt"), 0)

    def test_cycle_fails_check(self):
        d = make_repo({"1": {"because": "t.a.2"}, "2": {"because": "t.a.1"}})
        self.assertEqual(gems.cmd_check(d), 1)

    def test_quote_missing_from_source_fails(self):
        d = make_repo({"1": {}}, source="something else entirely")
        self.assertEqual(gems.cmd_check(d, d / "src.txt"), 1)

    def test_wrong_page_fails(self):
        d = make_repo({"1": {"page": 1}}, source="nothing\fhello world")
        self.assertEqual(gems.cmd_check(d, d / "src.txt"), 1)

    def test_unknown_axis_tag_fails(self):
        d = make_repo({"1": {"axes": "x-vs-y:nope"}})
        self.assertEqual(gems.cmd_check(d), 1)

    def test_long_quote_fails(self):
        d = make_repo({"1": {"quote": " ".join(["w"] * 30)}})
        self.assertEqual(gems.cmd_check(d), 1)

    def test_pending_ref_is_warning_not_error(self):
        d = make_repo({"1": {"because": "t.a.99"}})
        self.assertEqual(gems.cmd_check(d), 0)


if __name__ == "__main__":
    unittest.main()
