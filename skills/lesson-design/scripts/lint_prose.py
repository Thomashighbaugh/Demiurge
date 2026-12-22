#!/usr/bin/env python3
"""Prose linter for Demiurge lesson blocks.

Usage:
  python3 skills/lesson-design/scripts/lint_prose.py <lesson.json>
  python3 skills/lesson-design/scripts/lint_prose.py <lesson.json> --json
  python3 skills/lesson-design/scripts/lint_prose.py <workspace> --all

Checks prose blocks (explanation, bullets, equation text, code comments) for:
  Errors:  banned constructions (limit 0), em/en dashes (> 4 per lesson),
           AI vocabulary (> 1 per 1000 words), meta-commentary (limit 0),
           recap endings (limit 0)
  Warnings: hedges (> 3 per 1000 words), three consecutive sentences of
           near-equal length, bullet-heavy blocks (> 40% list lines outside
           exercises)

Adapted from sasajib/principles-first lint_prose.py (MIT), reworked for
Demiurge's lesson.json block structure instead of Markdown chapters.

Exit 1 when any error-level limit is exceeded.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

# --- Vocabulary and pattern lists ---

AI_VOCAB = [
    "delve", "tapestry", "nuanced", "multifaceted", "testament to", "pivotal",
    "underscores", "underscore the", "fosters", "foster a", "navigate the",
    "navigating the", "paramount", "synergy", "robust", "leverage", "leveraging",
    "transformative", "holistic", "embark", "realm", "landscape", "cornerstone",
    "comprehensive", "seamlessly", "empower", "empowers", "crucial", "vital",
    "utilize", "utilizing", "unlock", "harness", "showcase", "vibrant",
    "game-changer", "game changer", "elevate", "journey", "ever-evolving",
    "in today's world", "a world where",
]

HEDGES = [
    "quite", "rather", "somewhat", "essentially", "basically", "generally",
    "typically", "usually", "possibly", "potentially", "arguably", "presumably",
    "seemingly", "apparently", "in a sense", "to some extent",
]

BANNED_CONSTRUCTIONS = [
    # not-X-but-Y variants
    r"\bnot\s+\w+\s+but\s+\w+",
    r"\bnot\s+just\s+\w+\s+but\b",
    r"\bit'?s\s+not\s+\w+,?\s+it'?s\s+\w+",
    # staged openers
    r"\blet'?s\s+dive\s+in\b", r"\blet'?s\s+explore\b",
    r"\bhere'?s\s+the\s+thing\b", r"\bthe\s+truth\s+is\b",
    r"\bhonestly\b", r"\breal\s+talk\b",
    r"\bhere'?s\s+what\s+you\s+need\s+to\s+know\b",
    # filler scaffolding
    r"\bit\s+is\s+important\s+to\s+note\b",
    r"\bit'?s\s+worth\s+noting\b", r"\bas\s+we\s+can\s+see\b",
    r"\bas\s+mentioned\s+earlier\b", r"\bat\s+the\s+end\s+of\s+the\s+day\b",
    r"\bin\s+essence\b", r"\bin\s+summary\b", r"\bin\s+conclusion\b",
    r"\bfirst\s+and\s+foremost\b", r"\bit\s+goes\s+without\s+saying\b",
    # arguing with no one
    r"\bto\s+be\s+clear\b", r"\bdon'?t\s+get\s+me\s+wrong\b",
    r"\bI'?m\s+not\s+saying\b", r"\bsome\s+might\s+say\b",
    r"\byou\s+might\s+think\b",
    # deep-sounding sayings
    r"\bthe\s+real\s+question\s+is\b", r"\bat\s+its\s+core\b",
    r"\bwhat\s+really\s+matters\b", r"\bthe\s+heart\s+of\s+the\s+matter\b",
]

META_COMMENTARY = [
    r"\bin\s+this\s+lesson\s+we\s+will\b",
    r"\bin\s+this\s+lesson,?\s+you\s+will\b",
    r"\bin\s+this\s+lesson,?\s+we\b",
    r"\bwe\s+will\s+explore\b", r"\bwe\s+will\s+learn\b",
    r"\bwe\s+will\s+discuss\b", r"\bwe\s+will\s+examine\b",
    r"\blet'?s\s+begin\s+by\b", r"\blet'?s\s+start\s+by\b",
    r"\bnow\s+let'?s\b",
]

RECAP_ENDINGS = [
    r"\bin\s+summary,?\s+we\s+have\s+learned\b",
    r"\bin\s+summary,?\s+we\s+learned\b",
    r"\bin\s+this\s+lesson,?\s+we\s+learned\b",
    r"\bto\s+summarize\b", r"\bto\s+recap\b",
    r"\bwe\s+have\s+covered\b", r"\bwe\s+covered\b",
    r"\bas\s+we\s+have\s+seen\b",
]

EM_EN_DASH = re.compile(r"[\u2014\u2013]|(?<=\s)--(?=\s)")


def stripmath_and_code(text: str) -> str:
    """Remove inline code, display math, inline math, and URLs."""
    # Remove fenced code blocks
    text = re.sub(r'```[\s\S]*?```', ' ', text)
    # Remove inline code
    text = re.sub(r'`[^`]+`', ' ', text)
    # Remove display math
    text = re.sub(r'\$\$[\s\S]*?\$\$', ' ', text)
    # Remove inline math
    text = re.sub(r'\$[^$]+\$', ' ', text)
    text = re.sub(r'\\\([\s\S]*?\\\)', ' ', text)
    text = re.sub(r'\\\[[\s\S]*?\\\]', ' ', text)
    # Remove URLs
    text = re.sub(r'https?://\S+', ' ', text)
    return text


def _word_count(text: str) -> int:
    return len(re.findall(r'\b\w+\b', text))


def _sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r'(?<=[.!?])\s+', text) if s.strip()]


def _extract_prose(lesson: dict) -> list[tuple[str, str]]:
    """Return (block_id, text) for prose-bearing blocks."""
    prose_types = {"explanation", "bullets", "equation", "code", "source", "feedback"}
    pairs = []
    for block in lesson.get("blocks", []):
        if block.get("type") not in prose_types:
            continue
        bid = block.get("id", "unknown")
        text_parts = []
        if block.get("text"):
            text_parts.append(block["text"])
        for item in block.get("items", []):
            if isinstance(item, str):
                text_parts.append(item)
            elif isinstance(item, dict) and item.get("text"):
                text_parts.append(item["text"])
        if block.get("caption"):
            text_parts.append(block["caption"])
        if text_parts:
            pairs.append((bid, "\n".join(text_parts)))
    # Also check exercise prompts
    for ex in lesson.get("exercises", []):
        if ex.get("prompt"):
            pairs.append((f"exercise:{ex.get('id','?')}", ex["prompt"]))
    return pairs


def lint_lesson(lesson: dict) -> dict:
    """Lint one lesson. Returns {errors: [...], warnings: [...], stats: {...}}."""
    errors = []
    warnings = []
    all_text = []
    block_results = []

    for bid, raw in _extract_prose(lesson):
        text = stripmath_and_code(raw)
        all_text.append(text)

        # Banned constructions (error, limit 0)
        for pattern in BANNED_CONSTRUCTIONS:
            for m in re.finditer(pattern, text, re.IGNORECASE):
                errors.append(f"block {bid}: banned construction: '{m.group()}'")

        # Meta-commentary (error, limit 0)
        for pattern in META_COMMENTARY:
            for m in re.finditer(pattern, text, re.IGNORECASE):
                errors.append(f"block {bid}: meta-commentary: '{m.group()}'")

        # Recap endings (error, limit 0)
        for pattern in RECAP_ENDINGS:
            for m in re.finditer(pattern, text, re.IGNORECASE):
                errors.append(f"block {bid}: recap ending: '{m.group()}'")

    # Whole-lesson checks
    combined = "\n".join(all_text)
    combined_clean = stripmath_and_code(combined)
    wc = _word_count(combined_clean)

    # Em/en dashes (error if > 4 per lesson)
    dash_count = len(EM_EN_DASH.findall(combined))
    if dash_count > 4:
        errors.append(f"em/en dashes: {dash_count} (limit 4 per lesson)")

    # AI vocabulary (error if > 1 per 1000 words)
    ai_hits = []
    for term in AI_VOCAB:
        for m in re.finditer(re.escape(term), combined_clean, re.IGNORECASE):
            ai_hits.append(m.group())
    limit_ai = max(1, wc // 1000)
    if len(ai_hits) > limit_ai:
        errors.append(f"AI vocabulary: {len(ai_hits)} hits (limit {limit_ai} per 1000 words): {', '.join(ai_hits[:5])}")

    # Hedges (warning if > 3 per 1000 words)
    hedge_hits = []
    for term in HEDGES:
        for m in re.finditer(r'\b' + re.escape(term) + r'\b', combined_clean, re.IGNORECASE):
            hedge_hits.append(m.group())
    limit_hedge = max(3, 3 * (wc // 1000))
    if len(hedge_hits) > limit_hedge:
        warnings.append(f"hedges: {len(hedge_hits)} hits (limit {limit_hedge}): {', '.join(hedge_hits[:5])}")

    # Sentence rhythm: three consecutive sentences of near-equal length
    sentences = _sentences(combined_clean)
    for i in range(len(sentences) - 2):
        lengths = [_word_count(sentences[j]) for j in range(i, i + 3)]
        if all(lengths) and max(lengths) - min(lengths) <= 3:
            warnings.append(f"sentence rhythm: three consecutive sentences of similar length (~{lengths[0]} words) near: '{sentences[i][:60]}...'")
            break  # report once

    # Bullet-heavy blocks (warning if > 40% list lines outside exercises)
    total_lines = 0
    bullet_lines = 0
    for bid, raw in _extract_prose(lesson):
        if bid.startswith("exercise:"):
            continue
        for line in raw.splitlines():
            stripped = line.strip()
            if not stripped:
                continue
            total_lines += 1
            if re.match(r'^[-*+]\s|^\d+\.\s', stripped):
                bullet_lines += 1
    if total_lines > 10 and bullet_lines / total_lines > 0.40:
        warnings.append(f"bullet-heavy: {bullet_lines}/{total_lines} lines ({100*bullet_lines//total_lines}%) are list items")

    return {
        "errors": errors,
        "warnings": warnings,
        "stats": {
            "word_count": wc,
            "dash_count": dash_count,
            "ai_vocab_hits": len(ai_hits),
            "hedge_hits": len(hedge_hits),
        },
    }


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = {a for a in sys.argv[1:] if a.startswith("--")}
    as_json = "--json" in flags
    lint_all = "--all" in flags

    if not args:
        print(__doc__, file=sys.stderr)
        return 2

    target = Path(args[0])
    lessons = []

    if lint_all and target.is_dir():
        # Workspace: find all lesson.json files
        for lf in sorted(target.rglob("lesson.json")):
            try:
                lessons.append((str(lf), json.loads(lf.read_text())))
            except (json.JSONDecodeError, OSError) as e:
                print(f"SKIP {lf}: {e}", file=sys.stderr)
    elif target.suffix == ".json" and target.is_file():
        lessons.append((str(target), json.loads(target.read_text())))
    else:
        print(f"Error: {target} is not a lesson.json file", file=sys.stderr)
        return 2

    if not lessons:
        print("No lessons found.", file=sys.stderr)
        return 2

    results = []
    for path, lesson in lessons:
        result = lint_lesson(lesson)
        result["file"] = path
        results.append(result)

    if as_json:
        json.dump(results, sys.stdout, indent=2)
        print()
    else:
        for r in results:
            name = Path(r["file"]).parent.name + "/" + Path(r["file"]).name
            if r["errors"] or r["warnings"]:
                print(f"\n--- {name} ({r['stats']['word_count']} words) ---")
            for e in r["errors"]:
                print(f"  ERROR  {e}")
            for w in r["warnings"]:
                print(f"  WARN   {w}")
        n_err = sum(len(r["errors"]) for r in results)
        n_warn = sum(len(r["warnings"]) for r in results)
        print(f"{'FAIL' if n_err else 'PASS'}: {n_err} error(s), {n_warn} warning(s) in {len(results)} lesson(s)")

    return 1 if any(r["errors"] for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
