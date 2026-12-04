#!/usr/bin/env python3
"""Choose what to practise now: repair first, then new material, then review.

Scheduling is derived from attempt history, so no extra state is stored. A
correct answer returns after 1, 3, 7, 21, then 45 days; a wrong one is due
immediately.
"""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'skills/course-design/scripts'))
sys.path.insert(0, str(ROOT / 'skills/learner-tracking/scripts'))

import learner_state
from course_workspace import workspace_path
from portal_interactions import read_attempts
from portal_views import ready_lessons

INTERVALS = (1, 3, 7, 21, 45)
ORDER = {'repair': 0, 'new': 1, 'review': 2}


def _days_since(timestamp: str, now: datetime) -> float:
    try:
        seen = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
    except ValueError:
        return 10_000.0
    return max(0.0, (now - seen).total_seconds() / 86_400)


def due_reason(attempts: list[dict], now: datetime) -> str | None:
    """Return 'repair', 'new', 'review', or None when the item is not due."""
    if not attempts:
        return 'new'
    last = attempts[-1]
    if last.get('status') != 'correct':
        return 'repair'
    correct = sum(1 for attempt in attempts if attempt.get('status') == 'correct')
    interval = INTERVALS[min(correct - 1, len(INTERVALS) - 1)]
    return 'review' if _days_since(last.get('submitted_at', ''), now) >= interval else None


def queue(learners_root: Path, learner: str, course_id: str | None = None,
          now: datetime | None = None) -> list[dict]:
    now = now or datetime.now(timezone.utc)
    state = learner_state.read_state(learners_root, learner)
    courses = state.get('courses') or {}
    if course_id is None:
        active = [key for key, value in courses.items() if value.get('status') == 'active']
        if len(active) != 1:
            raise ValueError('Choose --course-id; active courses: ' + (', '.join(active) or 'none'))
        course_id = active[0]
    if course_id not in courses:
        raise ValueError(f'Course is not enrolled: {course_id}')
    workspace = workspace_path(learners_root, learner, course_id)
    plan = learner_state.resolve_enrolled_plan(learners_root, learner, courses[course_id])
    attempts = read_attempts(workspace)
    by_exercise: dict[str, list[dict]] = {}
    for attempt in attempts:
        by_exercise.setdefault(attempt['exercise_id'], []).append(attempt)
    items = []
    for lesson in ready_lessons(workspace, plan):
        for exercise in lesson.get('exercises') or []:
            history = by_exercise.get(exercise['id'], [])
            reason = due_reason(history, now)
            if reason is None:
                continue
            items.append({
                'exercise_id': exercise['id'],
                'lesson_id': lesson.get('id'),
                'topic_id': lesson.get('topic_id'),
                'title': exercise.get('prompt', exercise['id']),
                'reason': reason,
                'attempts': len(history),
                'interval_days': INTERVALS[min(max(len(history) - 1, 0), len(INTERVALS) - 1)],
                'last_seen': history[-1].get('submitted_at') if history else None,
            })
    return sorted(items, key=lambda item: (ORDER[item['reason']], item['lesson_id'] or '', item['exercise_id']))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path.cwd() / 'learners')
    parser.add_argument('--learner', required=True)
    parser.add_argument('--course-id')
    parser.add_argument('--limit', type=int, default=5)
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args()
    try:
        items = queue(args.root, args.learner, args.course_id)[:max(1, args.limit)]
    except (OSError, ValueError) as exc:
        parser.exit(1, f'Practice queue failed: {exc}\n')
    if args.json:
        print(json.dumps(items, indent=2, ensure_ascii=False))
        return 0
    if not items:
        print('Nothing due. Ask for a new lesson or relax the review interval.')
        return 0
    for item in items:
        print(f'[{item["reason"]}] {item["exercise_id"]} · {item["title"]}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
