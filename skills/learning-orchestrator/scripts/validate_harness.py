#!/usr/bin/env python3
"""Check Demiurge's skill entry points, local links, Python syntax, and example courses."""
import ast
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'skills/course-design/scripts'))
sys.path.insert(0, str(ROOT / 'skills/subject/scripts'))
from course_contract import SUBJECTS, TEACHERS, validate_course
from lesson_contract import validate_lesson
from subject_catalog import validate_catalog


def validate_host_surfaces(errors):
    """OpenCode is the supported host. Refuse manifests that only another host reads."""
    legacy = ('.claude-plugin', '.codex-plugin', '.cursor-plugin', '.agents', '.cursor', '.mcp.json',
              '.codexignore')
    for name in legacy:
        if (ROOT / name).exists():
            errors.append(f'{name}: host-specific surface has no OpenCode reader; use opencode.jsonc')


def validate_opencode(errors):
    config_path = ROOT / 'opencode.jsonc'
    try:
        text = re.sub(r'^\s*//.*$', '', config_path.read_text(), flags=re.M)
        config = json.loads(text)
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f'opencode.jsonc: {exc}')
        return
    if './skills' not in (config.get('skills') or []):
        errors.append("opencode.jsonc: skills must include './skills'")
    servers = (config.get('mcp') or {}).get('servers') or {}
    for name in ('khan-academy', 'excalidraw', 'pinepaper'):
        if name not in servers:
            errors.append(f'opencode.jsonc: missing MCP server {name}')
    for name, server in servers.items():
        kind = server.get('type')
        if kind == 'local' and not server.get('command'):
            errors.append(f'opencode.jsonc: {name} local server needs command')
        if kind == 'remote' and not server.get('url'):
            errors.append(f'opencode.jsonc: {name} remote server needs url')


def validate():
    errors = []
    skills = sorted((ROOT / 'skills').glob('*/SKILL.md'))
    expected = ('course-design', 'course-viewer', 'excalidraw', 'demiurge-init', 'jsxgraph', 'khan-academy',
                'learner-tracking', 'learning-orchestrator', 'lesson-design', 'manim-voice-animation',
                'pdf', 'pinepaper', 'semantic-tree', 'subject')
    found = {path.parent.name for path in skills}
    # A compatibility entry may route older invocations to the orchestrator.
    optional = {'learning'}
    if set(expected) - found or found - set(expected) - optional:
        errors.append(f'Expected skills {sorted(expected)}; found {sorted(found)}')
    for path in skills:
        text = path.read_text()
        parts = text.split('---', 2)
        if len(parts) < 3 or parts[0].strip():
            errors.append(f'{path.relative_to(ROOT)}: missing YAML frontmatter')
        elif not all(re.search(rf'^{field}:\s*\S', parts[1], re.M) for field in ('name', 'description')):
            errors.append(f'{path.relative_to(ROOT)}: missing skill name/description')
        else:
            name = re.search(r'^name:\s*(\S+)', parts[1], re.M)
            if not name or name.group(1) != path.parent.name:
                errors.append(f'{path.relative_to(ROOT)}: frontmatter name must match folder')
    for required in (
        ('skills/learning-orchestrator/SKILL.md', 'Do you want to see the course now?'),
        ('skills/course-design/SKILL.md', 'Do you want to see the course now?'),
        ('skills/course-design/SKILL.md', 'Do not stop at'),
        ('skills/course-viewer/SKILL.md', '--outline-only'),
        ('skills/learner-tracking/SKILL.md', 'Never render lessons, viewer pages'),
        ('skills/lesson-design/SKILL.md', 'Choose the block type while drafting'),
        ('skills/lesson-design/SKILL.md', 'Only the coordinator'),
        ('skills/course-design/SKILL.md', 'The first topic of the first chapter is always a broad overview'),
        ('skills/course-design/SKILL.md', '## Series of courses'),
        ('skills/course-design/SKILL.md', '## Decompose the subject first'),
        ('skills/lesson-design/SKILL.md', '## First lesson of a course'),
        ('skills/lesson-design/SKILL.md', 'Identify the lesson\'s keywords before you finish drafting'),
    ):
        path = ROOT / required[0]
        if path.is_file() and required[1] not in path.read_text():
            errors.append(f'{required[0]}: missing required workflow sentence')
    for subject in SUBJECTS:
        path = ROOT / f'skills/subject/subjects/{subject}.md'
        if not path.is_file():
            errors.append(f'Missing {path.relative_to(ROOT)}')
    for teacher in TEACHERS:
        path = ROOT / f'teachers/{teacher}/SOUL.md'
        if not path.is_file():
            errors.append(f'Missing {path.relative_to(ROOT)}')
    try:
        validate_catalog()
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors.append(f'Subject discovery map: {exc}')
    documents = [ROOT/'README.md', ROOT/'AGENTS.md'] + list((ROOT/'skills').rglob('*.md'))
    for path in documents:
        for target in re.findall(r'(?<!!)\[[^\]]+\]\(([^)]+)\)', path.read_text()):
            target = target.split(' "')[0].strip('<>')
            if urlparse(target).scheme or target.startswith('#') or '<' in target:
                continue
            target = unquote(target.split('#')[0])
            if target and not (path.parent / target).exists():
                errors.append(f'{path.relative_to(ROOT)}: missing local link {target}')
    for folder in ('skills', 'examples', 'tests'):
        for path in (ROOT / folder).rglob('*.py'):
            try: ast.parse(path.read_text(), filename=str(path))
            except SyntaxError as exc: errors.append(f'{path.relative_to(ROOT)}: {exc}')
    example_courses = list((ROOT/'examples/courses').glob('*/course.json'))
    example_lessons = list((ROOT/'examples/courses').glob('*/lessons/*.json'))
    for path in example_courses:
        try:
            raw_course = json.loads(path.read_text())
            plan = validate_course(raw_course)
            if raw_course.get('schema_version') != 2 or plan['schema_version'] != 2:
                errors.append(f'{path.relative_to(ROOT)}: example must use schema version 2')
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            errors.append(f'{path.relative_to(ROOT)}: {exc}')
    for path in example_lessons:
        try:
            course_path = path.parents[1] / 'course.json'
            plan = validate_course(json.loads(course_path.read_text()))
            validate_lesson(json.loads(path.read_text()), plan)
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            errors.append(f'{path.relative_to(ROOT)}: {exc}')
    if (ROOT/'scripts').exists():
        errors.append('Scripts must live inside their owning skill; root scripts/ exists')
    validate_host_surfaces(errors)
    validate_opencode(errors)
    if errors:
        print('\n'.join(errors), file=sys.stderr)
        return 1
    print(f'Validated {len(skills)} skills, {len(SUBJECTS)} subjects, {len(TEACHERS)} teachers, '
          f'links, Python syntax, {len(example_courses)} example version-2 courses, '
          f'and {len(example_lessons)} example composed lessons.')
    return 0


if __name__ == '__main__':
    raise SystemExit(validate())
