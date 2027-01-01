#!/usr/bin/env python3
"""Check a <stem>.teach.json or <stem>.diff.json file's structure, and its times and frames
against the lecture JSON.

    python check_teach.py lecture.teach.json --lecture lecture.json
    python check_teach.py lecture.diff.json --lecture lecture.json --against older-lecture.json
    python check_teach.py chapter.teach.json --chapter        (a book chapter: no lecture behind it)

This only checks form. Whether the content is faithful to the source needs a reader.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

BLOCKS = {"p": ("text",), "list": ("items",), "steps": ("items",), "table": ("head", "rows"), "callout": ("text",)}
CALLOUTS = {"pitfall", "note", "tip"}


def texts(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for v in value:
            yield from texts(v)
    elif isinstance(value, dict):
        for v in value.values():
            yield from texts(v)


def check(teach: dict, lecture: dict | None = None, chapter: bool = False) -> list[str]:
    """`chapter`: the file stands alone as one chapter of a book, with no lecture JSON behind it."""
    err: list[str] = []
    duration = (lecture or {}).get("duration_sec")
    frames = {f for s in (lecture or {}).get("segments", []) for f in [s.get("frame"), *(s.get("frames") or [])] if f}

    def time_ok(where: str, t) -> None:
        if t is None:
            return
        if not isinstance(t, (int, float)) or t < 0:
            err.append(f"{where}: t must be a non-negative number")
        elif duration and t > duration:
            err.append(f"{where}: t={t} is past the end of the lecture ({duration}s)")

    for key in ("hook", "one_liner", "quick", "sections", "quiz", "source_note") + (("title", "source") if chapter else ()):
        if not teach.get(key):
            err.append(f"missing {key}")

    def place_ok(where: str, item: dict) -> None:
        if "ref" in item and not (isinstance(item["ref"], str) and item["ref"].strip()):
            err.append(f"{where}: ref must be a non-empty string")
        if chapter:                                   # no video and no slides to point at
            for field in ("t", "frame", "caption"):
                if field in item:
                    err.append(f"{where}: a chapter has no {field}; point to the book with ref")

    if isinstance(teach.get("hook"), dict):
        place_ok("hook", teach["hook"])
    hook = teach.get("hook") or {}
    if hook and not (hook.get("q") and hook.get("a")):
        err.append("hook needs q and a")
    time_ok("hook", hook.get("t"))
    if not isinstance(teach.get("quick", []), list) or not all(isinstance(x, str) for x in teach.get("quick", [])):
        err.append("quick must be a list of strings")

    sections = teach.get("sections")
    if not isinstance(sections, list):
        return err + ["sections must be a list"]
    for i, sec in enumerate(sections, 1):
        where = f"section {i}"
        if not sec.get("title"):
            err.append(f"{where}: missing title")
        time_ok(where, sec.get("t"))
        place_ok(where, sec)
        if sec.get("frame") and frames and sec["frame"] not in frames:
            err.append(f"{where}: frame is not one of the lecture's frames: {sec['frame']}")
        for j, block in enumerate(sec.get("blocks", []), 1):
            at = f"{where} block {j}"
            kind = block.get("type")
            if kind not in BLOCKS:
                err.append(f"{at}: unknown type {kind!r}")
                continue
            for field in BLOCKS[kind]:
                if not block.get(field):
                    err.append(f"{at} ({kind}): missing {field}")
            if kind == "table" and block.get("head") and block.get("rows"):
                width = len(block["head"])
                for n, row in enumerate(block["rows"], 1):
                    if not isinstance(row, list) or len(row) != width:
                        err.append(f"{at}: row {n} has {len(row) if isinstance(row, list) else '?'} cells, head has {width}")
            if kind == "callout" and block.get("kind") not in CALLOUTS:
                err.append(f"{at}: callout kind must be one of {sorted(CALLOUTS)}")

    for i, q in enumerate(teach.get("quiz") or [], 1):
        if not (q.get("q") and q.get("a")):
            err.append(f"quiz {i}: needs q and a")
        time_ok(f"quiz {i}", q.get("t"))
        place_ok(f"quiz {i}", q)

    for text in texts(teach):
        if text.count("**") % 2:
            err.append(f"unbalanced ** in: {text[:40]}")
        if "<" in text and ">" in text and any(tag in text for tag in ("<br", "<b>", "<p>", "</")):
            err.append(f"HTML in text: {text[:40]}")
    return err


DIFF_LISTS = {"added": ("text",), "removed": ("text",), "changed": ("old", "new"), "same": ("text",), "issues": ("text",)}


def check_diff(diff: dict, new: dict | None = None, old: dict | None = None) -> list[str]:
    """`new` is the lecture the file sits beside; `old` is the earlier lecture it is compared with."""
    err: list[str] = []
    limit = {"new": (new or {}).get("duration_sec"), "old": (old or {}).get("duration_sec")}

    def time_ok(where: str, t, which: str) -> None:
        if t is None:
            return
        if isinstance(t, bool) or not isinstance(t, (int, float)) or t < 0:
            err.append(f"{where}: time must be a non-negative number")
        elif limit[which] and t > limit[which]:
            err.append(f"{where}: {t} is past the end of the {which} lecture ({limit[which]}s)")

    if not str(diff.get("format", "")).startswith("diff-"):
        err.append('format must be "diff-1"')
    against = diff.get("against")
    if not (isinstance(against, dict) and against.get("course") and against.get("stem")):
        err.append("against needs course and stem")
    elif old and old.get("stem") and old["stem"] != against["stem"]:
        err.append(f'against.stem is {against["stem"]!r} but --against is {old["stem"]!r}')
    for key in ("summary", "source_note"):
        if not diff.get(key):
            err.append(f"missing {key}")
    if not any(diff.get(k) for k in ("added", "removed", "changed")):
        err.append("nothing in added, removed or changed")
    for name, required in DIFF_LISTS.items():
        items = diff.get(name, [])
        if not isinstance(items, list):
            err.append(f"{name} must be a list")
            continue
        for i, it in enumerate(items, 1):
            where = f"{name} {i}"
            if not isinstance(it, dict):
                err.append(f"{where}: must be an object")
                continue
            for field in required:
                if not it.get(field):
                    err.append(f"{where}: missing {field}")
            if name == "issues":
                if it.get("which") not in ("new", "old"):
                    err.append(f'{where}: which must be "new" or "old"')
                else:
                    time_ok(where, it.get("t"), it["which"])
            elif name in ("changed", "same"):
                time_ok(f"{where} t", it.get("t"), "new")
                time_ok(f"{where} old_t", it.get("old_t"), "old")
            else:
                time_ok(where, it.get("t"), "old" if name == "removed" else "new")
    for text in texts(diff):
        if text.count("**") % 2:
            err.append(f"unbalanced ** in: {text[:40]}")
        if "<" in text and ">" in text and any(tag in text for tag in ("<br", "<b>", "<p>", "</")):
            err.append(f"HTML in text: {text[:40]}")
    return err


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("teach")
    ap.add_argument("--lecture", help="the lecture JSON the file was written about")
    ap.add_argument("--against", help="for a .diff.json: the earlier lecture JSON it is compared with")
    ap.add_argument("--chapter", action="store_true", help="the file is a book chapter with no lecture behind it")
    args = ap.parse_args(argv)

    def read(path):
        return json.loads(Path(path).read_text(encoding="utf-8-sig")) if path else None

    try:
        teach, lecture, older = read(args.teach), read(args.lecture), read(args.against)
    except (OSError, ValueError) as exc:
        print(f"cannot read: {exc}")
        return 2
    if isinstance(teach, dict) and ("against" in teach or str(teach.get("format", "")).startswith("diff-")):
        problems = check_diff(teach, lecture, older)
    else:
        problems = check(teach, lecture, args.chapter)
    print("\n".join(problems) or "OK")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
