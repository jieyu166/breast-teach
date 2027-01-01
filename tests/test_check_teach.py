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

    def test_chapter_file(self):
        chapter = {"title": "第 1 章", "source": "出處", "hook": {"q": "q", "a": "a", "ref": "原書 Table 1.1"},
                   "one_liner": "x", "quick": ["a"], "source_note": "n",
                   "sections": [{"title": "s", "ref": "原書〈Heading〉", "blocks": [{"type": "p", "text": "p"}]}],
                   "quiz": [{"q": "q", "a": "a"}]}
        self.assertEqual(check_teach.check(chapter, None, chapter=True), [])
        out = "\n".join(check_teach.check(dict(GOOD, quiz=[{"q": "q", "a": "a", "ref": ""}]), None, chapter=True))
        for needle in ("missing title", "missing source", "hook: a chapter has no t", "section 1: a chapter has no frame",
                       "quiz 1: ref must be a non-empty string"):
            self.assertIn(needle, out)
        self.assertEqual(check_teach.check(dict(GOOD, hook={"q": "q", "a": "a", "ref": "講義 p3"}), LECTURE), [])

    def test_diff_file(self):
        good = {"format": "diff-1", "against": {"course": "2024-x", "stem": "old"}, "summary": "s", "source_note": "n",
                "added": [{"text": "a", "t": 10}], "removed": [{"text": "r", "t": 900}],
                "changed": [{"old": "o", "new": "n", "old_t": 900, "t": 20}],
                "issues": [{"which": "old", "text": "i", "t": 950}]}
        old = {"stem": "old", "duration_sec": 1000}
        self.assertEqual(check_teach.check_diff(good, LECTURE, old), [])
        bad = {"format": "diff-1", "against": {"course": "2024-x", "stem": "other"}, "summary": "s",
               "added": [{"text": "a", "t": 900}], "changed": [{"old": "o", "old_t": 2000}],
               "issues": [{"text": "i"}]}
        out = "\n".join(check_teach.check_diff(bad, LECTURE, old))
        for needle in ("against.stem", "missing source_note", "past the end of the new lecture",
                       "past the end of the old lecture", "changed 1: missing new", "which must be"):
            self.assertIn(needle, out)


if __name__ == "__main__":
    unittest.main()
