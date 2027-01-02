import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build  # noqa: E402

LECTURE = {
    "schema_version": "2.1", "stem": "01-demo", "title": "示範課 <b>", "duration_sec": 600,
    "overall_summary_zh": "摘要", "takeaways_zh": ["重點一"],
    "segments": [{
        "index": 1, "start_sec": 0, "end_sec": 600, "title": "第一段", "summary_zh": "段摘要",
        "bullets_zh": [{"text": "條列", "t": 75}, {"text": "無時間", "t": None}],
        "question": {"q": "問題？", "a": "答案", "answer_sec": 90},
    }],
    "questions_zh": [{"text": "跨段題", "segments": [1]}],
}
CFG = {"site_title": "測試站", "media_base": "/courses/Breast",
       "courses": [{"id": "2026-x", "series": "系列", "year": 2026, "title": "課", "path": "2026/X y"},
                   {"id": "2025-empty", "series": "系列", "year": 2025, "title": "空", "path": "2025/none"}]}


class BuildTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.src, self.out = root / "src", root / "out"
        folder = self.src / "2026" / "X y"
        folder.mkdir(parents=True)
        (folder / "01-demo.json").write_text(json.dumps(LECTURE), encoding="utf-8")
        (folder / "01-demo.viewer.html").write_text("", encoding="utf-8")
        (folder / "notes.json").write_text('{"not": "a lecture"}', encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_builds_pages_and_skips_non_lecture_json(self):
        counts = build.build(CFG, build.open_source(str(self.src)), self.out)
        self.assertEqual(counts, {"2026-x": 1, "2025-empty": 0})
        page = (self.out / "c" / "2026-x" / "01.html").read_text(encoding="utf-8")
        self.assertIn("示範課 &lt;b&gt;", page)
        self.assertNotIn("<b>", page)
        self.assertIn('href="/courses/Breast/2026/X%20y/01-demo.viewer.html#t=75"', page)
        self.assertIn("#t=90", page)
        self.assertNotIn("講義 PDF", page)
        self.assertIn("跨段題", page)
        self.assertNotIn('data-tab="teach"', page)
        self.assertLess(page.index('data-tab="outline"'), page.index('data-tab="quick"'))
        self.assertIn("還沒有筆記資料", (self.out / "c" / "2025-empty" / "index.html").read_text(encoding="utf-8"))

    def test_falls_back_to_video_when_no_player_page(self):
        folder = self.src / "2026" / "X y"
        (folder / "01-demo.viewer.html").unlink()
        (folder / "01-demo.mp4").write_text("", encoding="utf-8")
        build.build(CFG, build.open_source(str(self.src)), self.out)
        page = (self.out / "c" / "2026-x" / "01.html").read_text(encoding="utf-8")
        self.assertIn("01-demo.mp4#t=75", page)
        self.assertIn("播放頁尚未生成", (self.out / "c" / "2026-x" / "index.html").read_text(encoding="utf-8"))

    def test_search_index_is_safe_to_embed(self):
        lec = dict(LECTURE, title="x</script>")
        (self.src / "2026" / "X y" / "01-demo.json").write_text(json.dumps(lec), encoding="utf-8")
        build.build(CFG, build.open_source(str(self.src)), self.out)
        home = (self.out / "index.html").read_text(encoding="utf-8")
        self.assertEqual(home.count("</script>"), 2)

    def test_teach_file_leads_the_page_and_is_not_listed_as_a_lecture(self):
        teach = {"hook": {"q": "先想？", "a": "**答**", "t": 30}, "quick": ["一行"],
                 "sections": [{"title": "表", "t": 75, "frame": "frames/a b.png", "blocks": [
                     {"type": "table", "head": ["情境", "做法"], "rows": [["cN0 <x>", "SLNB"]]},
                     {"type": "callout", "kind": "pitfall", "text": "小心"},
                     {"type": "steps", "items": ["一", "二"]}]}]}
        (self.src / "2026" / "X y" / "01-demo.teach.json").write_text(json.dumps(teach), encoding="utf-8")
        counts = build.build(CFG, build.open_source(str(self.src)), self.out)
        self.assertEqual(counts["2026-x"], 1)
        page = (self.out / "c" / "2026-x" / "01.html").read_text(encoding="utf-8")
        self.assertLess(page.index('data-tab="teach"'), page.index('data-tab="outline"'))
        self.assertIn("<strong>答</strong>", page)
        self.assertIn("<td>cN0 &lt;x&gt;</td>", page)
        self.assertIn('class="co pitfall"', page)
        self.assertIn("<ol><li>一</li>", page)
        self.assertIn("/courses/Breast/2026/X%20y/frames/a%20b.png", page)
        self.assertIn("<li>一行</li>", page)
        self.assertIn("教學版", (self.out / "c" / "2026-x" / "index.html").read_text(encoding="utf-8"))

    def test_teach_folder_overrides_and_bad_teach_file_is_ignored(self):
        (self.src / "2026" / "X y" / "01-demo.teach.json").write_text("{not json", encoding="utf-8")
        build.build(CFG, build.open_source(str(self.src)), self.out)
        self.assertNotIn('data-tab="teach"', (self.out / "c" / "2026-x" / "01.html").read_text(encoding="utf-8"))
        extra = Path(self.tmp.name) / "teach" / "2026" / "X y"
        extra.mkdir(parents=True)
        (extra / "01-demo.teach.json").write_text(json.dumps({"sections": [{"title": "外部"}]}), encoding="utf-8")
        build.build(CFG, build.open_source(str(self.src)), self.out, str(Path(self.tmp.name) / "teach"))
        self.assertIn("外部", (self.out / "c" / "2026-x" / "01.html").read_text(encoding="utf-8"))

    def test_no_practice_tab_without_questions_and_home_keeps_listed_order(self):
        old = {k: v for k, v in LECTURE.items() if k != "questions_zh"}
        old["segments"] = [{k: v for k, v in LECTURE["segments"][0].items() if k != "question"}]
        folder = self.src / "2026" / "Z"
        folder.mkdir(parents=True)
        (folder / "01-old.json").write_text(json.dumps(old), encoding="utf-8")
        cfg = dict(CFG, courses=[{"id": "2026-z", "series": "系列", "year": 2026, "title": "甲", "path": "2026/Z"},
                                 CFG["courses"][0]])
        build.build(cfg, build.open_source(str(self.src)), self.out)
        page = (self.out / "c" / "2026-z" / "01.html").read_text(encoding="utf-8")
        self.assertNotIn('data-tab="quiz"', page)
        self.assertIn('data-tab="quiz"', (self.out / "c" / "2026-x" / "01.html").read_text(encoding="utf-8"))
        home = (self.out / "index.html").read_text(encoding="utf-8")
        self.assertLess(home.index("c/2026-z/"), home.index("c/2026-x/"))

    def test_comparison_shows_on_both_lectures_and_is_not_a_lecture(self):
        old_folder = self.src / "2024" / "W"
        old_folder.mkdir(parents=True)
        (old_folder / "03-old.json").write_text(json.dumps(dict(LECTURE, title="舊課")), encoding="utf-8")
        (old_folder / "03-old.viewer.html").write_text("", encoding="utf-8")
        diff = {"format": "diff-1", "against": {"course": "2024-w", "stem": "03-old"}, "summary": "差別 <i>",
                "added": [{"topic": "甲", "text": "新增的 **重點**", "t": 75, "page": "p3"}],
                "removed": [{"text": "舊的才有", "t": 30}],
                "changed": [{"old": "舊說法", "new": "新說法", "old_t": 40, "t": 80, "note": "原因"}],
                "issues": [{"which": "old", "text": "口誤", "t": 50}], "source_note": "說明"}
        new_folder = self.src / "2026" / "X y"
        (new_folder / "01-demo.diff.json").write_text(json.dumps(diff), encoding="utf-8")
        (new_folder / "02-lost.json").write_text(json.dumps(dict(LECTURE, stem="02-lost")), encoding="utf-8")
        (new_folder / "02-lost.diff.json").write_text(
            json.dumps(dict(diff, against={"course": "2024-w", "stem": "nope"})), encoding="utf-8")
        cfg = dict(CFG, courses=[CFG["courses"][0],
                                 {"id": "2024-w", "series": "系列", "year": 2024, "title": "舊", "path": "2024/W"}])
        counts = build.build(cfg, build.open_source(str(self.src)), self.out)
        self.assertEqual(counts, {"2026-x": 2, "2024-w": 1})          # .diff.json files are not lectures
        new = (self.out / "c" / "2026-x" / "01.html").read_text(encoding="utf-8")
        old = (self.out / "c" / "2024-w" / "01.html").read_text(encoding="utf-8")
        for page_html, other in ((new, "../2024-w/01.html#tab-diff"), (old, "../2026-x/01.html#tab-diff")):
            self.assertIn('data-tab="diff"', page_html)
            self.assertIn(other, page_html)
            self.assertIn("只有 2026 有講（1）", page_html)
            self.assertIn("只有 2024 有講（1）", page_html)
            self.assertIn("新增的 <strong>重點</strong>", page_html)
            self.assertIn("差別 &lt;i&gt;", page_html)
            self.assertIn("2024/W/03-old.viewer.html#t=30", page_html)     # removed item plays the old lecture
            self.assertIn("X%20y/01-demo.viewer.html#t=75", page_html)     # added item plays the new one
        self.assertNotIn('data-tab="diff"', (self.out / "c" / "2026-x" / "02.html").read_text(encoding="utf-8"))
        self.assertIn("跨年比較", (self.out / "c" / "2024-w" / "index.html").read_text(encoding="utf-8"))

    def test_older_notes_without_title_or_duration_are_read(self):
        folder = self.src / "2025" / "Old"
        folder.mkdir(parents=True)
        old = {"video_title": "舊格式課", "overall_summary_zh": "摘要", "takeaways_zh": ["重點"],
               "segments": [{"index": 1, "start_time": "00:00", "end_time": "02:00", "start_sec": 0, "end_sec": 120,
                             "title": "第一段", "summary_zh": "段摘要", "bullets_zh": ["純文字條列"]},
                            {"index": 2, "start_sec": 120, "end_sec": 300, "title": "第二段", "bullets_zh": []}]}
        (folder / "20250517-01.json").write_text(json.dumps(old), encoding="utf-8")
        (folder / "untitled.json").write_text(json.dumps({"segments": [{"index": 1}]}), encoding="utf-8")
        cfg = dict(CFG, courses=[{"id": "2025-old", "series": "系列", "year": 2025, "title": "舊", "path": "2025/Old"}])
        counts = build.build(cfg, build.open_source(str(self.src)), self.out)
        self.assertEqual(counts, {"2025-old": 1})
        page = (self.out / "c" / "2025-old" / "01.html").read_text(encoding="utf-8")
        self.assertIn("舊格式課", page)
        self.assertIn("純文字條列", page)
        self.assertIn("5 分", page)
        self.assertNotIn('data-tab="quiz"', page)
        rows = {r["path"]: r for r in build.open_source(str(self.src)).discover()}
        self.assertEqual(rows["2025/Old"]["lectures"], 1)

    def test_list_leaves_out_backup_folders(self):
        for sub in ("_backup_20261107_pre_v21", "_old/deeper"):
            folder = self.src / "2026" / "X y" / sub
            folder.mkdir(parents=True)
            (folder / "01-demo.json").write_text(json.dumps(LECTURE), encoding="utf-8")
        rows = [r["path"] for r in build.open_source(str(self.src)).discover()]
        self.assertEqual(rows, ["2026/X y"])

    def test_json_whose_segments_are_not_a_list_is_not_a_lecture(self):
        """A status or summary file may carry a count under `segments`; it must not stop the build or --list."""
        folder = self.src / "2026" / "X y"
        (folder / "summary.json").write_text(json.dumps({"title": "統計", "segments": 12}), encoding="utf-8")
        report = {"stem": "01-demo", "title": "報告", "segments": 10}
        (folder / "01-demo.lecture_v4_report.json").write_text(json.dumps(report), encoding="utf-8")
        (folder / "words.json").write_text(json.dumps({"title": "字串", "segments": "none"}), encoding="utf-8")
        (folder / "mixed.json").write_text(json.dumps({"title": "雜", "segments": [3, "x", None]}), encoding="utf-8")
        rows = {r["path"]: r for r in build.open_source(str(self.src)).discover()}
        self.assertEqual(rows["2026/X y"]["lectures"], 1)
        counts = build.build(CFG, build.open_source(str(self.src)), self.out)
        self.assertEqual(counts["2026-x"], 1)

    def test_list_reports_unregistered_folders(self):
        other = self.src / "2025" / "Br2"
        other.mkdir(parents=True)
        (other / "01-demo.json").write_text(json.dumps(LECTURE), encoding="utf-8")
        (other / "index.html").write_text("<title>2025 課 &amp; 二</title>", encoding="utf-8")
        rows = {r["path"]: r for r in build.open_source(str(self.src)).discover()}
        self.assertEqual(rows["2026/X y"]["players"], 1)
        self.assertEqual(rows["2025/Br2"], {"path": "2025/Br2", "lectures": 1, "players": 0, "title": "2025 課 & 二"})

    def test_book_chapters_are_pages_without_video(self):
        chapter = {"title": "第 1 章　Acquisition <x>", "source": "作者. 章名. Chapter 1.", "one_liner": "一句 **重點**",
                   "hook": {"q": "先想？", "a": "答", "ref": "原書 Table 1.2"}, "quick": ["速讀一行"],
                   "sections": [{"title": "小節甲", "ref": "原書〈Views〉", "blocks": [{"type": "p", "text": "內容"}]}],
                   "quiz": [{"q": "題目？", "a": "解答", "ref": "原書 Box 1.1"}], "source_note": "說明"}
        folder = self.src / "books" / "Req"
        folder.mkdir(parents=True)
        (folder / "02 second.teach.json").write_text(json.dumps(dict(chapter, title="第 2 章　Second")), encoding="utf-8")
        (folder / "01 first.teach.json").write_text(json.dumps(chapter), encoding="utf-8")
        (folder / "03 untitled.teach.json").write_text(json.dumps({"sections": [{"title": "x"}]}), encoding="utf-8")
        book = {"id": "req", "series": "教科書", "kind": "book", "title": "某書", "about": "關於這本書", "path": "books/Req"}
        empty = {"id": "none", "series": "教科書", "kind": "book", "title": "還沒寫的書", "path": "books/None"}
        cfg = dict(CFG, courses=[CFG["courses"][0], book, empty])
        counts = build.build(cfg, build.open_source(str(self.src)), self.out)
        self.assertEqual(counts, {"2026-x": 1, "req": 2, "none": 0})
        page = (self.out / "c" / "req" / "01.html").read_text(encoding="utf-8")
        self.assertIn("第 1 章　Acquisition &lt;x&gt;", page)
        self.assertIn("出處：作者. 章名. Chapter 1.", page)
        self.assertIn("1 節　·　1 題", page)
        self.assertIn('<span class="pg">原書〈Views〉</span>', page)
        self.assertIn('<span class="pg">原書 Box 1.1</span>', page)
        self.assertEqual([t for t in ("teach", "quick", "quiz", "outline", "diff") if f'data-tab="{t}"' in page],
                         ["teach", "quick", "quiz"])
        for absent in ("播放", "viewer.html", "<img", "分　·"):
            self.assertNotIn(absent, page)
        course = (self.out / "c" / "req" / "index.html").read_text(encoding="utf-8")
        self.assertIn("2 章", course)
        self.assertIn("關於這本書", course)
        self.assertIn("一句 重點", course)
        self.assertLess(course.index("第 1 章"), course.index("第 2 章"))
        self.assertNotIn("播放頁尚未生成", course)
        home = (self.out / "index.html").read_text(encoding="utf-8")
        self.assertIn("1 門課　·　1 堂　·　1 本書　·　2 章", home)
        self.assertIn('href="c/req/index.html"', home)
        self.assertNotIn("還沒寫的書", home)                       # a book with no chapters stays off the site
        self.assertFalse((self.out / "c" / "none").exists())
        idx = json.loads(home.split('<script id="idx" type="application/json">')[1].split("</script>")[0].replace("<\\/", "</"))
        kinds = {(r["k"], r["h"]) for r in idx if r["h"].startswith("c/req/01")}
        self.assertEqual(kinds, {("書章", "c/req/01.html"), ("小節", "c/req/01.html#t1"),
                                 ("重點", "c/req/01.html#tab-quick"), ("自測", "c/req/01.html#tab-quiz")})

    def test_book_chapters_can_come_from_the_teach_folder(self):
        extra = Path(self.tmp.name) / "teach" / "books" / "Req"
        extra.mkdir(parents=True)
        (extra / "01 a.teach.json").write_text(json.dumps({"title": "第 1 章", "sections": [{"title": "s"}]}), encoding="utf-8")
        cfg = dict(CFG, courses=[{"id": "req", "series": "教科書", "kind": "book", "title": "某書", "path": "books/Req"}])
        counts = build.build(cfg, build.open_source(str(self.src)), self.out, str(Path(self.tmp.name) / "teach"))
        self.assertEqual(counts, {"req": 1})

    def test_papers_shelf_lists_newest_first(self):
        folder = self.src / "papers" / "Breast"
        folder.mkdir(parents=True)
        for stem, title in (("2019 RG old", "舊文"), ("2026 R new", "新文")):
            (folder / f"{stem}.teach.json").write_text(
                json.dumps({"title": title, "source": "出處", "sections": [{"title": "s"}]}), encoding="utf-8")
        cfg = dict(CFG, courses=[{"id": "papers", "series": "期刊導讀", "kind": "papers", "title": "乳房影像文獻", "path": "papers/Breast"}])
        self.assertEqual(build.build(cfg, build.open_source(str(self.src)), self.out), {"papers": 2})
        self.assertIn("新文", (self.out / "c" / "papers" / "01.html").read_text(encoding="utf-8"))
        self.assertIn("2 篇", (self.out / "c" / "papers" / "index.html").read_text(encoding="utf-8"))
        home = (self.out / "index.html").read_text(encoding="utf-8")
        self.assertIn("0 門課　·　0 堂　·　2 篇文獻", home)
        self.assertIn('"k": "文獻"', home)

    def test_time_format(self):
        self.assertEqual(build.fmt_time(75), "01:15")
        self.assertEqual(build.fmt_time(3725), "1:02:05")


if __name__ == "__main__":
    unittest.main()
