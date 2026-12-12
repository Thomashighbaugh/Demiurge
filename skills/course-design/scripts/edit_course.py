#!/usr/bin/env python3
"""Apply one safe, evidence-aware edit to an enrolled course plan.

Wraps `course_edits.apply_course_edit` so a host can revise a course from the
command line without hand-editing `course.json`: stable IDs, a revision bump, a
recorded reason, and both the plan and its enrollment reference updated under
lock. Learner evidence is read, never rewritten.
"""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'skills/course-design/scripts'))
sys.path.insert(0, str(ROOT / 'skills/learner-tracking/scripts'))

import course_edits  # noqa: E402
import course_workspace  # noqa: E402
from course_contract import course_fingerprint, course_topics  # noqa: E402
import learner_state  # noqa: E402


def evidence_for(workspace, learners_root, learner_id, course_id):
    """Evidence in the shape the edit rules read, taken from saved events only."""
    state = learner_state.read_state(Path(learners_root), learner_id)
    events = [event for event in state.get('events', []) if event.get('course_id') == course_id]
    plan = course_workspace.read_plan(Path(workspace))
    topics = {topic['id']: {'status': 'planned'} for topic in course_topics(plan)}
    return {'topics': topics, 'events': events}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workspace', type=Path,
                        help='learners/<learner>/courses/<course-id>')
    parser.add_argument('--action', required=True,
                        help='edit action as JSON, or @path to a JSON file')
    parser.add_argument('--expect', help='fingerprint the caller saw; defaults to the current plan')
    args = parser.parse_args()

    raw = args.action
    if raw.startswith('@'):
        raw = Path(raw[1:]).read_text(encoding='utf-8')
    try:
        action = json.loads(raw)
    except json.JSONDecodeError as exc:
        parser.exit(1, f'Action is not valid JSON: {exc}\n')

    workspace = args.workspace
    learners_root = workspace.parent.parent.parent
    learner_id = workspace.parts[-3]
    course_id = workspace.name
    try:
        plan = course_workspace.read_plan(workspace)
        expected = args.expect or course_fingerprint(plan)
        evidence = evidence_for(workspace, learners_root, learner_id, course_id)
        new_fingerprint = course_edits.apply_course_edit(workspace, action, evidence, expected)
    except (OSError, ValueError) as exc:
        parser.exit(1, f'Edit rejected: {exc}\n')
    print(f'edited {course_id}: {action.get("type")} {action.get("topic_id", "")}'.rstrip())
    print(f'new fingerprint: {new_fingerprint}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
