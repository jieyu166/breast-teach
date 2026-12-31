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


# ---------- sources ----------

class DirSource:
    """Course folders on a local or network path."""

    def __init__(self, base: str):
        self.base = Path(base)

    def stems(self, path: str) -> list[str]:
        folder = self.base / path
        if not folder.is_dir():
            return []
        return sorted(p.stem for p in folder.glob("*.json"))

    def read_json(self, path: str, stem: str):
        try:
            return json.loads((self.base / path / f"{stem}.json").read_text(encoding="utf-8-sig"))
        except (OSError, ValueError):
            return None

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
        return sorted({html.unescape(s) for s in re.findall(r'data-stem="([^"]+)"', page)})

    def read_json(self, path: str, stem: str):
        try:
            return json.loads(self._get(self._url(path, f"{stem}.json")).read().decode("utf-8-sig"))
        except (urllib.error.URLError, OSError, ValueError):
            return None

    def exists(self, path: str, name: str) -> bool:
        try:
            return self._get(self._url(path, name), "HEAD").status == 200
        except (urllib.error.URLError, OSError):
            return False


def open_source(base: str):
    return UrlSource(base) if re.match(r"https?://", base) else DirSource(base)


# ---------- model ----------

def is_lecture(data) -> bool:
    return isinstance(data, dict) and bool(data.get("segments")) and "title" in data


def load_course(source, course: dict) -> dict:
    lectures = []
    for stem in source.stems(course["path"]):
        data = source.read_json(course["path"], stem)
        if not is_lecture(data):
            continue
        has = {ext: source.exists(course["path"], f"{stem}.{ext}") for ext in ("viewer.html", "pdf", "mp4")}
        lectures.append({"stem": stem, "data": data, "has": has})
    return dict(course, lectures=lectures)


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


def page(title: str, body: str, root: str, site_title: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="zh-Hant-TW"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>{E(title)}</title><link rel="stylesheet" href="{root}site.css"></head>
<body><header class="top"><a class="brand" href="{root}index.html">{E(site_title)}</a></header>
<main>{body}</main>
<footer>課程內容版權屬各講者與主辦單位。本站筆記由 AI 依字幕與講義整理，可能有誤，請以原始課程為準。</footer>
</body></html>
"""


def lecture_file(index: int) -> str:
    return f"{index:02d}.html"


def render_lecture(course: dict, lec: dict, index: int, cfg: dict) -> str:
    d, mb = lec["data"], cfg["media_base"]
    segs = d.get("segments", [])
    out = [f'<nav class="crumbs"><a href="../../index.html">首頁</a> ／ <a href="index.html">{E(course["title"])}</a></nav>',
           f'<h1>{E(d["title"])}</h1>',
           f'<p class="stat">{minutes(d.get("duration_sec"))} 分　·　{len(segs)} 段</p>']
    actions = []
    watch = play_link(lec, course, mb, label="播放原始課程")
    if watch:
        actions.append(watch.replace('class="play"', 'class="btn primary"'))
    else:
        actions.append('<span class="btn off">播放頁尚未生成</span>')
    if lec["has"]["pdf"]:
        actions.append(f'<a class="btn" href="{E(media_url(mb, course["path"], lec["stem"] + ".pdf"))}">講義 PDF</a>')
    out.append(f'<p class="actions">{"".join(actions)}</p>')

    first_q = next((s.get("question") for s in segs if s.get("question")), None)
    if first_q:
        out.append('<section class="card ask"><h2>先想一題</h2>'
                   f'<p>{E(first_q.get("q", ""))}</p><details><summary>看答案</summary>'
                   f'<p>{E(first_q.get("a", ""))} {play_link(lec, course, mb, first_q.get("answer_sec"))}</p></details></section>')

    if d.get("takeaways_zh"):
        items = "".join(f"<li>{E(t)}</li>" for t in d["takeaways_zh"])
        out.append(f'<section><h2>重點速讀</h2><ul class="take">{items}</ul></section>')
    if d.get("overall_summary_zh"):
        out.append(f'<section><h2>全片摘要</h2><p>{E(d["overall_summary_zh"])}</p></section>')

    toc = "".join(f'<li><a href="#s{s["index"]}">{E(s["title"])}</a> <span class="t">{fmt_time(s.get("start_sec"))}</span></li>'
                  for s in segs)
    out.append(f'<section><h2>段落題綱</h2><ol class="toc">{toc}</ol></section>')

    for s in segs:
        part = [f'<section class="seg" id="s{s["index"]}"><h3>{s["index"]}｜{E(s["title"])} '
                f'{play_link(lec, course, mb, s.get("start_sec"))}</h3>']
        if s.get("summary_zh"):
            part.append(f'<p>{E(s["summary_zh"])}</p>')
        bullets = [bullet_text(b) for b in s.get("bullets_zh", [])]
        if bullets:
            part.append("<ul>" + "".join(
                f"<li>{E(text)} {play_link(lec, course, mb, t) if t is not None else ''}</li>" for text, t in bullets) + "</ul>")
        q = s.get("question")
        if q:
            part.append(f'<details class="q"><summary>自測：{E(q.get("q", ""))}</summary>'
                        f'<p>{E(q.get("a", ""))} {play_link(lec, course, mb, q.get("answer_sec"))}</p></details>')
        part.append("</section>")
        out.append("".join(part))

    cross = [q.get("text", "") if isinstance(q, dict) else str(q) for q in d.get("questions_zh", [])]
    if cross:
        out.append('<section><h2>跨段思考題</h2><ul>' + "".join(f"<li>{E(t)}</li>" for t in cross) + "</ul></section>")

    unverified = len(d.get("unverified_terms", []))
    note = "本頁由 AI 依字幕與講義文字整理。"
    if unverified:
        note += f"有 {unverified} 個名詞未能確認拼寫。"
    out.append(f'<p class="note">{note}</p>')
    return page(d["title"], "".join(out), "../../", cfg["site_title"])


def render_course(course: dict, cfg: dict) -> str:
    lecs = course["lectures"]
    total = sum(minutes(l["data"].get("duration_sec")) for l in lecs)
    out = ['<nav class="crumbs"><a href="../../index.html">首頁</a></nav>',
           f'<p class="kicker">{E(course["series"])}　{course["year"]}</p><h1>{E(course["title"])}</h1>',
           f'<p class="stat">{len(lecs)} 堂　·　共 {total} 分</p>']
    if not lecs:
        out.append('<p class="note">這門課還沒有筆記資料。</p>')
    for i, lec in enumerate(lecs, 1):
        d = lec["data"]
        out.append(f'<a class="row" href="{lecture_file(i)}"><span class="no">{i:02d}</span><span>'
                   f'<strong>{E(d["title"])}</strong><br><span class="sum">{E((d.get("overall_summary_zh") or "")[:120])}…</span><br>'
                   f'<span class="stat">{minutes(d.get("duration_sec"))} 分　·　{len(d.get("segments", []))} 段'
                   f'{"" if lec["has"]["viewer.html"] else "　·　播放頁尚未生成"}</span></span></a>')
    return page(course["title"], "".join(out), "../../", cfg["site_title"])


def search_index(courses: list[dict]) -> list[dict]:
    rows = []
    for c in courses:
        for i, lec in enumerate(c["lectures"], 1):
            d, href = lec["data"], f'c/{c["id"]}/{lecture_file(i)}'
            rows.append({"h": href, "l": d["title"], "k": "課程", "x": d["title"]})
            for s in d.get("segments", []):
                rows.append({"h": f'{href}#s{s["index"]}', "l": d["title"], "k": "段落", "x": s.get("title", "")})
                if s.get("question"):
                    rows.append({"h": f'{href}#s{s["index"]}', "l": d["title"], "k": "自測", "x": s["question"].get("q", "")})
            for t in d.get("takeaways_zh", []):
                rows.append({"h": href, "l": d["title"], "k": "重點", "x": t})
    return rows


def render_home(courses: list[dict], cfg: dict) -> str:
    n_lec = sum(len(c["lectures"]) for c in courses)
    out = [f'<h1>{E(cfg["site_title"])}</h1><p class="lede">{E(cfg.get("site_tagline", ""))}</p>',
           f'<p class="stat">{len(courses)} 門課　·　{n_lec} 堂</p>',
           '<input id="q" type="search" placeholder="搜尋課程、段落題綱、重點、自測題" autocomplete="off"><div id="results"></div>']
    series: dict[str, list[dict]] = {}
    for c in courses:
        series.setdefault(c["series"], []).append(c)
    for name, items in series.items():
        out.append(f'<section><h2>{E(name)}</h2>')
        for c in sorted(items, key=lambda c: (-c["year"], c["title"])):
            mins = sum(minutes(l["data"].get("duration_sec")) for l in c["lectures"])
            out.append(f'<a class="row" href="c/{E(c["id"])}/index.html"><span class="no">{c["year"]}</span><span>'
                       f'<strong>{E(c["title"])}</strong><br><span class="stat">{len(c["lectures"])} 堂　·　共 {mins} 分</span></span></a>')
        out.append("</section>")
    data = json.dumps(search_index(courses), ensure_ascii=False).replace("</", "<\\/")
    out.append(f'<script id="idx" type="application/json">{data}</script><script src="search.js"></script>')
    return page(cfg["site_title"], "".join(out), "", cfg["site_title"])


# ---------- build ----------

def build(cfg: dict, source, out_dir: Path) -> dict:
    courses = [load_course(source, c) for c in cfg["courses"]]
    out_dir.mkdir(parents=True, exist_ok=True)
    for name in ("site.css", "search.js"):
        (out_dir / name).write_text((ROOT / "assets" / name).read_text(encoding="utf-8"), encoding="utf-8")
    (out_dir / "index.html").write_text(render_home(courses, cfg), encoding="utf-8")
    for c in courses:
        folder = out_dir / "c" / c["id"]
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "index.html").write_text(render_course(c, cfg), encoding="utf-8")
        for i, lec in enumerate(c["lectures"], 1):
            (folder / lecture_file(i)).write_text(render_lecture(c, lec, i, cfg), encoding="utf-8")
    return {c["id"]: len(c["lectures"]) for c in courses}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--source", required=True, help="course root: a folder path or an http(s) URL")
    ap.add_argument("--out", required=True, help="output folder for the built site")
    ap.add_argument("--config", default=str(ROOT / "courses.json"))
    args = ap.parse_args(argv)
    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    counts = build(cfg, open_source(args.source), Path(args.out))
    for cid, n in counts.items():
        print(f"{cid}: {n} lectures" + ("" if n else "  (no lecture JSON found)"))
    return 0 if any(counts.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
