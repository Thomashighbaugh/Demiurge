#!/usr/bin/env python3
"""What a course still owes: one row per topic and the lessons published for it.

A course is delivered whole. Planning every topic and then writing lessons only
as the learner reaches them is how a "complete" course turns out to have one
lesson in ten. This reports the gap, and exits non-zero while any exists.
"""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'skills/course-design/scripts'))

from course_contract import course_topics, validate_course  # noqa: E402


def inventory(workspace):
    """Read-only view of lesson coverage for one course workspace."""
    workspace = Path(workspace)
    plan = validate_course(json.loads((workspace / 'course.json').read_text(encoding='utf-8')))
    rows = []
    for topic in course_topics(plan):
        lessons = []
        for lesson_id in topic.get('lesson_ids') or []:
            path = workspace / 'lessons' / lesson_id / 'lesson.json'
            if not path.is_file():
                lessons.append({'id': lesson_id, 'state': 'missing'})
                continue
            try:
                data = json.loads(path.read_text(encoding='utf-8'))
            except (OSError, json.JSONDecodeError):
                lessons.append({'id': lesson_id, 'state': 'unreadable'})
                continue
            lessons.append({'id': lesson_id, 'state': data.get('publication', 'draft')})
        rows.append({
            'topic_id': topic['id'],
            'title': topic['title'],
            'chapter_id': next(chapter['id'] for chapter in plan['chapters']
                               if any(item['id'] == topic['id'] for item in chapter['topics'])),
            'lessons': lessons,
            'complete': any(lesson['state'] == 'ready' for lesson in lessons),
        })
    return {'course_id': plan['id'], 'shape': {
        'chapter_count': plan.get('chapter_count'),
        'lessons_per_chapter': plan.get('lessons_per_chapter')}, 'topics': rows}


def render(result):
    missing = [row for row in result['topics'] if not row['complete']]
    lines = [f"course: {result['course_id']}  "
             f"{len(result['topics']) - len(missing)}/{len(result['topics'])} topics published"]
    for row in result['topics']:
        states = ', '.join(f"{lesson['id']}:{lesson['state']}" for lesson in row['lessons']) or 'no lesson'
        lines.append(f"  {'ok  ' if row['complete'] else 'todo'} {row['topic_id']}  ({states})")
    if missing:
        lines.append(f"next: build {len(missing)} lesson(s) — "
                     + ', '.join(row['topic_id'] for row in missing))
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workspace', type=Path,
                        help='learners/<learner>/courses/<course-id>')
    parser.add_argument('--json', action='store_true')
    parser.add_argument('--allow-gaps', action='store_true',
                        help='report only; exit 0 even when lessons are missing')
    parser.add_argument('--next', type=int, metavar='N',
                        help='print the next N unbuilt topics as JSON (the build-loop batch)')
    args = parser.parse_args()
    try:
        result = inventory(args.workspace)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        parser.exit(1, f'Cannot read course: {exc}\n')
    if args.next is not None:
        todo = [dict(row, workspace=str(args.workspace), lesson_id=f"{row['topic_id']}-1")
                for row in result['topics'] if not row['complete']]
        print(json.dumps(todo[:max(args.next, 0)], indent=2))
        return 0
    print(json.dumps(result, indent=2) if args.json else render(result))
    complete = all(row['complete'] for row in result['topics'])
    return 0 if complete or args.allow_gaps else 1


if __name__ == '__main__':
    raise SystemExit(main())
