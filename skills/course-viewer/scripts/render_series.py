#!/usr/bin/env python3
"""Render a series page: the series map and every course the series offers.

This is the first page a series learner opens. It shows the series overview
(`series/<id>.md`) and one card per course: the overview course first, already
built and linked, then each aspect course with its goal, its branches, and when
it opens. Progress is read from enrollment and the lesson inventory, never
stored here.
"""
import argparse
import json
from pathlib import Path
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parents[3]
for _sub in ('skills/course-design/scripts', 'skills/lesson-design/scripts',
             'skills/learner-tracking/scripts', 'skills/course-viewer/scripts'):
    sys.path.insert(0, str(ROOT / _sub))

import series as series_lib  # noqa: E402
from lesson_inventory import inventory  # noqa: E402
from render_viewer import BODY_END, BODY_START, TEMPLATE, VENDOR, esc, logo_img, theme_picker  # noqa: E402

_LIST_ITEM = re.compile(r'^\s*([-*]|\d+\.)\s+')


def identity(series_path):
    """learners root and learner id from learners/<learner>/series/<id>.json."""
    path = Path(series_path).resolve()
    return path.parent.parent.parent, path.parent.parent.name


def static_page(series_path):
    """Static location of the series page: series/<id>/index.html."""
    path = Path(series_path)
    return path.parent / path.stem / 'index.html'


def static_course_href(course_id):
    """Path from series/<id>/index.html to courses/<course-id>/portal/index.html."""
    return f'../../courses/{course_id}/portal/index.html'


def _inline(text):
    out = esc(text)
    out = re.sub(r'`([^`]+)`', r'<code class="inline-code">\1</code>', out)
    return re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', out)


def markdown_html(text):
    """Headings, lists, and paragraphs: enough for a series map."""
    out = []
    for block in re.split(r'\n\s*\n', text.strip()):
        lines = [line.rstrip() for line in block.splitlines() if line.strip()]
        while lines and lines[0].lstrip().startswith('#'):
            head = lines.pop(0).strip()
            level = min(len(head) - len(head.lstrip('#')) + 1, 4)
            title = _inline(head.lstrip('#').strip())
            out.append(f'<h{level} class="series-md-h">{title}</h{level}>')
        if not lines:
            continue
        if all(_LIST_ITEM.match(line) for line in lines):
            tag = 'ol' if re.match(r'\s*\d+\.', lines[0]) else 'ul'
            items = ''.join('<li>' + _inline(_LIST_ITEM.sub('', line)) + '</li>' for line in lines)
            out.append(f'<{tag}>{items}</{tag}>')
        else:
            out.append('<p>' + _inline(' '.join(line.strip() for line in lines)) + '</p>')
    return '\n'.join(out)


def course_status(root, learner, entry, state):
    """What a card can say about one course, from enrollment and its inventory."""
    workspace = root / learner / 'courses' / entry['course_id']
    built = total = 0
    if (workspace / 'course.json').is_file():
        try:
            rows = inventory(workspace)['topics']
            total, built = len(rows), sum(1 for row in rows if row['complete'])
        except (OSError, ValueError, json.JSONDecodeError):
            pass
    portal = (workspace / 'portal' / 'index.html').is_file()
    ready = state != series_lib.UNSTARTED and total > 0 and built == total and portal
    if ready:
        note = 'Ready'
    elif total:
        note = f'Being built: {built}/{total} lessons written'
    elif state != series_lib.UNSTARTED:
        note = 'Being designed'
    else:
        note = 'Not built yet: run /demiurge-continue to build it'
    return {'workspace': workspace, 'state': state, 'built': built, 'total': total,
            'portal': portal, 'ready': ready, 'note': note}


def _card(index, role, entry, status, href):
    facts = [] if role == 'overview' else ['Best taken after the overview course']
    if role == 'overview':
        facts.append(f"{entry['chapters']} chapters × {entry['lessons_per_chapter']} "
                     'lessons per chapter')
    if entry.get('branches'):
        facts.append('Covers: ' + ', '.join(b.replace('_', ' ') for b in entry['branches']))
    if status['total']:
        facts.append(f"{status['built']}/{status['total']} lessons written")
    if href:
        action = f'<a class="series-open" href="{esc(href)}">Open course &#8594;</a>'
    elif status['ready']:
        action = ('<span class="series-wait">Built. Open it with serve_course.py '
                  + esc(str(status['workspace'])) + '</span>')
    else:
        action = '<span class="series-wait">' + esc(status['note']) + '</span>'
    label = 'Start here' if role == 'overview' else 'Aspect course'
    goal = ('<p class="series-goal">' + esc(entry['goal']) + '</p>') if entry.get('goal') else ''
    extra = ' series-card-open' if href else ''
    return (f'<li class="series-card{extra}"><span class="series-num">{index:02d}</span>'
            f'<div class="series-card-body"><p class="series-role">{label}</p>'
            '<h3>' + esc(entry['title']) + '</h3>' + goal
            + ''.join('<p class="series-fact">' + esc(fact) + '</p>' for fact in facts)
            + action + '</div></li>')


_CSS = """
.series-hero{padding:48px 0 24px;max-width:960px;margin:0 auto}
.series-hero h1{font-family:var(--title-font);font-size:clamp(36px,6vw,64px);margin:.2em 0}
.series-kicker,.series-role{font-family:var(--title-font);text-transform:uppercase;letter-spacing:.12em;font-size:12px;margin:0}
.series-map,.series-courses{max-width:960px;margin:0 auto 40px}
.series-map p,.series-map li{font-size:17px;line-height:1.6}
.series-list{list-style:none;padding:0;display:grid;gap:16px}
.series-card{display:flex;gap:20px;padding:20px 24px;border:1px solid var(--divider);border-radius:6px}
.series-card-open{border-width:2px}
.series-num{font-family:var(--mono-font);font-size:20px;opacity:.7}
.series-card h3{margin:.2em 0 .4em;font-size:22px}
.series-goal{margin:0 0 .5em}
.series-fact{margin:.15em 0;font-size:14px}
.series-open{display:inline-block;margin-top:.8em;padding:8px 14px;background:var(--teal);color:var(--paper);text-decoration:none;font-weight:600;border-radius:4px}
.series-open:focus-visible{outline:3px solid var(--ink);outline-offset:2px}
.series-wait{display:inline-block;margin-top:.8em;font-size:14px;font-style:italic}
"""


def build_page(series_path, href_for, draft=False):
    """Return (series, html). Without `draft`, the overview course must be built."""
    series_path = Path(series_path)
    plan = series_lib.load(series_path)
    overview_md = series_lib.validate_overview(series_path).read_text(encoding='utf-8')
    root, learner = identity(series_path)
    try:
        enrollments, _ = series_lib._enrollments(root, learner)
    except (OSError, ValueError):
        enrollments = {}
    states = series_lib.course_states(plan, enrollments)
    overview = plan['overview']
    first = course_status(root, learner, overview, states[overview['course_id']])
    rows = [(row, course_status(root, learner, row, row['state']))
            for row in series_lib.aspect_view(plan, enrollments)]
    unready = [f"{entry['course_id']} ({status['note']})"
               for entry, status in [(overview, first)] + rows if not status['ready']]
    if not draft and unready:
        raise ValueError(
            'a series is built whole, and these courses are not ready: ' + ', '.join(unready)
            + '. Enroll every course, build every lesson (lesson_inventory.py), and render '
            'each with render_viewer.py before handing over the series page')
    cards = [_card(1, 'overview', overview, first,
                   href_for(overview['course_id']) if first['ready'] else None)]
    for index, (row, status) in enumerate(rows, start=2):
        cards.append(_card(index, 'aspect', row, status,
                           href_for(row['course_id']) if status['ready'] else None))
    depth = f" · {plan['depth']}" if plan.get('depth') else ''
    body = (
        '<header class="topbar"><div class="topbar-inner">'
        f'<a class="demiurge-logo" href="#" aria-label="Demiurge home">{logo_img()}</a>'
        '<div class="topbar-tools">' + theme_picker() + '</div></div></header>'
        '<main class="series-page">'
        '<section class="series-hero"><p class="series-kicker">Series' + esc(depth)
        + f" · {plan['course_count']} courses</p><h1>" + esc(plan['title']) + '</h1>'
        '<p>' + esc(plan['topic']) + '</p></section>'
        '<section class="series-map"><h2 class="sec">The map</h2>' + markdown_html(overview_md)
        + '</section><section class="series-courses"><h2 class="sec">Courses</h2>'
        '<ol class="series-list">' + ''.join(cards) + '</ol></section>'
        '</main><div class="footer">Demiurge · learn, practice, and revisit</div>'
        f'<style>{_CSS}</style>')
    template = TEMPLATE.read_text()
    if BODY_START not in template or BODY_END not in template:
        raise ValueError(f'Template {TEMPLATE} is missing its content markers')
    head, remainder = template.split(BODY_START, 1)
    _, tail = remainder.split(BODY_END, 1)
    head = head.replace('<title>course-viewer</title>',
                        '<title>' + esc(plan['title']) + '</title>', 1)
    return plan, head + body + tail


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('series', type=Path, help='learners/<learner>/series/<id>.json')
    parser.add_argument('--out', type=Path,
                        help='default: learners/<learner>/series/<id>/index.html')
    parser.add_argument('--draft', action='store_true',
                        help='render even while some course in the series is unfinished')
    args = parser.parse_args()
    try:
        plan, page = build_page(args.series, static_course_href, draft=args.draft)
        out = args.out or static_page(args.series)
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(VENDOR, out.parent / 'assets', dirs_exist_ok=True)
        out.write_text(page, encoding='utf-8')
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        parser.exit(1, f'Series render failed: {exc}\n')
    print(f"Rendered series {plan['title']} -> {out}")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
