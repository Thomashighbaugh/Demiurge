#!/usr/bin/env python3
"""Parse, normalise and check a semantic tree before a course is planned.

A semantic tree is a hierarchical outline of the concepts a topic contains:
the top-level branches are the territory, the leaves are the ideas a course can
actually teach. Course design builds one first, then checks that the planned
course covers its branches.
"""
import argparse
import json
from pathlib import Path
import re
import sys

INDENT = 4
MAX_DEPTH = 4
NODE = re.compile(r'^(\s*)- (\S.*?)\s*$')
LABEL = re.compile(r"^[A-Z][A-Za-z0-9_'\-]*(?:\([a-z0-9 _\-]+\))?$")


class TreeError(ValueError):
    pass


def normalise_label(raw):
    """One phrase, underscores instead of spaces, first letter uppercase."""
    text = " ".join(raw.split())
    if not text:
        raise TreeError("empty node label")
    text = re.sub(r"\s+", "_", text)
    text = re.sub(r"_+", "_", text).strip("_")
    return text[:1].upper() + text[1:]


def parse_tree(text):
    """Return ordered nodes as {'label', 'depth', 'children'} nesting."""
    roots, stack = [], []
    for number, line in enumerate(text.splitlines(), start=1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        match = NODE.match(line)
        if not match:
            raise TreeError(f"line {number}: expected '- Label' at a 4-space indent")
        indent, raw = match.group(1), match.group(2)
        if len(indent) % INDENT:
            raise TreeError(f"line {number}: indent must be a multiple of {INDENT} spaces")
        depth = len(indent) // INDENT
        if depth > MAX_DEPTH:
            raise TreeError(f"line {number}: deeper than {MAX_DEPTH} levels")
        if depth and not stack:
            raise TreeError(f"line {number}: a child needs a parent")
        if depth > len(stack):
            raise TreeError(f"line {number}: skipped a level")
        label = normalise_label(raw)
        if not LABEL.match(label):
            raise TreeError(f"line {number}: {label!r} must be one phrase, capitals, no spaces")
        node = {"label": label, "depth": depth, "children": []}
        if depth == 0:
            roots.append(node)
        else:
            stack[depth - 1]["children"].append(node)
        stack = stack[:depth]
        stack.append(node)
    if not roots:
        raise TreeError("the tree has no top-level branches")
    return roots


def walk(nodes, depth=0):
    for node in nodes:
        yield depth, node
        yield from walk(node["children"], depth + 1)


def validate_tree(nodes, minimum_nodes=8):
    seen = {}
    for depth, node in walk(nodes):
        key = node["label"].casefold()
        if key in seen:
            raise TreeError(f"duplicate label: {node['label']!r}")
        seen[key] = depth
    if len(seen) < minimum_nodes:
        raise TreeError(f"a tree needs at least {minimum_nodes} nodes; found {len(seen)}")
    leaves = [node for depth, node in walk(nodes) if not node["children"]]
    if len(leaves) < 4:
        raise TreeError("a tree needs at least four leaves to be teachable")
    return nodes


def _render_lines(nodes, depth=0):
    lines = []
    for node in nodes:
        lines.append(" " * (INDENT * depth) + "- " + node["label"])
        lines.extend(_render_lines(node["children"], depth + 1))
    return lines


def render_tree(nodes):
    return "\n".join(_render_lines(nodes)) + "\n"


GENERIC = {"learning", "theory", "introduction", "fundamentals", "basics",
           "methods", "method", "and", "the", "introduction", "overview"}


def _tokens(label):
    text = re.sub(r"\(.*?\)", "", label).replace("_", " ").casefold()
    return {token for token in re.findall(r"[a-z0-9]+", text)
            if len(token) > 2 and token not in GENERIC}


def coverage(nodes, plan):
    """Match planned chapters to top-level branches and report both directions."""
    # A single root is the subject itself; its children are the branches.
    branches = ([node["label"] for node in nodes[0]["children"]]
                if len(nodes) == 1 and nodes[0]["children"] else [node["label"] for node in nodes])
    chapters = [chapter.get("title", chapter.get("id", "")) for chapter in plan.get("chapters", [])]
    uncovered_branches, unmatched_chapters = [], []
    matched = set()
    for branch in branches:
        want = _tokens(branch)
        hit = None
        for index, chapter in enumerate(chapters):
            have = _tokens(chapter)
            if not want:
                continue
            if want <= have or have <= want:
                hit = index
                break
        if hit is None:
            uncovered_branches.append(branch)
        else:
            matched.add(hit)
    for index, chapter in enumerate(chapters):
        if index not in matched:
            unmatched_chapters.append(chapter)
    subtopics = 0
    for chapter in plan.get("chapters", []):
        for topic in chapter.get("topics", []):
            subtopics += len(topic.get("subtopics", [])) or 1
    leaves = sum(1 for _, node in walk(nodes) if not node["children"])
    return {
        "branches": len(branches),
        "leaves": leaves,
        "chapters": len(chapters),
        "planned_topics": subtopics,
        "uncovered_branches": uncovered_branches,
        "unmatched_chapters": unmatched_chapters,
        "covered": not uncovered_branches and not unmatched_chapters,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tree', type=Path, help='Markdown file holding the tree')
    parser.add_argument('--normalise', action='store_true', help='Rewrite the file in canonical form')
    parser.add_argument('--course', type=Path, help='Check that a course plan covers the branches')
    parser.add_argument('--json', action='store_true')
    parser.add_argument('--min-nodes', type=int, default=8)
    args = parser.parse_args()
    try:
        nodes = validate_tree(parse_tree(args.tree.read_text()), args.min_nodes)
        if args.normalise:
            args.tree.write_text(render_tree(nodes))
        report = {"nodes": sum(1 for _ in walk(nodes)),
                  "branches": [node["label"] for node in nodes]}
        if args.course:
            plan = json.loads(args.course.read_text())
            report["coverage"] = coverage(nodes, plan)
    except (OSError, TreeError, json.JSONDecodeError) as exc:
        parser.exit(1, f'Semantic tree error: {exc}\n')
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(f'{report["nodes"]} nodes across {len(report["branches"])} branches')
        for branch in report["branches"]:
            print(f'  · {branch}')
        result = report.get("coverage")
        if result:
            print(f'chapters {result["chapters"]}, leaves {result["leaves"]}, '
                  f'planned topics {result["planned_topics"]}')
            for branch in result["uncovered_branches"]:
                print(f'  uncovered branch: {branch}')
            for chapter in result["unmatched_chapters"]:
                print(f'  chapter with no branch: {chapter}')
    return 0 if (not args.course or report["coverage"]["covered"]) else 3


if __name__ == '__main__':
    raise SystemExit(main())
