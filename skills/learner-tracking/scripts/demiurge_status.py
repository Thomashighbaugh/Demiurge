#!/usr/bin/env python3
"""One-screen status: enrolled courses, current evidence, and the next step."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'skills/learner-tracking/scripts'))
sys.path.insert(0, str(ROOT / 'skills/course-design/scripts'))

import learner_state


def available_learners(root: Path) -> list[str]:
    if not root.is_dir():
        return []
    return sorted(p.name for p in root.iterdir()
                  if p.is_dir() and not p.name.startswith('.') and (p / 'state.json').is_file())


def series_views(root: Path, learner: str, courses: dict) -> list[dict]:
    """Series files beside the learner's courses, with the next action for each.

    A malformed series must not hide the learner's courses, so it is reported as
    an error entry instead of aborting the status.
    """
    series_dir = root / learner / 'series'
    if not series_dir.is_dir():
        return []
    sys.path.insert(0, str(ROOT / 'skills/course-design/scripts'))
    import series as series_contract
    views = []
    for path in sorted(series_dir.glob('*.json')):
        try:
            plan = series_contract.load(path)
        except (OSError, ValueError) as exc:
            views.append({'file': path.name, 'error': str(exc)})
            continue
        views.append({
            'id': plan['id'],
            'title': plan['title'],
            'next': series_contract.next_action(plan, courses),
        })
    return views


def build(root: Path, learner: str) -> dict:
    data = learner_state.read_state(root, learner)
    summary = learner_state.summarize(data, learners_root=root, learner_id=learner)
    latest = summary.get('latest_event') or {}
    courses = summary.get('courses') or {}
    return {
        'learner': learner,
        'courses': courses,
        'series': series_views(root, learner, data.get('courses') or {}),
        'session_count': summary.get('session_count', 0),
        'current_course': latest.get('course_id'),
        'next_step': summary.get('next_step'),
        'profile_name': (summary.get('profile') or {}).get('name'),
    }


def render(status: dict) -> str:
    lines = [f'learner: {status["learner"]}']
    if status.get('profile_name'):
        lines[0] += f' ({status["profile_name"]})'
    courses = status.get('courses') or {}
    if not courses:
        lines.append('course: none enrolled')
    for course_id, course in courses.items():
        lines.append(f'course: {course_id}  [{course.get("status", "?")}]  rev {course.get("revision", "?")}  {course.get("title", "")}'.rstrip())
        if course_id == status.get('current_course'):
            lines[-1] += '  <- current'
    for entry in status.get('series') or []:
        if entry.get('error'):
            lines.append(f'series: {entry["file"]}  invalid — {entry["error"]}')
            continue
        action = entry['next']
        if action['kind'] == 'choose-aspect':
            detail = 'choose an aspect — ' + ', '.join(o['title'] for o in action['options'])
        elif action['kind'] == 'series-complete':
            detail = 'complete'
        else:
            detail = f'{action["kind"].replace("-", " ")} — {action["title"]}'
        lines.append(f'series: {entry["id"]}  {entry["title"]}  next: {detail}')
    lines.append(f'evidence: {status.get("session_count", 0)} events')
    lines.append(f'next: {status.get("next_step") or "no next step recorded"}')
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path.cwd() / 'learners')
    parser.add_argument('--learner')
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args()
    learners = available_learners(args.root)
    if args.learner:
        learner = args.learner
    elif len(learners) == 1:
        learner = learners[0]
    elif not learners:
        parser.exit(1, f'No learner records under {args.root}\n')
    else:
        parser.exit(1, 'Several learners; choose --learner: ' + ', '.join(learners) + '\n')
    try:
        status = build(args.root, learner)
    except (OSError, ValueError) as exc:
        parser.exit(1, f'Status failed: {exc}\n')
    print(json.dumps(status, indent=2) if args.json else render(status))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
