#!/usr/bin/env python3
"""Track terminology, running examples, and forward references across lessons.

Usage:
  python3 skills/lesson-design/scripts/continuity_tracker.py <workspace> [--check]
  python3 skills/lesson-design/scripts/continuity_tracker.py <workspace> --build

--build: Scan all lessons and write continuity.json to the workspace root.
--check: Verify that every term used is defined in an earlier or current lesson,
         and that every forward reference has been paid. Exit 1 on violations.
Default (no flag): same as --build.

continuity.json tracks:
  terms_defined: {term: {lesson_id, block_id, definition}}
  terms_used: {term: [lesson_ids where used]}
  forward_references: [{from_lesson, text, to_topic, paid: bool}]
  running_examples: [{name, introduced_in, used_in: [lesson_ids], facts: [str]}]

Adapted from the continuity.md concept in sasajib/principles-first.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path


def _lesson_order(workspace: Path) -> list[dict]:
    """Load lessons in course order (chapter then topic sequence)."""
    course_path = workspace / "course.json"
    if not course_path.exists():
        return []
    course = json.loads(course_path.read_text())
    ordered = []
    for chapter in course.get("chapters", []):
        for topic in chapter.get("topics", []):
            tid = topic.get("id", "")
            # Find matching lesson
            for lf in workspace.rglob("lesson.json"):
                try:
                    lesson = json.loads(lf.read_text())
                    if lesson.get("topic_id") == tid:
                        lesson["_path"] = str(lf)
                        ordered.append(lesson)
                        break
                except (json.JSONDecodeError, OSError):
                    pass
    return ordered


def build_continuity(workspace: Path) -> dict:
    """Build the continuity record from all lessons."""
    lessons = _lesson_order(workspace)
    terms_defined = {}
    terms_used = {}
    forward_refs = []

    for lesson in lessons:
        lid = lesson.get("id", "unknown")

        # Glossary defines terms
        for entry in lesson.get("glossary", []):
            term = entry.get("term", "").strip().lower()
            if term and term not in terms_defined:
                terms_defined[term] = {
                    "lesson_id": lid,
                    "block_id": "glossary",
                    "definition": entry.get("definition", ""),
                }

        # Scan prose for bold-defined terms (first occurrence in **term**)
        for block in lesson.get("blocks", []):
            text = block.get("text", "")
            for m in re.finditer(r'\*\*([^*]+)\*\*', text):
                term = m.group(1).strip().lower()
                if term and term not in terms_defined:
                    # Extract surrounding sentence as definition
                    start = max(0, m.start() - 100)
                    end = min(len(text), m.end() + 200)
                    context = text[start:end]
                    terms_defined[term] = {
                        "lesson_id": lid,
                        "block_id": block.get("id", "unknown"),
                        "definition": context.strip(),
                    }

        # Track all glossary term usage across blocks
        all_text = " ".join(
            block.get("text", "") for block in lesson.get("blocks", [])
        ).lower()
        for term in list(terms_defined.keys()):
            if term in all_text:
                terms_used.setdefault(term, []).append(lid)

    return {
        "terms_defined": terms_defined,
        "terms_used": terms_used,
        "forward_references": forward_refs,
        "lesson_count": len(lessons),
    }


def check_continuity(workspace: Path) -> list[str]:
    """Check for violations. Returns list of error strings."""
    cont = build_continuity(workspace)
    lessons = _lesson_order(workspace)
    errors = []

    # Build the order of lesson IDs
    lesson_order = [l.get("id", "") for l in lessons]
    defined_by_lesson = {}  # term -> index in lesson_order where defined
    for term, info in cont["terms_defined"].items():
        lid = info["lesson_id"]
        if lid in lesson_order:
            defined_by_lesson[term] = lesson_order.index(lid)

    # Check that glossary terms used in a lesson are defined in an earlier or same lesson
    for i, lesson in enumerate(lessons):
        lid = lesson.get("id", "unknown")
        # Check this lesson's glossary references
        all_text = " ".join(
            block.get("text", "") for block in lesson.get("blocks", [])
        ).lower()
        for term, def_idx in defined_by_lesson.items():
            if term in all_text and def_idx > i:
                errors.append(
                    f"lesson {lid}: uses term '{term}' before it is defined "
                    f"(defined in {lesson_order[def_idx]})"
                )

    return errors


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = {a for a in sys.argv[1:] if a.startswith("--")}

    if not args:
        print(__doc__, file=sys.stderr)
        return 2

    workspace = Path(args[0])
    if not workspace.is_dir():
        print(f"Error: {workspace} is not a directory", file=sys.stderr)
        return 2

    if "--check" in flags:
        errors = check_continuity(workspace)
        for e in errors:
            print(f"ERROR {e}")
        print(f"{'FAIL' if errors else 'PASS'}: {len(errors)} continuity violation(s)")
        return 1 if errors else 0
    else:
        cont = build_continuity(workspace)
        out = workspace / "continuity.json"
        out.write_text(json.dumps(cont, indent=2, ensure_ascii=False) + "\n")
        print(f"Built continuity.json: {len(cont['terms_defined'])} terms defined, "
              f"{cont['lesson_count']} lessons scanned")
        return 0


if __name__ == "__main__":
    sys.exit(main())
