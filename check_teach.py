#!/usr/bin/env python3
"""Check a <stem>.teach.json file's structure, and its times and frames against the lecture JSON.

    python check_teach.py lecture.teach.json --lecture lecture.json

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


def check(teach: dict, lecture: dict | None = None) -> list[str]:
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

    for key in ("hook", "one_liner", "quick", "sections", "quiz", "source_note"):
        if not teach.get(key):
            err.append(f"missing {key}")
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

    for text in texts(teach):
        if text.count("**") % 2:
            err.append(f"unbalanced ** in: {text[:40]}")
        if "<" in text and ">" in text and any(tag in text for tag in ("<br", "<b>", "<p>", "</")):
            err.append(f"HTML in text: {text[:40]}")
    return err


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("teach")
    ap.add_argument("--lecture", help="the lecture JSON the teach file was written from")
    args = ap.parse_args(argv)
    try:
        teach = json.loads(Path(args.teach).read_text(encoding="utf-8-sig"))
        lecture = json.loads(Path(args.lecture).read_text(encoding="utf-8-sig")) if args.lecture else None
    except (OSError, ValueError) as exc:
        print(f"cannot read: {exc}")
        return 2
    problems = check(teach, lecture)
    print("\n".join(problems) or "OK")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
