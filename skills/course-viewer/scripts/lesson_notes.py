"""Lesson slides and notes.

On the page a lesson's prose is taught as slides: short points, one idea per
slide. The full written explanation is kept as a Markdown notes page the
learner may save beside the lesson (lessons/<lesson-id>/notes.md). Slides come
from the lesson's authored `slides`; a lesson without them gets one slide per
prose block.
"""
import os
from pathlib import Path
import re

PROSE_TYPES = ("explanation", "bullets", "equation", "code")
SLIDE_POINTS = 4


def _first_sentence(text):
    text = " ".join(str(text).split())
    match = re.match(r"(.+?[.!?])(\s|$)", text)
    sentence = match.group(1) if match else text
    return sentence if len(sentence) <= 240 else sentence[:237].rstrip() + "\u2026"


def _heading(block):
    label = block.get("label") or block.get("purpose") or block.get("type", "")
    return _first_sentence(label).rstrip(".")


def derived_slides(lesson):
    """One slide per prose block: its heading and the first sentence of each paragraph."""
    slides = []
    for block in lesson.get("blocks", []):
        if not isinstance(block, dict) or block.get("type") not in PROSE_TYPES:
            continue
        slide = {"id": block.get("id", ""), "title": _heading(block), "points": []}
        if block.get("text"):
            paragraphs = [p for p in re.split(r"\n\s*\n", block["text"]) if p.strip()]
            slide["points"] += [_first_sentence(p) for p in paragraphs[:SLIDE_POINTS]]
        if isinstance(block.get("items"), list):
            slide["points"] += [str(item) for item in block["items"][:SLIDE_POINTS]]
        for field in ("equation", "code", "caption"):
            if block.get(field):
                slide[field] = block[field]
        if slide["points"] or slide.get("equation") or slide.get("code"):
            slides.append(slide)
    return slides


def lesson_slides(lesson):
    authored = lesson.get("slides")
    return authored if isinstance(authored, list) and authored else derived_slides(lesson)


BACKTICK = chr(96)


def _fence(code):
    """A backtick fence longer than any backtick run inside the code."""
    fence = BACKTICK * 3
    while fence in code:
        fence += BACKTICK
    return fence


def notes_markdown(lesson, sources=None):
    """The lesson's full prose, sources, and keywords as one Markdown page."""
    sources = sources if isinstance(sources, dict) else {}
    out = [f"# {lesson.get('title', lesson.get('id', ''))}", ""]
    if lesson.get("purpose"):
        out += [f"_{lesson['purpose']}_", ""]
    cited = []
    for block in lesson.get("blocks", []):
        if not isinstance(block, dict):
            continue
        block_type = block.get("type")
        if block_type in PROSE_TYPES or block_type == "feedback":
            out += [f"## {_heading(block)}", ""]
            if block.get("text"):
                out += [block["text"].strip(), ""]
            if isinstance(block.get("items"), list):
                out += [f"- {item}" for item in block["items"]] + [""]
            if block.get("equation"):
                out += ["$$", str(block["equation"]).strip(), "$$", ""]
            if block.get("code"):
                code = str(block["code"]).rstrip("\n")
                fence = _fence(code)
                out += [fence, code, fence, ""]
            if block.get("caption"):
                out += [f"_{block['caption']}_", ""]
        elif block_type in ("source", "khan-video"):
            source = sources.get(block.get("source_id"), {})
            title = source.get("title") or block.get("source_id")
            if title and title not in [c[0] for c in cited]:
                cited.append((title, source.get("url")))
    if cited:
        out += ["## Sources", ""]
        out += [f"- [{title}]({url})" if url else f"- {title}" for title, url in cited] + [""]
    glossary = [entry for entry in lesson.get("glossary") or []
                if isinstance(entry, dict) and entry.get("term")]
    if glossary:
        out += ["## Keywords", ""]
        out += [f"- **{entry['term']}**: {entry.get('definition', '')}" for entry in glossary] + [""]
    return "\n".join(out).rstrip() + "\n"


def write_notes(workspace, lesson, sources=None):
    """Write lessons/<lesson-id>/notes.md beside lesson.json; return (path, markdown)."""
    folder = Path(workspace) / "lessons" / lesson["id"]
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError("The lesson folder is missing; re-render the course.")
    target = folder / "notes.md"
    if target.is_symlink():
        raise ValueError("notes.md must be a regular file")
    markdown = notes_markdown(lesson, sources)
    temporary = folder / ".notes.md.tmp"
    temporary.write_text(markdown, encoding="utf-8")
    os.replace(temporary, target)
    return target, markdown
