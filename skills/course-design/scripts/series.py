#!/usr/bin/env python3
"""Series of courses: one overview, then aspects the learner chooses between.

A series is the answer to a topic too large for one course. It records the
overview course and the aspect courses that may follow it. Membership is not
stored twice: whether an aspect is started or finished is read from the
learner's enrollment, so the series cannot drift from the courses.
"""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'skills/course-design/scripts'))

from course_contract import slug, nonempty  # noqa: E402

SCHEMA_VERSION = 1
DEPTHS = ('survey', 'working', 'mastery')
UNSTARTED = 'not-enrolled'
MIN_COURSES = 2  # the overview plus at least one aspect


def _course_entry(value, label):
    if not isinstance(value, dict):
        raise ValueError(f'{label} must be an object')
    entry = {
        'course_id': slug(value.get('course_id')),
        'title': nonempty(value.get('title'), f'{label}.title'),
    }
    goal = value.get('goal')
    if goal is not None:
        entry['goal'] = nonempty(goal, f'{label}.goal')
    for field in ('chapters', 'lessons_per_chapter'):
        if field in value:
            entry[field] = value[field]
    return entry


def _aspect_branches(raw, index, known):
    """One or more top-level branches; several when the chosen count merges them."""
    value = raw.get('branches', raw.get('branch'))
    if value is None:
        raise ValueError(f'aspects[{index}].branch must name a semantic-tree branch')
    if isinstance(value, str):
        value = [value]
    if not isinstance(value, list) or not value:
        raise ValueError(f'aspects[{index}].branches must be a nonempty list')
    names = []
    for item in value:
        name = nonempty(item, f'aspects[{index}].branch')
        if known is not None and name not in known:
            raise ValueError(f'aspects[{index}].branch is not a top-level branch: {name}')
        if name not in names:
            names.append(name)
    return names


def validate_series(data, branches=None):
    """Validate and normalise a series record.

    `branches` is the set of top-level semantic-tree branches the series was
    decomposed from. When supplied, each aspect must name one of them, so an
    aspect course cannot quietly cover territory nobody planned.
    """
    if not isinstance(data, dict):
        raise ValueError('Series must be an object')
    if data.get('schema_version') != SCHEMA_VERSION:
        raise ValueError(f'Series requires schema_version {SCHEMA_VERSION}')
    depth = data.get('depth')
    if depth is not None and depth not in DEPTHS:
        raise ValueError('depth must be survey, working, or mastery')
    # The overview's shape is counted in chapters and lessons per chapter, not
    # calendar time: learners move at different paces, so "six weeks" promised
    # nothing a plan could honour. An aspect course is sized when it is chosen.
    # The learner picks how many courses the series holds; that count is binding.
    course_count = data.get('course_count')
    if type(course_count) is not int or course_count < MIN_COURSES:
        raise ValueError(f'course_count must be an integer of at least {MIN_COURSES}: '
                         'the overview plus at least one aspect')
    overview = _course_entry(data.get('overview'), 'overview')
    for field, label in (('chapters', 'overview.chapters'),
                         ('lessons_per_chapter', 'overview.lessons_per_chapter')):
        value = overview.get(field)
        if type(value) is not int or value < 1:
            raise ValueError(f'{label} must be a positive integer')
    aspects_raw = data.get('aspects')
    if not isinstance(aspects_raw, list) or not aspects_raw:
        raise ValueError('aspects must be a nonempty list')
    aspects = []
    seen = {overview['course_id']}
    for index, raw in enumerate(aspects_raw, start=1):
        aspect = _course_entry(raw, f'aspects[{index}]')
        if aspect['course_id'] in seen:
            raise ValueError(f'Duplicate series course: {aspect["course_id"]}')
        seen.add(aspect['course_id'])
        aspect['branches'] = _aspect_branches(raw, index, branches)
        aspects.append(aspect)
    if 1 + len(aspects) != course_count:
        raise ValueError(
            f'course_count is {course_count} but the series lists {1 + len(aspects)} '
            f'course(s) (overview + {len(aspects)} aspect(s)); plan exactly the count chosen')
    if branches is not None:
        covered = {name for aspect in aspects for name in aspect['branches']}
        missing = sorted(set(branches) - covered)
        if missing:
            raise ValueError('top-level branches with no aspect course: ' + ', '.join(missing)
                             + '; merge each into an aspect with "branches"')
    return {
        'schema_version': SCHEMA_VERSION,
        'id': slug(data.get('id')),
        'title': nonempty(data.get('title'), 'title'),
        'topic': nonempty(data.get('topic'), 'topic'),
        'depth': depth,
        'course_count': course_count,
        'overview': overview,
        'aspects': aspects,
    }


def tree_branches(path):
    """Top-level branch labels of a semantic tree.

    Matches semantic_tree.coverage: a single root is the subject itself, so its
    children are the branches; several roots are the branches directly.
    """
    if path is None:
        return set()
    roots, children, current = [], {}, None
    for line in Path(path).read_text(encoding='utf-8').splitlines():
        stripped = line.strip()
        if not stripped.startswith('- '):
            continue
        indent = len(line) - len(line.lstrip(' '))
        label = stripped[2:].strip()
        if indent == 0:
            roots.append(label)
            children[label] = []
            current = label
        elif indent == 4 and current is not None:
            children[current].append(label)
    if len(roots) == 1 and children[roots[0]]:
        return set(children[roots[0]])
    return set(roots)


def course_states(series, enrollments):
    """Map every course in the series to its enrollment state.

    `enrollments` is `{course_id: {"status": "active"|"completed"}}` — the
    learner's saved courses. Nothing about progress is copied into the series.
    """
    states = {}
    for course_id in [series['overview']['course_id']] + [a['course_id'] for a in series['aspects']]:
        entry = (enrollments or {}).get(course_id)
        states[course_id] = entry.get('status', UNSTARTED) if entry else UNSTARTED
    return states


def aspect_view(series, enrollments):
    """Aspect entries with derived state and whether the learner may start one.

    An aspect becomes available once the overview is completed and that course
    is not enrolled yet. Unstarted aspects that do not depend on the overview
    (a learner who skips ahead) stay `available: false`; the caller may still
    offer them with a warning, but the default route is overview first.
    """
    states = course_states(series, enrollments)
    overview_done = states[series['overview']['course_id']] == 'completed'
    rows = []
    for aspect in series['aspects']:
        state = states[aspect['course_id']]
        rows.append({
            **aspect,
            'state': state,
            'available': overview_done and state == UNSTARTED,
        })
    return rows


def next_action(series, enrollments):
    """What the learner can do next: start the overview, choose an aspect, or nothing."""
    states = course_states(series, enrollments)
    overview_id = series['overview']['course_id']
    if states[overview_id] == UNSTARTED:
        return {'kind': 'start-overview', 'course_id': overview_id,
                'title': series['overview']['title']}
    if states[overview_id] != 'completed':
        active = [row for row in aspect_view(series, enrollments) if row['state'] == 'active']
        if active:
            return {'kind': 'continue-aspect', 'course_id': active[0]['course_id'],
                    'title': active[0]['title']}
        return {'kind': 'continue-overview', 'course_id': overview_id,
                'title': series['overview']['title']}
    choices = [row for row in aspect_view(series, enrollments) if row['available']]
    if choices:
        return {'kind': 'choose-aspect', 'options': choices}
    remaining = [row for row in aspect_view(series, enrollments) if row['state'] == 'active']
    if remaining:
        return {'kind': 'continue-aspect', 'course_id': remaining[0]['course_id'],
                'title': remaining[0]['title']}
    return {'kind': 'series-complete'}


def series_path(root, learner, series_id):
    return Path(root) / slug(learner) / 'series' / f'{slug(series_id)}.json'


def overview_path(path):
    """The series overview lives beside its record: <series-id>.md."""
    path = Path(path)
    return path.with_suffix('.md')


OVERVIEW_MIN_WORDS = 120


def validate_overview(path, data=None):
    """The series overview is taught before any course, so it must exist first."""
    md = overview_path(path)
    if not md.is_file():
        raise ValueError(
            f'a series opens with a series overview; write {md} before enrolling a course')
    text = md.read_text(encoding='utf-8').strip()
    words = len(text.split())
    if words < OVERVIEW_MIN_WORDS:
        raise ValueError(
            f'{md} has {words} words; a series overview needs at least {OVERVIEW_MIN_WORDS} '
            'to map the field, the route, and how to choose an aspect')
    return md


def load(path, branches=None):
    return validate_series(json.loads(Path(path).read_text(encoding='utf-8')), branches)


def _enrollments(root, learner):
    sys.path.insert(0, str(ROOT / 'skills/learner-tracking/scripts'))
    import learner_state
    data = learner_state.read_state(Path(root), learner)
    return data.get('courses', {}), data.get('learner_id', learner)


def render(series, enrollments, learner):
    states = course_states(series, enrollments)
    overview = series['overview']
    lines = [f'series: {series["id"]}  {series["title"]}  ({series["topic"]})',
             f'courses: {series["course_count"]} (overview + {len(series["aspects"])} aspect(s))',
             f'overview shape: {overview["chapters"]} chapters x '
             f'{overview["lessons_per_chapter"]} lesson(s) per chapter',
             f'overview: {overview["course_id"]}  [{states[overview["course_id"]]}]  {overview["title"]}']
    for row in aspect_view(series, enrollments):
        marks = [row['state']]
        if row['available']:
            marks.append('available')
        lines.append(f'aspect: {row["course_id"]}  [{" ".join(marks)}]  {row["title"]}'
                     + (f'  — {row["goal"]}' if row.get('goal') else ''))
    action = next_action(series, enrollments)
    if action['kind'] == 'choose-aspect':
        lines.append('next: choose an aspect — ' + ', '.join(o['title'] for o in action['options']))
    elif action['kind'] == 'series-complete':
        lines.append('next: series complete')
    else:
        lines.append(f'next: {action["kind"].replace("-", " ")} — {action["title"]}')
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)

    check = sub.add_parser('validate', help='validate a series file')
    check.add_argument('path', type=Path)
    check.add_argument('--semantic-tree', type=Path)
    check.add_argument('--no-overview', action='store_true',
                       help='skip the series overview check (editing a draft)')

    status = sub.add_parser('status', help='series position for one learner')
    status.add_argument('path', type=Path)
    status.add_argument('--root', type=Path, default=Path.cwd() / 'learners')
    status.add_argument('--learner', required=True)
    status.add_argument('--json', action='store_true')

    avail = sub.add_parser('available', help='aspects the learner may choose now')
    avail.add_argument('path', type=Path)
    avail.add_argument('--root', type=Path, default=Path.cwd() / 'learners')
    avail.add_argument('--learner', required=True)

    args = parser.parse_args()
    branches = tree_branches(args.semantic_tree) if getattr(args, 'semantic_tree', None) else None
    try:
        series = load(args.path, branches)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        parser.exit(1, f'Invalid series: {exc}\n')
    if args.command == 'validate':
        if not getattr(args, 'no_overview', False):
            try:
                md = validate_overview(args.path)
            except (OSError, ValueError) as exc:
                parser.exit(1, f'Invalid series: {exc}\n')
            print(f'series overview: {md}')
        print(f'series ok: {series["id"]}  overview + {len(series["aspects"])} aspect(s)')
        return 0
    try:
        enrollments, learner = _enrollments(args.root, args.learner)
    except (OSError, ValueError) as exc:
        parser.exit(1, f'Cannot read learner: {exc}\n')
    if args.command == 'available':
        print(json.dumps([row for row in aspect_view(series, enrollments) if row['available']], indent=2))
        return 0
    if getattr(args, 'json', False):
        print(json.dumps({'series': series, 'states': course_states(series, enrollments),
                          'aspects': aspect_view(series, enrollments),
                          'next': next_action(series, enrollments)}, indent=2))
    else:
        print(render(series, enrollments, learner))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
