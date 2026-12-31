import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_teach  # noqa: E402

GOOD = {
    "hook": {"q": "q", "a": "**a**", "t": 10}, "one_liner": "x", "quick": ["a"], "source_note": "n",
    "sections": [{"title": "s", "t": 20, "frame": "frames/a.png", "blocks": [
        {"type": "table", "head": ["a", "b"], "rows": [["1", "2"]]},
        {"type": "callout", "kind": "pitfall", "text": "p"}]}],
    "quiz": [{"q": "q", "a": "a", "t": 30}],
}
LECTURE = {"duration_sec": 100, "segments": [{"frame": "frames/a.png", "frames": ["frames/b.png"]}]}


class CheckTeachTest(unittest.TestCase):
    def test_good_file_passes(self):
        self.assertEqual(check_teach.check(GOOD, LECTURE), [])

    def test_reports_each_kind_of_problem(self):
        bad = {
            "hook": {"q": "q", "a": "a", "t": 500}, "one_liner": "x", "quick": ["**open"], "source_note": "n",
            "sections": [{"title": "s", "frame": "frames/zzz.png", "blocks": [
                {"type": "table", "head": ["a", "b"], "rows": [["1"]]},
                {"type": "callout", "kind": "warning", "text": "p"},
                {"type": "quote", "text": "p"}]}],
            "quiz": [{"q": "q"}],
        }
        out = "\n".join(check_teach.check(bad, LECTURE))
        for needle in ("past the end", "unbalanced **", "not one of the lecture's frames", "row 1 has 1 cells",
                       "callout kind", "unknown type 'quote'", "quiz 1: needs q and a"):
            self.assertIn(needle, out)


if __name__ == "__main__":
    unittest.main()
