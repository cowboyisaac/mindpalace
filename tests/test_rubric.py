import contextlib
import copy
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import gemlint  # noqa: E402
import gems  # noqa: E402
import rubric  # noqa: E402

RUBRIC = gemlint.load_rubric()
REAL, _ = gems.load_gems(ROOT)

GOOD_RULE = {
    "id": "t.rules.good", "title": "Avoid leverage that can wipe you out, because one zero erases all prior gains",
    "kind": "heuristic", "evidence": "asserted-observation", "applies_when": "when borrowed money could magnify your returns",
    "prescribes": "avoid leverage that can wipe you out, because one zero erases all prior gains",
    "quote": "History tells us that leverage all too often produces zeroes, even when it is employed by very smart people.",
    "where": "2010 Chairman's letter", "_body": "Source note.",
}
GOOD_TENET = {
    "id": "t.tenets.good", "layer": "tenet", "name": "Margin of safety", "title": "Buy only when the price leaves room for being wrong",
    "plain": "Build in a cushion: buy only when being somewhat wrong still leaves you fine.", "kind": "heuristic", "evidence": "none",
    "applies_when": "you are about to commit money on an estimate of value",
    "prescribes": "demand a price well below your conservative estimate of value, so a wrong estimate still leaves you safe",
    "falsifier": "Buying at large discounts earns no better risk-adjusted return than buying at fair value, across many decisions.",
    "grounding": "derived", "because": ["foundation.bayes"],
    "_body": "Your estimate of value is itself uncertain, and a wrong estimate must not be able to ruin you. Draft: my derivation.",
}
BAD_RULE = {
    "id": "t.rules.bad", "title": "History tells us that leverage all too often produces zeroes, even when it is employed by very smart people.",
    "kind": "empirical-claim", "evidence": "data", "applies_when": "always", "prescribes": "be careful",
    "quote": "History tells us that leverage all too often produces zeroes, even when it is employed by very smart people.", "_body": "x",
}
BAD_TENET = {
    "id": "t.tenets.bad", "layer": "tenet", "name": "Buy only when the price leaves room for being wrong",
    "title": "Buy only when the price leaves room for being wrong", "plain": "Buy only when the price leaves room for being wrong",
    "kind": "heuristic", "evidence": "none", "applies_when": "you buy something",
    "prescribes": "see foundation.survival and Tenet 6 for what to do here",
    "grounding": "derived", "because": ["foundation.bayes"], "_body": "Follows from Bayes.",
}


def entry(i, verdict, reason="", lint=(), note=""):
    return {"ts": "2026-10-19T10:%02d:00" % i, "gem": "t.rules.g%d" % i, "reviewer": "owner", "verdict": verdict, "reason": reason,
            "note": note, "rubric_version": 1, "lint": list(lint)}


def make_root(entries, raw_lines=()):
    d = Path(tempfile.mkdtemp())
    (d / "audits" / "reviews").mkdir(parents=True)
    lines = [json.dumps(e) for e in entries] + list(raw_lines)
    (d / "audits" / "reviews" / "log.jsonl").write_text("\n".join(lines) + "\n")
    return d


def run(fn, *a):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        fn(*a)
    return buf.getvalue()


SYNTHETIC = [
    entry(1, "sent_back", "crisp-name", ["crisp-name"]),
    entry(2, "sent_back", "crisp-name", ["crisp-name"]),
    entry(3, "sent_back", "crisp-name", []),
    entry(4, "sent_back", "other", ["crisp-name"], "Quote is too long!"),
    entry(5, "sent_back", "other", [], "quote is too long"),
    entry(6, "checked", "", ["crisp-name"]),
    entry(7, "checked", "", ["crisp-name"]),
    entry(8, "checked", "", []),
    entry(9, "checked", "", ["has-falsifier"]),
    entry(10, "checked", "", ["has-falsifier"]),
    entry(11, "checked", "", []),
    entry(12, "sent_back", "one-claim", []),
]


class Tests(unittest.TestCase):
    def test_rubric_is_well_formed(self):
        cs = RUBRIC["criteria"]
        self.assertIsInstance(RUBRIC["version"], int)
        self.assertGreaterEqual(RUBRIC["version"], 1)
        self.assertTrue(10 <= len(cs) <= 15, len(cs))
        ids = [c["id"] for c in cs]
        self.assertEqual(len(ids), len(set(ids)))
        for c in cs:
            self.assertRegex(c["id"], r"^[a-z]+(-[a-z]+)*$")
            self.assertLessEqual(len(c["title"].split()), 4, c["id"])
            self.assertIn(c["check"], ("mechanical", "judgment"))
            self.assertTrue(c["applies"] and set(c["applies"]) <= {"rule", "tenet", "foundation"}, c["id"])
            self.assertTrue(c["why"].strip(), c["id"])
            for side in ("good", "bad"):
                self.assertTrue(c[side]["text"].strip() and c[side]["source"].strip(), (c["id"], side))
            self.assertTrue(c["bad"]["why"].strip(), c["id"])

    def test_every_example_source_is_constructed_or_a_real_gem(self):
        for c in RUBRIC["criteria"]:
            for side in ("good", "bad"):
                src = c[side]["source"]
                self.assertTrue(src == "constructed" or src in REAL, "%s %s: %s" % (c["id"], side, src))

    def test_every_item_rests_on_real_principles_or_says_it_is_a_convention(self):
        for item in RUBRIC["criteria"] + RUBRIC["mechanisms"]:
            ids = item.get("rests_on") or []
            name = item.get("id") or item.get("what")
            if not ids:
                self.assertTrue((item.get("convention") or "").strip(), name)
            for i in ids:
                self.assertTrue(i.startswith("foundation.") and i in REAL, "%s -> %s" % (name, i))

    def test_every_mechanical_criterion_has_a_check_and_vice_versa(self):
        mech = {c["id"] for c in RUBRIC["criteria"] if c["check"] == "mechanical"}
        self.assertEqual(mech, set(gemlint.CHECKS))

    def test_good_examples_pass_their_own_mechanical_check(self):
        for c in RUBRIC["criteria"]:
            src = c["good"]["source"]
            if c["check"] == "mechanical" and src in REAL:
                g = dict(REAL[src], id=src)
                self.assertNotIn(c["id"], gemlint.lint_gem(g, REAL), "%s fails its own good example %s" % (c["id"], src))

    def test_known_good_gems_pass(self):
        self.assertEqual(gemlint.lint_gem(GOOD_RULE, {}), [])
        self.assertEqual(gemlint.lint_gem(GOOD_TENET, {"foundation.bayes": {}}), [])

    def test_bad_gems_are_flagged(self):
        self.assertEqual(set(gemlint.lint_gem(BAD_RULE, {})), {
            "condition-and-action", "has-falsifier", "paraphrase-not-copy", "short-verbatim-quote", "evidence-backed"})
        self.assertEqual(set(gemlint.lint_gem(BAD_TENET, {"foundation.bayes": {}})), {
            "crisp-name", "plain-one-liner", "grounding-explained", "has-falsifier", "no-ids-in-text"})
        long_quote = dict(GOOD_RULE, quote=" ".join(["word"] * 40))
        self.assertEqual(gemlint.lint_gem(long_quote, {}), ["short-verbatim-quote"])

    def test_lint_does_not_change_the_gem(self):
        before = copy.deepcopy(BAD_RULE)
        gemlint.lint_gem(BAD_RULE, {})
        self.assertEqual(BAD_RULE, before)

    def test_native_tenet_must_not_cite_a_foundation_principle(self):
        g = dict(GOOD_TENET, grounding="native", because=["foundation.bayes"])
        self.assertIn("grounding-explained", gemlint.lint_gem(g, {"foundation.bayes": {}}))
        native_ok = dict(g, because=[], _body="Closest foundation principle: Bayesian. What is left over: a value the foundation does not supply, stated at some length here.")
        self.assertNotIn("grounding-explained", gemlint.lint_gem(native_ok, {}))
        native_silent = dict(g, because=[], _body="It is the school's own commitment and not derivable from the foundation as it stands today at all.")
        self.assertIn("grounding-explained", gemlint.lint_gem(native_silent, {}))

    def test_lint_all_runs_on_the_real_palace_and_summary_prints(self):
        flagged = gemlint.lint_all(ROOT)
        self.assertIsInstance(flagged, dict)
        self.assertTrue(all(fl for fl in flagged.values()))
        self.assertIn("flagged", run(gemlint.main, ["--summary"]))

    def test_calibration_computed_on_a_synthetic_log(self):
        log = []
        def add(conf, verdict, n):
            for _ in range(n):
                e = entry(len(log), verdict)
                e["my_confidence"] = conf
                log.append(e)
        add(0.6, "checked", 3); add(0.6, "sent_back", 3)
        add(0.4, "checked", 1); add(0.4, "sent_back", 3)
        add(0.2, "sent_back", 2)
        log += [entry(20, "checked"), dict(entry(21, "sent_back"), my_confidence=None)]
        d = make_root(log)
        c = rubric.analyse(d)["calibration"]
        self.assertTrue(c["enough"])
        self.assertEqual(c["n"], 12)
        self.assertAlmostEqual(c["mean_conf"], 5.6 / 12)
        self.assertAlmostEqual(c["agreed"], 4 / 12)
        self.assertAlmostEqual(c["brier"], 2.48 / 12)
        self.assertEqual([(b["label"], b["n"]) for b in c["bins"]], [("under 0.3", 2), ("0.3 to 0.5", 4), ("0.5 to 0.7", 6)])
        self.assertAlmostEqual(c["bins"][2]["agreed"], 0.5)
        out = run(rubric.cmd_report, d)
        self.assertIn("My calibration", out)
        self.assertIn("overconfident", out)
        self.assertIn("0.207", out)

    def test_calibration_refuses_below_ten_reviews_with_a_stated_confidence(self):
        log = [dict(entry(i, "checked" if i % 2 else "sent_back"), my_confidence=0.5) for i in range(9)] + [entry(30 + i, "checked") for i in range(5)]
        d = make_root(log)
        c = rubric.analyse(d)["calibration"]
        self.assertEqual((c["n"], c["enough"]), (9, False))
        out = run(rubric.cmd_report, d)
        self.assertIn("insufficient data (needs 10 reviews with a stated confidence); 9 so far", out)
        self.assertNotIn("Brier", out)

    def test_calibration_ignores_old_lines_and_bad_values(self):
        log = [entry(1, "checked"), dict(entry(2, "checked"), my_confidence="0.5"), dict(entry(3, "checked"), my_confidence=True),
               dict(entry(4, "checked"), my_confidence=1.5), dict(entry(5, "checked"), my_confidence=0), dict(entry(6, "checked"), my_confidence=0.5)]
        self.assertEqual(rubric.calibration(log)["n"], 1)
        self.assertEqual(rubric.calibration([])["n"], 0)

    def test_missing_log_has_no_calibration(self):
        d = Path(tempfile.mkdtemp())
        c = rubric.analyse(d)["calibration"]
        self.assertEqual((c["n"], c["enough"], c["brier"]), (0, False, None))
        self.assertIn("insufficient data (needs 10 reviews with a stated confidence); 0 so far", run(rubric.cmd_report, d))

    def test_missing_log_is_zero_reviews(self):
        d = Path(tempfile.mkdtemp())
        self.assertEqual(rubric.analyse(d)["n"], 0)
        self.assertIn("insufficient data (needs 10 reviews)", run(rubric.cmd_report, d))

    def test_report_refuses_below_ten_reviews(self):
        d = make_root(SYNTHETIC[:9])
        self.assertFalse(rubric.analyse(d)["enough"])
        out = run(rubric.cmd_report, d)
        self.assertIn("insufficient data (needs 10 reviews)", out)
        self.assertNotIn("precision", out)
        self.assertIn("No proposals", run(rubric.cmd_propose, d, True))
        self.assertFalse((d / "audits" / "rubric").exists())

    def test_precision_and_recall_on_a_synthetic_log(self):
        d = make_root(SYNTHETIC, raw_lines=["not json"])
        r = rubric.analyse(d)
        self.assertTrue(r["enough"])
        self.assertEqual((r["n"], r["sent_back"], r["checked"], r["bad_lines"]), (12, 6, 6, 1))
        self.assertAlmostEqual(r["base_rate"], 0.5)
        cn = r["criteria"]["crisp-name"]
        self.assertEqual((cn["flagged"], cn["sent_back"], cn["checked"]), (5, 3, 2))
        self.assertAlmostEqual(cn["precision"], 0.6)
        self.assertEqual((cn["reason_total"], cn["reason_caught"]), (3, 2))
        self.assertAlmostEqual(cn["recall"], 2 / 3)
        hf = r["criteria"]["has-falsifier"]
        self.assertEqual((hf["flagged"], hf["sent_back"]), (2, 0))
        self.assertAlmostEqual(hf["precision"], 0.0)
        self.assertEqual(r["judgment_reasons"]["one-claim"], 1)
        self.assertEqual(r["uncovered"], [("note", "quote is too long", 2)])
        out = run(rubric.cmd_report, d)
        self.assertIn("predicts rejection", out)
        self.assertIn("quote is too long", out)

    def test_goodhart_warning_when_lint_rises_but_acceptance_does_not(self):
        rising = {"halves": [{"n": 6, "accept": 4 / 6, "lint_pass": 2 / 6}, {"n": 6, "accept": 3 / 6, "lint_pass": 5 / 6}]}
        self.assertIn("Goodhart", rubric.goodhart_warning(rising))
        healthy = {"halves": [{"n": 6, "accept": 3 / 6, "lint_pass": 2 / 6}, {"n": 6, "accept": 5 / 6, "lint_pass": 5 / 6}]}
        self.assertIsNone(rubric.goodhart_warning(healthy))
        self.assertIsNone(rubric.goodhart_warning({"halves": None}))

    def test_propose_prints_drafts_and_never_edits_the_rubric(self):
        before = (ROOT / "tools" / "rubric.json").read_bytes()
        log = SYNTHETIC + [entry(13, "sent_back", "other", [], "Quote is too long")]
        d = make_root(log)
        out = run(rubric.cmd_propose, d, True)
        self.assertIn("DRAFT", out)
        self.assertIn("Draft a new criterion: quote is too long", out)
        files = list((d / "audits" / "rubric" / "proposals").glob("*.md"))
        self.assertEqual(len(files), 1)
        self.assertRegex(files[0].name, r"^\d{4}-\d{2}-\d{2}-rubric-v%d\.md$" % RUBRIC["version"])
        self.assertIn("Status: draft", files[0].read_text())
        self.assertEqual((ROOT / "tools" / "rubric.json").read_bytes(), before)
        run(rubric.cmd_propose, d, True)
        self.assertEqual(len(list((d / "audits" / "rubric" / "proposals").glob("*.md"))), 2)


if __name__ == "__main__":
    unittest.main()
