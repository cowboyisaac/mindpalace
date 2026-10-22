import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "tools"))
import addrule  # noqa: E402
import gems  # noqa: E402
import ingest  # noqa: E402
import search  # noqa: E402
from test_gems import make_repo  # noqa: E402

TEXT = """It is wrong always, everywhere, and for anyone, to believe anything upon insufficient evidence.

A second paragraph about something else entirely, concerning gardens and the weather in spring.

The credulous man is father to the liar and the cheat; he lives in the bosom of this his family."""


def repo_with_source():
    d = make_repo({"1": {}})
    (d / "sources" / "t").mkdir(parents=True)
    (d / "sources" / "t" / "essay.txt").write_text(TEXT)
    (d / "gems" / "schools.txt").write_text("t | T | x | sources/t.txt\n")
    ingest.combine(d, "t")
    (d / "gems" / "t" / "tenets").mkdir()
    (d / "gems" / "foundation").mkdir()
    base = (d / "gems" / "t" / "a" / "1.md").read_text()
    (d / "gems" / "foundation" / "f.md").write_text(base.replace("id: t.a.1", "id: foundation.f").replace("level: top", "level: top\nlayer: foundation"))
    tenet = base.replace("id: t.a.1", "id: t.tenets.duty").replace("because: []", "because: [foundation.f]")
    (d / "gems" / "t" / "tenets" / "duty.md").write_text(tenet.replace("level: top", "level: top\nlayer: tenet\ngrounding: derived"))
    return d


class SearchTests(unittest.TestCase):
    def test_ranked_search_finds_passage_and_skips_combined_duplicate(self):
        d = repo_with_source()
        res = search.search(d, "insufficient evidence", kind="source")
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]["name"], "essay")

    def test_quote_finder_returns_verbatim_span_within_word_limit(self):
        d = repo_with_source()
        res = search.find_quote(d, "believe anything on insufficient evidence", "t")
        self.assertTrue(res)
        top = res[0]["quote"]
        self.assertLessEqual(len(top.split()), 25)
        self.assertIn(gems.norm(top), gems.norm(TEXT))

    def test_quote_spans_do_not_merge_a_heading_into_the_next_sentence(self):
        text = "Take Accountability to Earn Equity\n\nApr 13 2019\n\nNaval: Accountability is important because it brings leverage.\n\nHe said: What is true for one is not true for many.\n"
        raw = next(search.chunks(text))[1]
        spans = [t for _, t in search._spans(raw, {"accountability", "leverage", "true", "many"}, 25)]
        self.assertIn("Accountability is important because it brings leverage.", spans)
        self.assertIn("What is true for one is not true for many.", spans)
        self.assertFalse(any("Apr 13 2019" in t or t.startswith("Naval:") for t in spans))

    def test_index_refreshes_when_a_source_changes(self):
        d = repo_with_source()
        self.assertEqual(search.search(d, "gardens", kind="source")[0]["name"], "essay")
        (d / "sources" / "t" / "essay.txt").write_text("Entirely new words about astronomy and telescopes.")
        self.assertEqual(search.search(d, "gardens", kind="source"), [])
        self.assertTrue(search.search(d, "telescopes", kind="source"))

    def test_gems_are_searchable(self):
        d = repo_with_source()
        self.assertTrue(search.search(d, "hello world", kind="gem"))


class IngestTests(unittest.TestCase):
    def test_html_is_cleaned_of_scripts_navigation_and_entities(self):
        html = b"<html><head><script>var x=1;</script></head><body><nav>Menu Home</nav><h1>Title</h1><p>First &amp; second.</p><footer>Footer</footer></body></html>"
        out = ingest.to_text(html, "text/html")
        self.assertIn("First & second.", out)
        self.assertNotIn("Menu", out)
        self.assertNotIn("var x", out)
        self.assertNotIn("Footer", out)

    def test_cut_keeps_only_requested_region(self):
        self.assertEqual(ingest.cut("junk START body END more", "start", "end").strip(), "START body")

    def test_ingest_local_file_writes_source_and_combined(self):
        d = Path(tempfile.mkdtemp())
        f = d / "in.html"
        f.write_bytes(b"<html><body><p>Alpha beta gamma.</p></body></html>")
        (d / "gems").mkdir()
        (d / "gems" / "schools.txt").write_text("")
        self.assertEqual(ingest.main([str(f), "--school", "x", "--name", "doc", "--root", str(d)]), 0)
        self.assertIn("Alpha beta gamma.", (d / "sources" / "x" / "doc.txt").read_text())
        self.assertIn("=== doc.txt ===", (d / "sources" / "x.txt").read_text())
        self.assertEqual(ingest.main([str(f), "--school", "x", "--name", "doc", "--root", str(d)]), 1)


class AddRuleTests(unittest.TestCase):
    ARGS = ["--school", "t", "--tenet", "duty", "--find", "wrong always everywhere believe insufficient evidence", "--ref", "Essay", "--where", "The essay",
            "--title", "Believe only on enough evidence", "--when", "you form a belief", "--do", "check the evidence first"]

    def test_writes_a_valid_rule_whose_quote_is_copied_from_the_source(self):
        d = repo_with_source()
        self.assertEqual(addrule.main(self.ARGS + ["--root", str(d)]), 0)
        text = (d / "gems" / "t" / "rules" / "believe-only-on-enough-evidence.md").read_text()
        self.assertIn("insufficient evidence", text)
        self.assertIn("because: [t.tenets.duty]", text)
        errors, _, _ = gems.check_problems(d)
        self.assertEqual([e for e in errors if "believe-only" in e], [])

    def test_refuses_unknown_tenet_and_duplicates(self):
        d = repo_with_source()
        bad = [a if a != "duty" else "nope" for a in self.ARGS]
        self.assertEqual(addrule.main(bad + ["--root", str(d)]), 1)
        self.assertEqual(addrule.main(self.ARGS + ["--root", str(d)]), 0)
        self.assertEqual(addrule.main(self.ARGS + ["--root", str(d)]), 1)


if __name__ == "__main__":
    unittest.main()
