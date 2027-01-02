#!/usr/bin/env python3
"""Build the breast teaching site from lecture2notes JSON (schema 2.x).

The repository holds only this generator and the course list. Lecture content
is read at build time from the course folders (a local/NAS path or its public
URL) and written to the output folder; it is never committed here.

    python build.py --source "\\\\jieyu-nas\\web\\courses\\Breast" --out "\\\\jieyu-nas\\web\\BreastTeach"
    python build.py --source https://example.host/courses/Breast --out dist
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TEACH_SUFFIX = ".teach.json"
DIFF_SUFFIX = ".diff.json"
SIDECARS = (TEACH_SUFFIX, DIFF_SUFFIX)     # written about a lecture; not lectures themselves


# ---------- sources ----------

class DirSource:
    """Course folders on a local or network path."""

    def __init__(self, base: str):
        self.base = Path(base)

    def stems(self, path: str) -> list[str]:
        folder = self.base / path
        if not folder.is_dir():
            return []
        return sorted(p.stem for p in folder.glob("*.json") if not p.name.endswith(SIDECARS))

    def read_json(self, path: str, stem: str):
        try:
            return json.loads((self.base / path / f"{stem}.json").read_text(encoding="utf-8-sig"))
        except (OSError, ValueError):
            return None

    def teach_stems(self, path: str) -> list[str]:
        """Stems of the teaching files in a folder: the chapters of a book, which has no lecture JSON."""
        folder = self.base / path
        if not folder.is_dir():
            return []
        return sorted(p.name[:-len(TEACH_SUFFIX)] for p in folder.glob("*" + TEACH_SUFFIX))

    def discover(self) -> list[dict]:
        """Every folder under the root that holds lecture JSON, for --list.
        A folder whose name starts with `_` (a backup copy) is left out, with all below it."""
        found: dict[str, dict] = {}
        for f in sorted(self.base.rglob("*.json")):
            if f.name.endswith(SIDECARS):
                continue
            if any(part.startswith("_") for part in f.parent.relative_to(self.base).parts):
                continue
            try:
                data = json.loads(f.read_text(encoding="utf-8-sig"))
            except (OSError, ValueError):
                continue
            if as_lecture(data) is None:
                continue
            rel = f.parent.relative_to(self.base).as_posix()
            row = found.setdefault(rel, {"path": rel, "lectures": 0, "players": 0})
            row["lectures"] += 1
            row["players"] += (f.parent / f"{f.stem}.viewer.html").is_file()
        for row in found.values():
            hub = self.base / row["path"] / "index.html"
            m = re.search(r"<title>([^<]+)", hub.read_text(encoding="utf-8", errors="replace")) if hub.is_file() else None
            row["title"] = html.unescape(m.group(1)).strip() if m else Path(row["path"]).name
        return list(found.values())

    def exists(self, path: str, name: str) -> bool:
        return (self.base / path / name).is_file()


class UrlSource:
    """Course folders served over HTTP. Lecture stems come from the l2n hub page."""

    def __init__(self, base: str):
        self.base = base.rstrip("/")

    def _url(self, path: str, name: str = "") -> str:
        return f"{self.base}/{urllib.parse.quote(path)}/{urllib.parse.quote(name)}"

    def _get(self, url: str, method: str = "GET"):
        req = urllib.request.Request(url, method=method, headers={"User-Agent": "breast-teach-build"})
        return urllib.request.urlopen(req, timeout=120)

    def stems(self, path: str) -> list[str]:
        try:
            page = self._get(self._url(path)).read().decode("utf-8", "replace")
        except (urllib.error.URLError, OSError):
            return []
        stems = re.findall(r'data-stem="([^"]+)"', page)
        if not stems:  # hub pages made before data-stem: take the player links
            stems = [urllib.parse.unquote(s) for s in re.findall(r'href="([^"/#?]+)\.viewer\.html"', page)]
        return sorted({html.unescape(s) for s in stems})

    def read_json(self, path: str, stem: str):
        try:
            return json.loads(self._get(self._url(path, f"{stem}.json")).read().decode("utf-8-sig"))
        except (urllib.error.URLError, OSError, ValueError):
            return None

    def teach_stems(self, path: str) -> list[str]:
        return []                               # a URL cannot be browsed: give the chapters with --teach

    def exists(self, path: str, name: str) -> bool:
        try:
            return self._get(self._url(path, name), "HEAD").status == 200
        except (urllib.error.URLError, OSError):
            return False


def open_source(base: str):
    return UrlSource(base) if re.match(r"https?://", base) else DirSource(base)


# ---------- model ----------

def as_lecture(data):
    """The lecture in a notes JSON, or None. Notes written before the current schema
    call the title `video_title` and carry no duration; both are filled in here."""
    segments = data.get("segments") if isinstance(data, dict) else None
    if not isinstance(segments, list):
        return None  # a status or summary file can carry a count under the same key
    segments = [s for s in segments if isinstance(s, dict)]
    if not segments:
        return None
    data = dict(data, segments=segments)
    if "title" not in data:
        if not data.get("video_title"):
            return None
        data = dict(data, title=data["video_title"])
    if not data.get("duration_sec"):
        ends = [s.get("end_sec") for s in segments]
        ends = [e for e in ends if isinstance(e, (int, float))]
        if ends:
            data = dict(data, duration_sec=max(ends))
    return data


def is_teach(data) -> bool:
    return isinstance(data, dict) and isinstance(data.get("sections"), list)


def is_diff(data) -> bool:
    against = data.get("against") if isinstance(data, dict) else None
    return (isinstance(against, dict) and bool(against.get("course")) and bool(against.get("stem"))
            and str(data.get("format", "")).startswith("diff-"))


def load_sidecar(source, teach_dir, path: str, stem: str, suffix: str, ok):
    """A file written about a lecture (`<stem>.teach.json`, `<stem>.diff.json`), from
    --teach (same folder layout as the course root) or next to the lecture JSON."""
    if teach_dir:
        local = Path(teach_dir) / path / f"{stem}{suffix}"
        if local.is_file():
            try:
                data = json.loads(local.read_text(encoding="utf-8-sig"))
            except ValueError:
                data = None
            return data if ok(data) else None
    data = source.read_json(path, stem + suffix[:-len(".json")])
    return data if ok(data) else None


def load_teach(source, teach_dir, path: str, stem: str):
    """The reader-first rewrite of a lecture, if one was written."""
    return load_sidecar(source, teach_dir, path, stem, TEACH_SUFFIX, is_teach)


def load_diff(source, teach_dir, path: str, stem: str):
    """The comparison with an earlier year's lecture on the same topic, if one was written."""
    return load_sidecar(source, teach_dir, path, stem, DIFF_SUFFIX, is_diff)


# Shelves of standalone pages (no lecture JSON): kind -> (unit of one page, badge on the home row, search label)
SHELVES = {"book": ("章", "書", "書章"), "papers": ("篇", "文", "文獻")}


def is_shelf(course: dict) -> bool:
    return course.get("kind") in SHELVES


def load_book(source, course: dict, teach_dir=None) -> dict:
    """A book or a set of papers has no lecture JSON: each `<stem>.teach.json` with a `title`
    is one page. Chapters run in file-name order; papers newest first (file names start with the year)."""
    stems = set(source.teach_stems(course["path"]))
    if teach_dir:
        folder = Path(teach_dir) / course["path"]
        stems |= {p.name[:-len(TEACH_SUFFIX)] for p in folder.glob("*" + TEACH_SUFFIX)} if folder.is_dir() else set()
    chapters = []
    for stem in sorted(stems, reverse=course["kind"] == "papers"):
        teach = load_teach(source, teach_dir, course["path"], stem)
        if not teach or not teach.get("title"):
            continue
        chapters.append({"stem": stem, "chapter": True, "teach": teach, "diff": None, "compare": [],
                         "data": {"title": str(teach["title"]), "segments": [], "duration_sec": 0},
                         "has": {"viewer.html": False, "pdf": False, "mp4": False}})
    return dict(course, lectures=chapters)


def load_course(source, course: dict, teach_dir=None) -> dict:
    if is_shelf(course):
        return load_book(source, course, teach_dir)
    lectures = []
    for stem in source.stems(course["path"]):
        data = as_lecture(source.read_json(course["path"], stem))
        if data is None:
            continue
        has = {ext: source.exists(course["path"], f"{stem}.{ext}") for ext in ("viewer.html", "pdf", "mp4")}
        lectures.append({"stem": stem, "data": data, "has": has,
                         "teach": load_teach(source, teach_dir, course["path"], stem),
                         "diff": load_diff(source, teach_dir, course["path"], stem), "compare": []})
    return dict(course, lectures=lectures)


def link_diffs(courses: list[dict]) -> list[str]:
    """Attach each comparison to both lectures it is about. Returns warnings for
    comparisons whose older lecture is not on the site."""
    by_id = {c["id"]: c for c in courses}
    warnings = []
    for c in courses:
        for i, lec in enumerate(c["lectures"], 1):
            diff = lec.get("diff")
            if not diff:
                continue
            old_course = by_id.get(diff["against"]["course"])
            found = next(((j, l) for j, l in enumerate((old_course or {}).get("lectures", []), 1)
                          if l["stem"] == diff["against"]["stem"]), None)
            if not found or found[1] is lec:
                warnings.append(f'{c["id"]}/{lec["stem"]}: comparison target '
                                f'{diff["against"]["course"]}/{diff["against"]["stem"]} not found')
                continue
            j, old = found
            pair = {"diff": diff, "new": (c, lec, i), "old": (old_course, old, j)}
            lec["compare"].append(pair)
            old["compare"].append(pair)
    return warnings


def fmt_time(sec) -> str:
    sec = max(0, int(sec or 0))
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def minutes(sec) -> int:
    return round((sec or 0) / 60)


def bullet_text(b) -> tuple[str, object]:
    if isinstance(b, dict):
        return b.get("text", ""), b.get("t")
    return str(b), None


# ---------- rendering ----------

E = html.escape


def media_url(media_base: str, path: str, name: str) -> str:
    return f"{media_base.rstrip('/')}/{urllib.parse.quote(path)}/{urllib.parse.quote(name)}"


def play_link(lec: dict, course: dict, media_base: str, sec=None, label: str | None = None) -> str:
    """Link into the player page at a given second; fall back to the raw video."""
    stem, has = lec["stem"], lec["has"]
    if has["viewer.html"]:
        url = media_url(media_base, course["path"], f"{stem}.viewer.html")
    elif has["mp4"]:
        url = media_url(media_base, course["path"], f"{stem}.mp4")
    else:
        return ""
    if sec is not None:
        url += f"#t={int(sec)}"
        label = label or f"▶ {fmt_time(sec)}"
    return f'<a class="play" href="{E(url)}">{E(label or "▶")}</a>'


def rich(text: str) -> str:
    """Escape, then allow **bold** — the only inline markup teach files use."""
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", E(str(text)))


def page(title: str, body: str, root: str, site_title: str, script: str = "") -> str:
    tail = f'<script src="{root}{script}"></script>' if script else ""
    return f"""<!DOCTYPE html>
<html lang="zh-Hant-TW"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>{E(title)}</title><link rel="stylesheet" href="{root}site.css"></head>
<body><header class="top"><a class="brand" href="{root}index.html">{E(site_title)}</a></header>
<main>{body}</main>
<footer>課程與書籍內容版權屬各講者、作者與主辦單位。本站筆記由 AI 整理，可能有誤，請以原始課程與原書為準。</footer>
{tail}</body></html>
"""


def lecture_file(index: int) -> str:
    return f"{index:02d}.html"


def figure(course: dict, mb: str, frame: str | None, caption: str = "") -> str:
    if not frame:
        return ""
    src = media_url(mb, course["path"], frame)
    cap = f"<figcaption>{rich(caption)}</figcaption>" if caption else ""
    return f'<figure><a href="{E(src)}"><img src="{E(src)}" loading="lazy" alt="{E(caption or "投影片")}"></a>{cap}</figure>'


def render_block(block: dict) -> str:
    kind = block.get("type")
    if kind == "p":
        return f"<p>{rich(block.get('text', ''))}</p>"
    if kind in ("list", "steps"):
        tag = "ol" if kind == "steps" else "ul"
        return f"<{tag}>" + "".join(f"<li>{rich(i)}</li>" for i in block.get("items", [])) + f"</{tag}>"
    if kind == "table":
        head = "".join(f"<th>{rich(c)}</th>" for c in block.get("head", []))
        rows = "".join("<tr>" + "".join(f"<td>{rich(c)}</td>" for c in row) + "</tr>" for row in block.get("rows", []))
        note = f'<p class="tnote">{rich(block["note"])}</p>' if block.get("note") else ""
        return f'<div class="tw"><table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>{note}'
    if kind == "callout":
        label = {"pitfall": "容易錯", "tip": "記法", "note": "注意"}.get(block.get("kind"), "注意")
        return f'<aside class="co {E(block.get("kind", "note"))}"><strong>{label}</strong>{rich(block.get("text", ""))}</aside>'
    return ""


def where(lec: dict, course: dict, mb: str, item: dict) -> str:
    """Where an item comes from: a timecode into the lecture, and/or a place in the book (`ref`)."""
    link = play_link(lec, course, mb, item["t"]) if item.get("t") is not None else ""
    ref = f'<span class="pg">{E(str(item["ref"]))}</span>' if item.get("ref") else ""
    return link + ref


def quiz_items(lec: dict) -> list[dict]:
    """Questions for the practice tab: the teach file's own, else one per segment."""
    teach = lec.get("teach") or {}
    if teach.get("quiz"):
        return [{"q": q.get("q", ""), "a": q.get("a", ""), "t": q.get("t"), "ref": q.get("ref")} for q in teach["quiz"]]
    return [{"q": s["question"].get("q", ""), "a": s["question"].get("a", ""), "t": s["question"].get("answer_sec"),
             "seg": s["index"]} for s in lec["data"].get("segments", []) if s.get("question")]


def render_teach(course: dict, lec: dict, cfg: dict) -> str:
    t, mb = lec["teach"], cfg["media_base"]
    out = []
    hook = t.get("hook")
    if hook:
        out.append('<section class="card ask"><h2>先想一題</h2>'
                   f'<p>{rich(hook.get("q", ""))}</p><details><summary>看答案</summary>'
                   f'<p>{rich(hook.get("a", ""))} {where(lec, course, mb, hook)}</p>'
                   '</details></section>')
    if t.get("one_liner"):
        out.append(f'<p class="one">{rich(t["one_liner"])}</p>')
    secs = t.get("sections", [])
    out.append('<ol class="toc">' + "".join(f'<li><a href="#t{i}">{rich(s.get("title", ""))}</a></li>'
                                           for i, s in enumerate(secs, 1)) + "</ol>")
    for i, s in enumerate(secs, 1):
        part = [f'<section class="seg" id="t{i}"><h3>{i}｜{rich(s.get("title", ""))} {where(lec, course, mb, s)}</h3>']
        if s.get("lead"):
            part.append(f'<p class="lead">{rich(s["lead"])}</p>')
        part.extend(render_block(b) for b in s.get("blocks", []))
        part.append(figure(course, mb, s.get("frame"), s.get("caption", "")))
        part.append("</section>")
        out.append("".join(part))
    if t.get("source_note"):
        out.append(f'<p class="note">{rich(t["source_note"])}</p>')
    return "".join(out)


def diff_item(text: str, refs: list[tuple], cfg: dict) -> str:
    """One comparison line; refs are (course, lecture, seconds, page) it points back to."""
    links = []
    for course, lec, sec, pg in refs:
        if sec is not None:
            links.append(play_link(lec, course, cfg["media_base"], sec, f'▶ {course["year"]} {fmt_time(sec)}'))
        if pg:
            links.append(f'<span class="pg">{course["year"]} 講義 {E(str(pg))}</span>')
    return f'{rich(text)} <span class="refs">{" ".join(x for x in links if x)}</span>'


def render_diff(pair: dict, here: dict, cfg: dict) -> str:
    """The same comparison is shown on both lectures' pages; `here` is the course being rendered."""
    diff = pair["diff"]
    (nc, nl, ni), (oc, ol, oi) = pair["new"], pair["old"]
    other_c, other_l, other_i = (oc, ol, oi) if here is nc else (nc, nl, ni)
    ny, oy = nc["year"], oc["year"]
    groups = [("added", f"只有 {ny} 有講"), ("removed", f"只有 {oy} 有講"),
              ("changed", "兩年說法不同"), ("same", "兩年一致"), ("issues", "來源本身的問題")]
    count = {k: len(diff.get(k) or []) for k, _ in groups}
    out = [f'<p class="note">和 <a href="../{E(other_c["id"])}/{lecture_file(other_i)}#tab-diff">'
           f'{other_c["year"]}　{E(other_l["data"]["title"])}</a> 比較。兩堂課的講者與重點可能不同；'
           '「只有某一年有講」不代表是新知或已過時。</p>',
           '<p class="diffcount">' + "　·　".join(
               f'<a href="#diff-{k}">{E(label)} <strong>{count[k]}</strong></a>' for k, label in groups if count[k]) + "</p>"]
    if diff.get("summary"):
        out.append(f'<p class="one">{rich(diff["summary"])}</p>')
    sp = diff.get("speakers") or {}
    if sp.get("new") or sp.get("old"):
        out.append("<ul>" + "".join(f"<li><strong>{y}</strong>　{rich(sp[k])}</li>"
                                    for k, y in (("new", ny), ("old", oy)) if sp.get(k)) + "</ul>")

    for k, label in groups:
        items = diff.get(k) or []
        if not items:
            continue
        mark = "⚠ " if k == "issues" else ""
        out.append(f'<section class="seg diff-{k}" id="diff-{k}"><h3>{mark}{E(label)}（{len(items)}）</h3>')
        last_topic, open_list = object(), False
        for it in items:
            if it.get("topic") != last_topic:          # items on one theme sit under one small heading
                last_topic = it.get("topic")
                out.append(("</ul>" if open_list else "") + (f'<h4 class="topic">{E(last_topic)}</h4>' if last_topic else "")
                           + '<ul class="difflist">')
                open_list = True
            if k == "changed":
                body = (f'<div class="side"><span class="yr">{oy}</span>{diff_item(it.get("old", ""), [(oc, ol, it.get("old_t"), it.get("old_page"))], cfg)}</div>'
                        f'<div class="side"><span class="yr">{ny}</span>{diff_item(it.get("new", ""), [(nc, nl, it.get("t"), it.get("page"))], cfg)}</div>')
                if it.get("note"):
                    body += f'<p class="tnote">{rich(it["note"])}</p>'
            elif k == "same":
                body = diff_item(it.get("text", ""), [(oc, ol, it.get("old_t"), it.get("old_page")),
                                                      (nc, nl, it.get("t"), it.get("page"))], cfg)
            else:
                use_old = k == "removed" or (k == "issues" and it.get("which") == "old")
                c, l = (oc, ol) if use_old else (nc, nl)
                lead = f'<span class="yr">{c["year"]}</span>' if k == "issues" else ""
                body = lead + diff_item(it.get("text", ""), [(c, l, it.get("t"), it.get("page"))], cfg)
            out.append(f"<li>{body}</li>")
        out.append("</ul></section>")
    if diff.get("source_note"):
        out.append(f'<p class="note">{rich(diff["source_note"])}</p>')
    return "".join(out)


def render_quick(lec: dict) -> str:
    teach = lec.get("teach") or {}
    lines = teach.get("quick") or lec["data"].get("takeaways_zh", [])
    if not lines:
        return '<p class="note">這堂課還沒有速讀重點。</p>'
    return '<ul class="take">' + "".join(f"<li>{rich(x)}</li>" for x in lines) + "</ul>"


def render_quiz(course: dict, lec: dict, cfg: dict) -> str:
    items = quiz_items(lec)
    if not items:
        return '<p class="note">這堂課還沒有題目。</p>'
    out = [f'<p class="progress" data-total="{len(items)}">共 {len(items)} 題。先自己答，再看答案，然後標記會不會。</p>']
    for n, q in enumerate(items, 1):
        out.append(f'<div class="qcard" data-q="{n}"><p class="qq"><span class="no">{n}</span>{rich(q["q"])}</p>'
                   f'<details><summary>看答案</summary><p>{rich(q["a"])} {where(lec, course, cfg["media_base"], q)}</p>'
                   '<p class="mark"><button type="button" data-mark="ok">會了</button>'
                   '<button type="button" data-mark="again">再看一次</button></p></details></div>')
    return "".join(out)


def render_outline(course: dict, lec: dict, cfg: dict) -> str:
    d, mb = lec["data"], cfg["media_base"]
    segs = d.get("segments", [])
    out = []
    if d.get("overall_summary_zh"):
        out.append(f'<p>{E(d["overall_summary_zh"])}</p>')
    out.append('<ol class="toc">' + "".join(
        f'<li><a href="#s{s["index"]}">{E(s["title"])}</a> <span class="t">{fmt_time(s.get("start_sec"))}</span></li>'
        for s in segs) + "</ol>")
    for s in segs:
        part = [f'<section class="seg" id="s{s["index"]}"><h3>{s["index"]}｜{E(s["title"])} '
                f'{play_link(lec, course, mb, s.get("start_sec"))}</h3>']
        if s.get("summary_zh"):
            part.append(f'<p>{E(s["summary_zh"])}</p>')
        part.append(figure(course, mb, s.get("frame")))
        bullets = [bullet_text(b) for b in s.get("bullets_zh", [])]
        if bullets:
            part.append("<ul>" + "".join(
                f"<li>{E(text)} {play_link(lec, course, mb, t) if t is not None else ''}</li>" for text, t in bullets) + "</ul>")
        part.append("</section>")
        out.append("".join(part))
    cross = [q.get("text", "") if isinstance(q, dict) else str(q) for q in d.get("questions_zh", [])]
    if cross:
        out.append('<section><h3>跨段思考題</h3><ul>' + "".join(f"<li>{E(x)}</li>" for x in cross) + "</ul></section>")
    unverified = len(d.get("unverified_terms", []))
    note = "題綱由 AI 依字幕與講義文字整理。"
    if unverified:
        note += f"有 {unverified} 個名詞未能確認拼寫。"
    out.append(f'<p class="note">{note}</p>')
    return "".join(out)


def chapter_stat(lec: dict) -> str:
    teach = lec["teach"]
    return f'{len(teach.get("sections", []))} 節　·　{len(teach.get("quiz") or [])} 題'


def render_lecture(course: dict, lec: dict, index: int, cfg: dict) -> str:
    d, mb = lec["data"], cfg["media_base"]
    out = [f'<nav class="crumbs"><a href="../../index.html">首頁</a> ／ <a href="index.html">{E(course["title"])}</a></nav>',
           f'<h1>{E(d["title"])}</h1>']
    if lec.get("chapter"):                   # a book chapter: no video, so no play button and no outline
        out.append(f'<p class="stat">{chapter_stat(lec)}</p>')
        if lec["teach"].get("source"):
            out.append(f'<p class="note src">出處：{E(str(lec["teach"]["source"]))}</p>')
    else:
        out.append(f'<p class="stat">{minutes(d.get("duration_sec"))} 分　·　{len(d.get("segments", []))} 段</p>')
        actions = []
        watch = play_link(lec, course, mb, label="播放原始課程")
        actions.append(watch.replace('class="play"', 'class="btn primary"') if watch
                       else '<span class="btn off">播放頁尚未生成</span>')
        if lec["has"]["pdf"]:
            actions.append(f'<a class="btn" href="{E(media_url(mb, course["path"], lec["stem"] + ".pdf"))}">講義 PDF</a>')
        out.append(f'<p class="actions">{"".join(actions)}</p>')

    tabs = []
    if lec.get("teach"):
        tabs.append(("teach", "教學版", render_teach(course, lec, cfg)))
    tabs.append(("quick", "速讀", render_quick(lec)))
    if quiz_items(lec):                      # older notes carry no questions: no empty tab
        tabs.append(("quiz", "練題", render_quiz(course, lec, cfg)))
    if lec.get("compare"):
        tabs.append(("diff", "跨年比較", "<hr>".join(render_diff(pair, course, cfg) for pair in lec["compare"])))
    if not lec.get("chapter"):
        tabs.append(("outline", "課程題綱", render_outline(course, lec, cfg)))
    if not lec.get("teach"):
        tabs.insert(0, tabs.pop())           # no rewrite yet: the lecture outline leads
    out.append('<div class="tabs" role="tablist">' + "".join(
        f'<button type="button" role="tab" data-tab="{k}">{E(label)}</button>' for k, label, _ in tabs) + "</div>")
    for k, label, body in tabs:
        out.append(f'<section class="panel" id="tab-{k}" data-panel="{k}"><h2>{E(label)}</h2>{body}</section>')
    key = f'{course["id"]}/{lecture_file(index)}'
    return page(d["title"], f'<div data-lecture="{E(key)}">{"".join(out)}</div>', "../../", cfg["site_title"], "lecture.js")


def course_stat(course: dict) -> str:
    lecs = course["lectures"]
    if is_shelf(course):
        return f'{len(lecs)} {SHELVES[course["kind"]][0]}'
    return f'{len(lecs)} 堂　·　共 {sum(minutes(l["data"].get("duration_sec")) for l in lecs)} 分'


def render_course(course: dict, cfg: dict) -> str:
    lecs = course["lectures"]
    out = ['<nav class="crumbs"><a href="../../index.html">首頁</a></nav>',
           f'<p class="kicker">{E(course["series"])}　{course.get("year") or ""}</p><h1>{E(course["title"])}</h1>',
           f'<p class="stat">{course_stat(course)}</p>']
    if course.get("about"):
        out.append(f'<p class="note">{E(course["about"])}</p>')
    if not lecs:
        out.append('<p class="note">這門課還沒有筆記資料。</p>')
    for i, lec in enumerate(lecs, 1):
        d = lec["data"]
        if lec.get("chapter"):
            out.append(f'<a class="lec plain" href="{lecture_file(i)}"><span>'
                       f'<strong>{E(d["title"])}</strong>'
                       f'<span class="sum">{E(lec["teach"].get("one_liner", "").replace("**", ""))}</span>'
                       f'<span class="stat">{chapter_stat(lec)}</span></span></a>')
            continue
        segs = d.get("segments", [])
        frame = next((f for s in segs for f in [s.get("frame"), *(s.get("frames") or [])] if f), None)
        thumb = f'<img src="{E(media_url(cfg["media_base"], course["path"], frame))}" loading="lazy" alt="">' if frame else ""
        hook = ((lec.get("teach") or {}).get("hook") or {}).get("q") or next(
            (s["question"].get("q", "") for s in segs if s.get("question")), "")
        tags = ('<span class="tag">教學版</span>' if lec.get("teach") else "") + (
            '<span class="tag">跨年比較</span>' if lec.get("compare") else "") + (
            "" if lec["has"]["viewer.html"] else '<span class="tag off">播放頁尚未生成</span>')
        out.append(f'<a class="lec" href="{lecture_file(i)}">{thumb}<span>'
                   f'<strong>{i:02d}　{E(d["title"])}</strong>'
                   f'<span class="sum">{E(hook)}</span>'
                   f'<span class="stat">{minutes(d.get("duration_sec"))} 分　·　{len(segs)} 段 {tags}</span></span></a>')
    return page(course["title"], "".join(out), "../../", cfg["site_title"])


def search_index(courses: list[dict]) -> list[dict]:
    rows = []
    for c in courses:
        for i, lec in enumerate(c["lectures"], 1):
            d, href = lec["data"], f'c/{c["id"]}/{lecture_file(i)}'
            if lec.get("chapter"):
                teach, plain = lec["teach"], lambda x: str(x).replace("**", "")
                rows.append({"h": href, "l": d["title"], "k": SHELVES[c["kind"]][2], "x": d["title"]})
                rows += [{"h": f"{href}#t{n}", "l": d["title"], "k": "小節", "x": plain(s.get("title", ""))}
                         for n, s in enumerate(teach.get("sections", []), 1)]
                rows += [{"h": f"{href}#tab-quick", "l": d["title"], "k": "重點", "x": plain(x)} for x in teach.get("quick") or []]
                rows += [{"h": f"{href}#tab-quiz", "l": d["title"], "k": "自測", "x": plain(q.get("q", ""))}
                         for q in teach.get("quiz") or []]
                continue
            rows.append({"h": href, "l": d["title"], "k": "課程", "x": d["title"]})
            for s in d.get("segments", []):
                rows.append({"h": f'{href}#s{s["index"]}', "l": d["title"], "k": "段落", "x": s.get("title", "")})
                if s.get("question"):
                    rows.append({"h": f'{href}#s{s["index"]}', "l": d["title"], "k": "自測", "x": s["question"].get("q", "")})
            for t in d.get("takeaways_zh", []):
                rows.append({"h": href, "l": d["title"], "k": "重點", "x": t})
    return rows


def render_home(courses: list[dict], cfg: dict) -> str:
    books = [c for c in courses if c.get("kind") == "book"]
    papers = [c for c in courses if c.get("kind") == "papers"]
    taught = [c for c in courses if not is_shelf(c)]
    stat = f'{len(taught)} 門課　·　{sum(len(c["lectures"]) for c in taught)} 堂'
    if books:
        stat += f'　·　{len(books)} 本書　·　{sum(len(c["lectures"]) for c in books)} 章'
    if papers:
        stat += f'　·　{sum(len(c["lectures"]) for c in papers)} 篇文獻'
    out = [f'<h1>{E(cfg["site_title"])}</h1><p class="lede">{E(cfg.get("site_tagline", ""))}</p>',
           f'<p class="stat">{stat}</p>',
           '<input id="q" type="search" placeholder="搜尋課程、段落題綱、重點、自測題" autocomplete="off"><div id="results"></div>',
           '<section id="review" hidden><h2>待複習</h2><p class="note">你在練題時標記「再看一次」的題目。</p><div id="review-list"></div></section>']
    series: dict[str, list[dict]] = {}
    for c in courses:
        series.setdefault(c["series"], []).append(c)
    for name, items in series.items():
        out.append(f'<section><h2>{E(name)}</h2>')
        for c in sorted(items, key=lambda c: -(c.get("year") or 0)):   # newest year first; courses.json order within a year
            out.append(f'<a class="row" href="c/{E(c["id"])}/index.html"><span class="no">{c.get("year") or SHELVES.get(c.get("kind"), ("", ""))[1]}</span><span>'
                       f'<strong>{E(c["title"])}</strong><br><span class="stat">{course_stat(c)}</span></span></a>')
        out.append("</section>")
    data = json.dumps(search_index(courses), ensure_ascii=False).replace("</", "<\\/")
    out.append(f'<script id="idx" type="application/json">{data}</script><script src="search.js"></script>')
    return page(cfg["site_title"], "".join(out), "", cfg["site_title"])


# ---------- build ----------

def build(cfg: dict, source, out_dir: Path, teach_dir=None) -> dict:
    loaded = [load_course(source, c, teach_dir) for c in cfg["courses"]]
    courses = [c for c in loaded if c["lectures"] or not is_shelf(c)]   # an empty shelf stays off the site
    for warning in link_diffs(courses):
        print("warning:", warning, file=sys.stderr)
    out_dir.mkdir(parents=True, exist_ok=True)
    for name in ("site.css", "search.js", "lecture.js"):
        (out_dir / name).write_text((ROOT / "assets" / name).read_text(encoding="utf-8"), encoding="utf-8")
    (out_dir / "index.html").write_text(render_home(courses, cfg), encoding="utf-8")
    for c in courses:
        folder = out_dir / "c" / c["id"]
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "index.html").write_text(render_course(c, cfg), encoding="utf-8")
        for i, lec in enumerate(c["lectures"], 1):
            (folder / lecture_file(i)).write_text(render_lecture(c, lec, i, cfg), encoding="utf-8")
    return {c["id"]: len(c["lectures"]) for c in loaded}


def list_courses(cfg: dict, source) -> int:
    """Print every folder that holds lecture JSON, and a courses.json entry for each one not yet listed."""
    if not hasattr(source, "discover"):
        print("--list needs a folder path as --source (a URL cannot be browsed).")
        return 2
    known = {c["path"] for c in cfg["courses"]}
    new = []
    for row in source.discover():
        state = "已登記" if row["path"] in known else "未登記"
        print(f'{state}  {row["path"]}  {row["lectures"]} 堂，播放頁 {row["players"]}/{row["lectures"]}  {row["title"]}')
        if row["path"] not in known:
            year = re.search(r"(19|20)\d\d", row["path"])
            new.append({"id": re.sub(r"[^a-z0-9]+", "-", row["path"].lower()).strip("-"),
                        "series": "", "year": int(year.group(0)) if year else 0,
                        "title": row["title"], "path": row["path"]})
    if new:
        print("\n把下面各筆填上 series 後，加進 courses.json 的 courses：")
        print(json.dumps(new, ensure_ascii=False, indent=2))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--source", required=True, help="course root: a folder path or an http(s) URL")
    ap.add_argument("--out", help="output folder for the built site")
    ap.add_argument("--config", default=str(ROOT / "courses.json"))
    ap.add_argument("--teach", help="folder of <path>/<stem>.teach.json rewrites (default: next to the lecture JSON)")
    ap.add_argument("--media-base", help="override media_base from the config (URL root of the course folders)")
    ap.add_argument("--list", action="store_true", help="list course folders under --source and exit")
    args = ap.parse_args(argv)
    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    source = open_source(args.source)
    if args.list:
        return list_courses(cfg, source)
    if not args.out:
        ap.error("--out is required unless --list is given")
    if args.media_base:
        cfg["media_base"] = args.media_base
    counts = build(cfg, source, Path(args.out), args.teach)
    books = {c["id"] for c in cfg["courses"] if is_shelf(c)}
    for cid, n in counts.items():
        if cid in books:
            print(f"{cid}: {n} pages" + ("" if n else "  (no teaching files found; left off the site)"))
        else:
            print(f"{cid}: {n} lectures" + ("" if n else "  (no lecture JSON found)"))
    return 0 if any(counts.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
