#!/usr/bin/env python3
"""Export glossary and key concepts from lessons as Anki-compatible TSV flashcards.

Usage:
  python3 skills/lesson-design/scripts/export_flashcards.py <workspace>
  python3 skills/lesson-design/scripts/export_flashcards.py <workspace> --output flashcards.tsv

Reads every lesson.json in the workspace and writes one TSV file with:
  front<TAB>back<TAB>tags

Sources:
  - Glossary entries (term -> definition)
  - Exercise retrieval questions with private answers (prompt -> answer)

Anki import: File > Import, set separator to Tab, check "Allow HTML".
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path


def _clean(text: str) -> str:
    """Strip newlines and normalize whitespace for TSV."""
    return re.sub(r'\s+', ' ', text.strip()).replace('\t', ' ')


def extract_cards(lesson: dict) -> list[tuple[str, str, str]]:
    """Return (front, back, tags) tuples from one lesson."""
    cards = []
    course_id = lesson.get("course_id", "unknown")
    lesson_id = lesson.get("id", "unknown")
    tag_base = f"{course_id}::{lesson_id}"

    # Glossary entries
    for entry in lesson.get("glossary", []):
        term = entry.get("term", "").strip()
        definition = entry.get("definition", "").strip()
        if term and definition:
            cards.append((_clean(term), _clean(definition), f"{tag_base}::glossary"))

    # Exercises with private answers (retrieval questions)
    for ex in lesson.get("exercises", []):
        prompt = ex.get("prompt", "").strip()
        evaluation = ex.get("evaluation", {})
        answer = ""
        if evaluation.get("mode") == "choice":
            answer = evaluation.get("answer", "")
        elif evaluation.get("mode") == "numeric":
            ans_val = evaluation.get("answer")
            if ans_val is not None:
                answer = str(ans_val)
        elif evaluation.get("mode") == "manual":
            # Manual exercises don't have a private answer suitable for flashcards
            continue
        # Also check for solution text
        if not answer:
            answer = evaluation.get("solution", "")
        if prompt and answer:
            cards.append((_clean(prompt), _clean(str(answer)), f"{tag_base}::exercise"))

    return cards


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    output_flag = None
    for i, a in enumerate(sys.argv[1:], 1):
        if a == "--output" and i + 1 < len(sys.argv):
            output_flag = sys.argv[i + 1]

    if not args:
        print(__doc__, file=sys.stderr)
        return 2

    workspace = Path(args[0])
    if not workspace.is_dir():
        print(f"Error: {workspace} is not a directory", file=sys.stderr)
        return 2

    all_cards = []
    for lf in sorted(workspace.rglob("lesson.json")):
        try:
            lesson = json.loads(lf.read_text())
            all_cards.extend(extract_cards(lesson))
        except (json.JSONDecodeError, OSError) as e:
            print(f"SKIP {lf}: {e}", file=sys.stderr)

    if not all_cards:
        print("No flashcards extracted.", file=sys.stderr)
        return 1

    output_path = Path(output_flag) if output_flag else workspace / "flashcards.tsv"
    with open(output_path, "w") as f:
        for front, back, tags in all_cards:
            f.write(f"{front}\t{back}\t{tags}\n")

    print(f"Exported {len(all_cards)} flashcards to {output_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
