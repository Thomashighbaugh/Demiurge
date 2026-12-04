#!/usr/bin/env python3
"""Search a learner's lessons, plans, and evidence for words you remember.

Local only: reads JSON records under the learners root, ranks files by how many
query terms they contain, and prints the matching field and a short excerpt.
"""
import argparse
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[3]
SKIP = {'artifacts', 'media', 'thumbnails'}


def walk(value, path=''):
    """Yield (field path, text) for every string in a decoded record."""
    if isinstance(value, dict):
        for key, item in value.items():
            yield from walk(item, f'{path}.{key}' if path else str(key))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from walk(item, f'{path}[{index}]')
    elif isinstance(value, str):
        yield path, value


def records(learner_root: Path):
    for path in sorted(learner_root.rglob('*.json')):
        if SKIP & set(part.lower() for part in path.parts):
            continue
        try:
            data = json.loads(path.read_text())
        except (OSError, json.JSONDecodeError):
            continue
        yield path.relative_to(learner_root), data


def search(learners_root: Path, learner: str, terms: list[str], limit: int = 10) -> list[dict]:
    root = learners_root / learner
    if not root.is_dir():
        raise FileNotFoundError(f'No learner folder at {root}')
    pattern = re.compile('|'.join(re.escape(term) for term in terms), re.IGNORECASE)
    hits = []
    for relative, data in records(root):
        score = 0
        best = None
        for field, text in walk(data):
            matches = len(pattern.findall(text))
            if not matches:
                continue
            score += matches
            if best is None or (matches, len(text)) > (best['matches'], best['length']):
                start = max(0, pattern.search(text).start() - 60)
                best = {'field': field, 'matches': matches, 'length': len(text),
                        'excerpt': ' '.join(text[start:start + 160].split())}
        if score:
            hits.append({'file': str(relative), 'score': score, **best})
    return sorted(hits, key=lambda hit: (-hit['score'], hit['file']))[:limit]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('terms', nargs='+', help='Words to find; all may match separately')
    parser.add_argument('--root', type=Path, default=Path.cwd() / 'learners')
    parser.add_argument('--learner', required=True)
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args()
    try:
        hits = search(args.root, args.learner, args.terms)
    except (OSError, ValueError) as exc:
        parser.exit(1, f'Search failed: {exc}\n')
    if args.json:
        print(json.dumps(hits, indent=2, ensure_ascii=False))
        return 0
    if not hits:
        print(f'No match for {", ".join(args.terms)} in {args.learner}')
        return 0
    for hit in hits:
        print(f'{hit["file"]}  [{hit["field"]}]')
        print(f'    {hit["excerpt"]}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
