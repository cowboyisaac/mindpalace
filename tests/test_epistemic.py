import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "tools"))
import annotate  # noqa: E402
import gems  # noqa: E402
import ledger  # noqa: E402
from test_gems import make_repo  # noqa: E402


def edit(d, num, add_lines=(), replace=None):
    p = d / "gems" / "t" / "a" / (num + ".md")
    t = p.read_text()
    for a, b in (replace or {}).items():
        assert a in t, a
        t = t.replace(a, b)
    if add_lines:
        t = t.replace("created:", "\n".join(add_lines) + "\ncreated:", 1)
    p.write_text(t)


def problems(d):
    e, w, _ = gems.check_problems(d)
    return e, w


class AcceptanceTests(unittest.TestCase):
    def test_accepted_needs_credence_reopen_and_independent_check(self):
        d = make_repo({"1": {}})
        edit(d, "1", replace={"status: proposed": "status: accepted"})
        errors, _ = problems(d)
        self.assertTrue(any("credence_log" in e for e in errors))
        self.assertTrue(any("reopen_if" in e for e in errors))
        self.assertTrue(any("other than the drafter" in e for e in errors))

    def test_accepted_passes_with_all_three(self):
        d = make_repo({"1": {}})
        edit(d, "1", ["credence_log:", "  - 2026-10-19 | 0.8 | read against the source", "reopen_if: a counterexample is found",
                      "checked_by:", "  - isaac :: 2026-10-19 :: read it"], {"status: proposed": "status: accepted"})
        self.assertEqual(problems(d)[0], [])

    def test_drafter_alone_does_not_count_as_a_check(self):
        d = make_repo({"1": {}})
        edit(d, "1", ["credence_log:", "  - 2026-10-19 | 0.8 | x", "reopen_if: y", "checked_by:", "  - claude :: 2026-10-19 :: me"], {"status: proposed": "status: accepted"})
        self.assertTrue(any("other than the drafter" in e for e in problems(d)[0]))

    def test_bad_credence_entries_are_rejected(self):
        for bad in ("2026-10-19 | 1.5 | basis", "2026-10-19 | 0.5 |", "yesterday | 0.5 | basis"):
            d = make_repo({"1": {}})
            edit(d, "1", ["credence_log:", "  - " + bad])
            self.assertTrue(any("credence_log" in e for e in problems(d)[0]), bad)

    def test_credence_dates_must_not_go_backwards(self):
        d = make_repo({"1": {}})
        edit(d, "1", ["credence_log:", "  - 2026-10-19 | 0.5 | a", "  - 2026-10-01 | 0.6 | b"])
        self.assertTrue(any("credence_log" in e for e in problems(d)[0]))


class RevisionTests(unittest.TestCase):
    def test_superseded_gem_needs_a_revising_gem(self):
        d = make_repo({"1": {}, "2": {}})
        edit(d, "1", replace={"status: proposed": "status: superseded"})
        self.assertTrue(any("no gem revises it" in e for e in problems(d)[0]))
        edit(d, "2", ["revises:", "  - t.a.1 :: principle :: the cap was missing"])
        self.assertEqual(problems(d)[0], [])

    def test_revises_must_name_an_existing_gem_and_a_valid_kind(self):
        d = make_repo({"1": {}})
        edit(d, "1", ["revises:", "  - t.a.99 :: principle :: x"])
        self.assertTrue(any("revises" in e for e in problems(d)[0]))
        d = make_repo({"1": {}, "2": {}})
        edit(d, "2", ["revises:", "  - t.a.1 :: opinion :: x"])
        self.assertTrue(any("revises" in e for e in problems(d)[0]))

    def test_unsuperseded_target_is_a_warning_not_an_error(self):
        d = make_repo({"1": {}, "2": {}})
        edit(d, "2", ["revises:", "  - t.a.1 :: judgment :: the case was right"])
        errors, warnings = problems(d)
        self.assertEqual(errors, [])
        self.assertTrue(any("not marked superseded" in w for w in warnings))


class SourceKindAndAnchorTests(unittest.TestCase):
    def test_rule_without_source_kind_is_an_error(self):
        d = make_repo({"1": {}})
        edit(d, "1", replace={"source_kind: primary\n": ""})
        self.assertTrue(any("source_kind" in e for e in problems(d)[0]))

    def test_unanchored_tenet_is_warned(self):
        d = make_repo({"1": {}})
        (d / "gems" / "t" / "tenets").mkdir()
        base = (d / "gems" / "t" / "a" / "1.md").read_text()
        t = base.replace("id: t.a.1", "id: t.tenets.x").replace("level: top", "level: top\nlayer: tenet\ngrounding: native").replace('quote: "hello world"\n', "")
        (d / "gems" / "t" / "tenets" / "x.md").write_text(t)
        self.assertTrue(any("no anchor" in w for w in problems(d)[1]))


class LedgerTests(unittest.TestCase):
    def _add(self, d, **kw):
        args = dict(claim="It will rise", p="0.7", resolve_by="2026-12-01", criteria="close above 100", principles="t.a.1", domain="investing", why="because")
        args.update(kw)
        argv = ["--root", str(d), "add"]
        for k, v in args.items():
            argv += ["--" + k.replace("_", "-"), v]
        return ledger.main(argv)

    def test_add_validates_probability_and_principles(self):
        d = make_repo({"1": {}})
        self.assertEqual(self._add(d), 0)
        self.assertEqual(self._add(d, claim="Another", p="1.2"), 1)
        self.assertEqual(self._add(d, claim="Third", principles="t.a.404"), 1)

    def test_resolution_is_written_once(self):
        d = make_repo({"1": {}})
        self._add(d)
        stem = next((d / "ledger").glob("*.md")).stem
        self.assertEqual(ledger.main(["--root", str(d), "resolve", stem, "yes"]), 0)
        self.assertEqual(ledger.main(["--root", str(d), "resolve", stem, "no"]), 1)
        rows = ledger.resolved(ledger.load(d))
        self.assertEqual(rows[0]["outcome"], "yes")

    def test_brier_and_right_call(self):
        rows = [{"p": "0.8", "outcome": "yes"}, {"p": "0.8", "outcome": "no"}]
        self.assertAlmostEqual(ledger.brier(rows), ((0.2 ** 2) + (0.8 ** 2)) / 2)
        self.assertTrue(ledger.right_call(rows[0]))
        self.assertFalse(ledger.right_call(rows[1]))

    def test_progress_refuses_to_judge_on_thin_data(self):
        d = make_repo({"1": {}})
        self._add(d)
        stem = next((d / "ledger").glob("*.md")).stem
        ledger.main(["--root", str(d), "resolve", stem, "yes"])
        import io
        import contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            ledger.main(["--root", str(d), "progress"])
        self.assertIn("insufficient data", buf.getvalue())

    def test_rejected_entry_leaves_no_file(self):
        d = make_repo({"1": {}})
        self.assertEqual(self._add(d, principles="t.a.404"), 1)
        self.assertEqual(list((d / "ledger").glob("*.md")) if (d / "ledger").exists() else [], [])

    def test_checker_flags_a_hand_written_bad_entry(self):
        d = make_repo({"1": {}})
        (d / "ledger").mkdir()
        (d / "ledger" / "x.md").write_text("---\nid: ledger.x\nclaim: c\np: 0.5\nresolve_by: 2026-12-01\ncriteria: k\nprinciples: [t.a.404]\ndomain: d\ncreated: 2026-10-19\noutcome:\nresolved_on:\n---\n")
        errors, _, _ = gems.check_problems(d)
        self.assertTrue(any("unknown principle" in e for e in errors))


class AnnotateTests(unittest.TestCase):
    def test_credence_and_check_are_appended_and_validated(self):
        d = make_repo({"1": {}})
        self.assertEqual(annotate.main(["--root", str(d), "credence", "t.a.1", "0.7", "--basis", "read the source"]), 0)
        self.assertEqual(annotate.main(["--root", str(d), "credence", "t.a.1", "0.8", "--basis", "second source agrees"]), 0)
        self.assertEqual(annotate.main(["--root", str(d), "check", "t.a.1", "--by", "isaac", "--note", "ok"]), 0)
        g = gems.load_gems(d)[0]["t.a.1"]
        self.assertEqual(len(g["credence_log"]), 2)
        self.assertTrue(g["checked_by"][0].startswith("isaac ::"))
        self.assertEqual(problems(d)[0], [])

    def test_rejects_out_of_range_credence(self):
        d = make_repo({"1": {}})
        self.assertEqual(annotate.main(["--root", str(d), "credence", "t.a.1", "1.4", "--basis", "x"]), 1)


if __name__ == "__main__":
    unittest.main()
