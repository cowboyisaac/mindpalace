import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import gems  # noqa: E402
import new_school  # noqa: E402


class NewSchoolTests(unittest.TestCase):
    def _root(self):
        d = Path(tempfile.mkdtemp())
        (d / "gems").mkdir()
        (d / "gems" / "schools.txt").write_text("# header\n")
        (d / "audits").mkdir()
        return d

    def test_scaffold_creates_folders_and_lists_school(self):
        d = self._root()
        self.assertEqual(new_school.main(["munger", "Charlie Munger", "Mental models", "--root", str(d)]), 0)
        self.assertTrue((d / "gems" / "munger" / "tenets").is_dir())
        self.assertTrue((d / "gems" / "munger" / "rules").is_dir())
        schools = gems.load_schools(d)
        self.assertEqual(schools["munger"]["name"], "Charlie Munger")
        self.assertEqual(gems.cmd_check(d), 0)

    def test_duplicate_and_reserved_ids_are_refused(self):
        d = self._root()
        self.assertEqual(new_school.main(["munger", "M", "x", "--root", str(d)]), 0)
        self.assertEqual(new_school.main(["munger", "M", "x", "--root", str(d)]), 1)
        self.assertEqual(new_school.main(["foundation", "F", "x", "--root", str(d)]), 1)
        self.assertEqual(new_school.main(["Bad Id", "B", "x", "--root", str(d)]), 1)

    def test_each_school_keeps_its_own_source(self):
        d = self._root()
        new_school.main(["a", "A", "x", "--source", "sources/a.txt", "--root", str(d)])
        (d / "sources").mkdir()
        (d / "sources" / "a.txt").write_text("hello world")
        self.assertEqual(set(gems.source_texts(d)), {"a"})


if __name__ == "__main__":
    unittest.main()
