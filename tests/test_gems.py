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
source_kind: primary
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
{opposes}claims:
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
    (d / "gems" / "schools.txt").write_text("t | Test school | for tests\n")
    for n, kw in specs.items():
        args = dict(kind="procedure", page=1, quote="hello world", because="", axes="", opposes="")
        args.update(kw)
        (d / "gems" / "t" / "a" / (n + ".md")).write_text(GEM.format(n=n, **args))
    if source is not None:
        (d / "src.txt").write_text(source)
    return d


def _gems_and_axes(d):
    return gems.load_gems(d)[0], gems.load_axes(d / "gems" / "axes.txt")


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

    def test_clash_on_shared_axis_is_valid_and_oriented(self):
        d = make_repo({"1": {"axes": "x-vs-y:x", "opposes": "opposes:\n  - t.a.2: Case: one situation where both apply at once and one actor must choose. they pull apart\n"}, "2": {"axes": "x-vs-y:y"}})
        self.assertEqual(gems.cmd_check(d), 0)
        pairs, errors = gems.clash_pairs(*_gems_and_axes(d))
        self.assertEqual(errors, [])
        self.assertEqual(pairs[0]["axes"], [{"name": "x-vs-y", "left": "t.a.1", "right": "t.a.2"}])

    def test_clash_or_tension_needs_a_concrete_shared_case(self):
        for field in ("opposes", "weighs"):
            d = make_repo({"1": {"axes": "x-vs-y:x", "opposes": "%s:\n  - t.a.2: they pull apart\n" % field}, "2": {"axes": "x-vs-y:y"}})
            self.assertEqual(gems.cmd_check(d), 1)
            _, errors = gems.relation_pairs(*_gems_and_axes(d))
            self.assertTrue(any("must start its reason with 'Case:'" in e for e in errors), errors)

    def test_doubt_valid_form_passes_and_parses(self):
        d = make_repo({"1": {"opposes": "doubt: 0.55 :: the extra premise is a guess\n"}})
        self.assertEqual(gems.cmd_check(d), 0)
        gs, _ = gems.load_gems(d)
        self.assertEqual(gems.doubt_of(gs["t.a.1"]), (0.55, "the extra premise is a guess"))
        self.assertIsNone(gems.doubt_of({}))
        self.assertIsNone(gems.doubt_of({"doubt": "nonsense"}))

    def test_doubt_invalid_forms_fail_check_with_a_plain_message(self):
        for bad in ["0.55", "high :: why", "0.7 :: why", "0.9 :: why", "0 :: why", "-0.2 :: why", "0.5 :: ", "0.5 :: a :: b"]:
            d = make_repo({"1": {"opposes": "doubt: %s\n" % bad}})
            self.assertEqual(gems.cmd_check(d), 1, bad)
            errors = gems.check_problems(d)[0]
            self.assertTrue(any("bad doubt" in e for e in errors), (bad, errors))

    def test_doubts_command_lists_least_sure_first(self):
        import contextlib
        import io
        d = make_repo({"1": {"opposes": "doubt: 0.6 :: probably fine\n"}, "2": {"opposes": "doubt: 0.4 :: the filing is a guess\n"}, "3": {}})
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(gems.cmd_doubts(d), 0)
        out = buf.getvalue()
        self.assertLess(out.index("t.a.2"), out.index("t.a.1"))
        self.assertNotIn("t.a.3", out)
        self.assertIn("2 gems carry a doubt", out)
        self.assertEqual([r[0] for r in gems.doubt_items(d)], ["t.a.2", "t.a.1"])

    def test_clash_on_same_pole_fails(self):
        d = make_repo({"1": {"axes": "x-vs-y:x", "opposes": "opposes:\n  - t.a.2: Case: one situation where both apply at once and one actor must choose. nope\n"}, "2": {"axes": "x-vs-y:x"}})
        self.assertEqual(gems.cmd_check(d), 1)

    def test_clash_with_unknown_gem_fails(self):
        d = make_repo({"1": {"axes": "x-vs-y:x", "opposes": "opposes:\n  - t.a.99: Case: one situation where both apply at once and one actor must choose. nope\n"}})
        self.assertEqual(gems.cmd_check(d), 1)

    def test_tension_on_shared_axis_is_valid_oriented_and_not_a_clash(self):
        d = make_repo({"1": {"axes": "x-vs-y:x", "opposes": "weighs:\n  - t.a.2: Case: one situation where both apply at once and one actor must choose. both hold, weigh them\n"}, "2": {"axes": "x-vs-y:y"}})
        self.assertEqual(gems.cmd_check(d), 0)
        g, ax = _gems_and_axes(d)
        tensions, errors = gems.tension_pairs(g, ax)
        self.assertEqual(errors, [])
        self.assertEqual([p["kind"] for p in tensions], ["tension"])
        self.assertEqual(tensions[0]["axes"], [{"name": "x-vs-y", "left": "t.a.1", "right": "t.a.2"}])
        self.assertEqual(gems.clash_pairs(g, ax)[0], [])

    def test_clash_and_tension_pairs_carry_their_kind(self):
        d = make_repo({"1": {"axes": "x-vs-y:x", "opposes": "opposes:\n  - t.a.2: Case: one situation where both apply at once and one actor must choose. cannot both hold\n"}, "2": {"axes": "x-vs-y:y"},
                       "3": {"axes": "x-vs-y:x", "opposes": "weighs:\n  - t.a.2: Case: one situation where both apply at once and one actor must choose. weigh\n"}})
        pairs, errors = gems.relation_pairs(*_gems_and_axes(d))
        self.assertEqual(errors, [])
        self.assertEqual(sorted(p["kind"] for p in pairs), ["clash", "tension"])

    def test_tension_on_same_pole_fails_and_says_tension(self):
        d = make_repo({"1": {"axes": "x-vs-y:x", "opposes": "weighs:\n  - t.a.2: Case: one situation where both apply at once and one actor must choose. nope\n"}, "2": {"axes": "x-vs-y:x"}})
        self.assertEqual(gems.cmd_check(d), 1)
        errors = gems.relation_pairs(*_gems_and_axes(d))[1]
        self.assertTrue(any("tension" in e and "no shared axis" in e for e in errors), errors)

    def test_tension_with_unknown_gem_or_no_reason_fails(self):
        d = make_repo({"1": {"axes": "x-vs-y:x", "opposes": "weighs:\n  - t.a.99: Case: one situation where both apply at once and one actor must choose. nope\n"}})
        self.assertEqual(gems.cmd_check(d), 1)
        d = make_repo({"1": {"axes": "x-vs-y:x", "opposes": "weighs:\n  - t.a.2\n"}, "2": {"axes": "x-vs-y:y"}})
        self.assertEqual(gems.cmd_check(d), 1)

    def test_a_pair_cannot_be_both_clash_and_tension(self):
        d = make_repo({"1": {"axes": "x-vs-y:x", "opposes": "opposes:\n  - t.a.2: Case: one situation where both apply at once and one actor must choose. cannot both hold\n"},
                       "2": {"axes": "x-vs-y:y", "opposes": "weighs:\n  - t.a.1: Case: one situation where both apply at once and one actor must choose. weigh\n"}})
        self.assertEqual(gems.cmd_check(d), 1)
        errors = gems.relation_pairs(*_gems_and_axes(d))[1]
        self.assertTrue(any("both a clash" in e and "tension" in e for e in errors), errors)
        d = make_repo({"1": {"axes": "x-vs-y:x", "opposes": "opposes:\n  - t.a.2: Case: one situation where both apply at once and one actor must choose. a\nweighs:\n  - t.a.2: Case: one situation where both apply at once and one actor must choose. b\n"}, "2": {"axes": "x-vs-y:y"}})
        self.assertEqual(gems.cmd_check(d), 1)

    def test_clashes_and_weighs_commands_print_only_their_own_kind(self):
        import contextlib
        import io
        d = make_repo({"1": {"axes": "x-vs-y:x", "opposes": "opposes:\n  - t.a.2: Case: one situation where both apply at once and one actor must choose. cannot both hold\n"}, "2": {"axes": "x-vs-y:y"},
                       "3": {"axes": "x-vs-y:x", "opposes": "weighs:\n  - t.a.2: Case: one situation where both apply at once and one actor must choose. weigh\n"}})
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            gems.cmd_clashes(d)
        self.assertIn("1 clashes", out.getvalue())
        self.assertNotIn("weigh", out.getvalue())
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            gems.cmd_weighs(d)
        self.assertIn("1 tensions to weigh", out.getvalue())
        self.assertNotIn("cannot both hold", out.getvalue())

    def test_axis_question_is_read_after_double_colon(self):
        d = make_repo({"1": {}})
        (d / "gems" / "axes.txt").write_text("x-vs-y: x | y :: Which one: x or y?\n")
        self.assertEqual(gems.load_axes(d / "gems" / "axes.txt"), {"x-vs-y": ["x", "y"]})
        self.assertEqual(gems.load_axis_questions(d / "gems" / "axes.txt"), {"x-vs-y": "Which one: x or y?"})

    def test_unlisted_school_fails(self):
        d = make_repo({"1": {}})
        (d / "gems" / "schools.txt").write_text("other | Other | x\n")
        self.assertEqual(gems.cmd_check(d), 1)

    def test_school_gem_may_not_rely_on_another_school(self):
        d = make_repo({"1": {"because": "u.a.1"}})
        (d / "gems" / "schools.txt").write_text("t | T | x\nu | U | x\n")
        (d / "gems" / "u" / "a").mkdir(parents=True)
        (d / "gems" / "u" / "a" / "1.md").write_text(GEM.format(n=1, kind="procedure", page=1, quote="hello world", because="", axes="", opposes="").replace("id: t.a.1", "id: u.a.1"))
        self.assertEqual(gems.cmd_check(d), 1)

    def _layered(self, tenet_extra="", tenet_because="foundation.f", tenet_layer="tenet"):
        d = make_repo({"1": {}})
        (d / "gems" / "schools.txt").write_text("t | T | x\n")
        (d / "gems" / "foundation").mkdir()
        (d / "gems" / "t" / "tenets").mkdir()
        base = GEM.format(n=1, kind="procedure", page=1, quote="hello world", because="", axes="", opposes="")
        (d / "gems" / "foundation" / "f.md").write_text(base.replace("id: t.a.1", "id: foundation.f").replace("level: top", "level: top\nlayer: foundation"))
        tenet = base.replace("id: t.a.1", "id: t.tenets.x").replace("because: []", "because: [%s]" % tenet_because)
        tenet = tenet.replace("level: top", "level: top\nlayer: %s\n%s" % (tenet_layer, tenet_extra))
        (d / "gems" / "t" / "tenets" / "x.md").write_text(tenet)
        return d

    def test_derived_tenet_resting_on_foundation_is_valid(self):
        self.assertEqual(gems.cmd_check(self._layered("grounding: derived")), 0)

    def test_tenet_without_grounding_fails(self):
        self.assertEqual(gems.cmd_check(self._layered("")), 1)

    def test_derived_tenet_with_no_foundation_fails(self):
        self.assertEqual(gems.cmd_check(self._layered("grounding: derived", tenet_because="")), 1)

    def test_native_tenet_resting_on_foundation_fails(self):
        self.assertEqual(gems.cmd_check(self._layered("grounding: native")), 1)

    def test_layer_must_match_folder(self):
        self.assertEqual(gems.cmd_check(self._layered("grounding: derived", tenet_layer="rule")), 1)

    def test_pending_ref_is_warning_not_error(self):
        d = make_repo({"1": {"because": "t.a.99"}})
        self.assertEqual(gems.cmd_check(d), 0)


if __name__ == "__main__":
    unittest.main()
