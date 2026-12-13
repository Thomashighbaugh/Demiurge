#!/usr/bin/env python3
"""Serve one local course with persisted exercise attempts and explicit answer reveal."""
import argparse
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import mimetypes
from pathlib import Path
import re
import secrets
import shutil
import sys
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'skills/course-design/scripts'))
from artifact_manifest import read_manifest, ready_artifacts
from course_workspace import read_plan
from portal_interactions import exercise_state, reveal_solution, submit_attempt, save_draft, create_question
from portal_views import read_questions, _public_question
from render_viewer import build_portal_view, render_rich_text, require_current_lesson, series_page_href

_API = re.compile(r'/api/exercises/([a-z0-9]+(?:-[a-z0-9]+)*)(?:/(attempts|reveal|draft))?')

_NOTES = re.compile(r'/api/notes/([a-z0-9]+(?:-[a-z0-9]+)*)')
_COURSE_PREFIX = re.compile(r'/courses/([a-z0-9]+(?:-[a-z0-9]+)*)(/.*)?')


class CourseHandler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def route(self, path):
        """Pick this request's course; series mode serves every built course."""
        self.workspace = self.server.workspace
        self.api_base = ''
        courses = getattr(self.server, 'courses', None) or {}
        match = _COURSE_PREFIX.fullmatch(path)
        if match and match[1] in courses:
            self.workspace = courses[match[1]]
            self.api_base = f'/courses/{match[1]}'
            return match[2] or '/'
        return path

    def send_bytes(self, status, content, mime='application/json; charset=utf-8'):
        self.send_response(status)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(content)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.end_headers()
        self.wfile.write(content)

    def send_json(self, status, data):
        self.send_bytes(status, json.dumps(data, ensure_ascii=False).encode())

    def allowed(self, api=False):
        host = f'127.0.0.1:{self.server.server_port}'
        if self.headers.get('Host') != host:
            self.send_json(403, {'error': 'Open the course through its local viewer URL.'})
            return False
        origin = self.headers.get('Origin')
        if origin is not None and origin != f'http://{host}':
            self.send_json(403, {'error': 'Cross-origin requests are not accepted.'})
            return False
        if api and not secrets.compare_digest(self.headers.get('X-Demiurge-Session', ''),
                                               self.server.session_token):
            self.send_json(403, {'error': 'Reload the course page to reconnect.'})
            return False
        return True

    def do_GET(self):
        path = self.route(unquote(urlsplit(self.path).path))
        match = _API.fullmatch(path)
        if not self.allowed(api=path.startswith('/api/')):
            return
        try:
            if path == '/api/review':
                from lesson_review import build_review_context
                self.send_json(200, build_review_context(self.workspace)['continuation'])
                return
            if path == '/api/questions':
                self.send_json(200, {'questions': read_questions(self.workspace)})
                return
            if match and match[2] is None:
                self.send_json(200, exercise_state(self.workspace, match[1]))
                return
            series = getattr(self.server, 'series', None)
            if series and not self.api_base and path in ('/', '/index.html'):
                page = series_page_html(series, self.server.courses)
                meta = f'<meta name="demiurge-session" content="{self.server.session_token}">'
                self.send_bytes(200, page.replace('</head>', meta + '</head>', 1).encode(),
                                'text/html; charset=utf-8')
                return
            if path in ('/', '/portal/', '/portal/index.html'):
                plan = read_plan(self.workspace)
                require_current_lesson(build_portal_view(self.workspace, {}), plan)
                page = (self.workspace / 'portal/index.html').read_text()
                block = plan.get('series')
                if series and isinstance(block, dict) and block.get('id'):
                    page = page.replace(f'href="{series_page_href(block["id"])}"',
                                        'href="/"')
                meta = f'<meta name="demiurge-session" content="{self.server.session_token}">'
                if self.api_base:
                    meta += f'<meta name="demiurge-api-base" content="{self.api_base}">'
                self.send_bytes(200, page.replace('</head>', meta + '</head>', 1).encode(),
                                'text/html; charset=utf-8')
                return
            # Never expose course JSON, lesson answers, submissions, or directory listings.
            manifest = read_manifest(self.workspace)
            permitted = {item['location']['path'] for item in ready_artifacts(manifest)
                         if 'path' in item.get('location', {})}
            vendor = Path(__file__).resolve().parents[1] / 'references' / 'vendor'
            permitted.update('portal/assets/' + str(asset.relative_to(vendor))
                             for asset in vendor.rglob('*') if asset.is_file())
            relative = path.removeprefix('/')
            if relative not in permitted:
                self.send_json(404, {'error': 'Not found.'})
                return
            target = self.workspace / relative
            if (not target.is_file() or target.is_symlink()
                    or any(parent.is_symlink() for parent in target.parents)
                    or not target.resolve().is_relative_to(self.workspace)):
                self.send_json(404, {'error': 'Not found.'})
                return
            self.send_response(200)
            self.send_header('Content-Type', mimetypes.guess_type(target.name)[0] or 'application/octet-stream')
            self.send_header('Content-Length', str(target.stat().st_size))
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.end_headers()
            with target.open('rb') as source:
                shutil.copyfileobj(source, self.wfile)
        except (ValueError, OSError) as exc:
            self.send_json(400, {'error': str(exc)})

    def send_pdf(self, content):
        self.send_response(200)
        self.send_header('Content-Type', 'application/pdf')
        self.send_header('Content-Disposition', 'attachment; filename="lesson.pdf"')
        self.send_header('Content-Length', str(len(content)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(content)

    def handout_bytes(self):
        import subprocess
        import tempfile
        workspace = self.workspace
        plan = read_plan(workspace)
        topic_id = plan['current']['topic_id']
        lesson_path = None
        for path in sorted((workspace / 'lessons').glob('*.json')):
            data = json.loads(path.read_text())
            if data.get('topic_id') == topic_id and data.get('publication') == 'ready':
                lesson_path = path
                break
        if lesson_path is None:
            raise ValueError('No ready lesson to export')
        script = ROOT / 'skills/pdf/scripts/build_pdf.py'
        if not script.is_file():
            raise ValueError('PDF skill is not available in this checkout')
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / 'handout.pdf'
            result = subprocess.run([sys.executable, str(script), str(lesson_path), '-o', str(output)],
                                    capture_output=True, text=True, timeout=120)
            if result.returncode:
                detail = (result.stderr or result.stdout).strip().splitlines()
                raise ValueError(detail[-1] if detail else 'PDF build failed')
            return output.read_bytes()

    def do_POST(self):
        if not self.allowed(api=True):
            return
        path = self.route(urlsplit(self.path).path)
        if path == '/api/handout':
            try:
                self.send_pdf(self.handout_bytes())
            except (OSError, ValueError) as exc:
                self.send_json(400, {'error': str(exc)})
            return
        notes = _NOTES.fullmatch(path)
        if notes:
            try:
                self.send_json(200, save_notes(self.workspace, notes[1]))
            except (OSError, ValueError) as exc:
                self.send_json(400, {'error': str(exc)})
            return
        match = _API.fullmatch(path)
        if path != '/api/questions' and (not match or match[2] not in ('attempts', 'reveal', 'draft')):
            self.send_json(404, {'error': 'Not found.'})
            return
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 < length <= 250_000:
                raise ValueError('Request body is missing or too large.')
            if self.headers.get_content_type() != 'application/json':
                raise ValueError('Expected a JSON request.')
            payload = json.loads(self.rfile.read(length))
            if not isinstance(payload, dict):
                raise ValueError('Expected a JSON object.')
            if path == '/api/questions':
                self.send_json(200, _public_question(create_question(self.workspace, payload)))
                return
            if match[2] in ('attempts', 'draft'):
                lesson_version = payload.get('lesson_fingerprint')
                if not isinstance(lesson_version, str) or not re.fullmatch('[0-9a-f]{64}', lesson_version):
                    raise ValueError('Lesson version missing; re-render and reload the course before saving.')
                version = payload.get('exercise_fingerprint')
                if not isinstance(version, str) or not re.fullmatch('[0-9a-f]{64}', version):
                    raise ValueError('Exercise version missing; re-render and reload the course before saving.')
                if match[2] == 'draft':
                    if type(payload.get('revision')) is not int:
                        raise ValueError('Draft revision is required.')
                    result = save_draft(self.workspace, match[1], payload.get('response'),
                        payload['revision'], version, lesson_version, payload.get('base_attempt_id'))
                    self.send_json(200, result)
                    return
                result = submit_attempt(self.workspace, match[1], payload.get('response'),
                                        payload.get('attempt_id'), version, lesson_version,
                                        payload.get('draft_revision'), payload.get('elapsed_seconds'))
                self.send_json(200, {key: result[key] for key in (
                    'id', 'exercise_id', 'response', 'submitted_at', 'status', 'feedback')})
            else:
                result = reveal_solution(self.workspace, match[1], payload.get('attempt_id'))
                result['html'] = render_rich_text(result['solution'])
                self.send_json(200, result)
        except (ValueError, OSError) as exc:
            self.send_json(400, {'error': str(exc)})


def save_notes(workspace, lesson_id):
    """Write a ready lesson's notes to lessons/<lesson-id>/notes.md and return them."""
    from lesson_notes import write_notes
    from portal_views import ready_lessons
    workspace = Path(workspace)
    plan = read_plan(workspace)
    lesson = next((item for item in ready_lessons(workspace, plan) if item['id'] == lesson_id), None)
    if lesson is None:
        raise ValueError('No ready lesson with that id.')
    path, markdown = write_notes(workspace, lesson, plan.get('sources', {}))
    return {'path': str(path.relative_to(workspace.parent.parent)), 'markdown': markdown}


def series_courses(series):
    """Every course of the series with a rendered page and a ready current lesson."""
    from render_series import identity
    import series as series_lib
    plan = series_lib.load(series)
    root, learner = identity(series)
    courses = {}
    for entry in [plan['overview']] + plan['aspects']:
        workspace = (root / learner / 'courses' / entry['course_id']).resolve()
        if not (workspace / 'portal/index.html').is_file():
            continue
        try:
            require_current_lesson(build_portal_view(workspace, {}), read_plan(workspace))
        except (OSError, ValueError):
            continue
        courses[entry['course_id']] = workspace
    return courses


def series_page_html(series, courses):
    """The series page with each served course linked under /courses/<id>/portal/."""
    from render_series import build_page
    _, page = build_page(series, lambda course_id: (
        f'/courses/{course_id}/portal/' if course_id in courses else None))
    return page


def create_server(workspace, port=8080, series=None):
    workspace = Path(workspace).resolve()
    plan = read_plan(workspace)
    require_current_lesson(build_portal_view(workspace, {}), plan)
    series = Path(series).resolve() if series else None
    courses = series_courses(series) if series else {}
    if series:
        series_page_html(series, courses)  # fail before binding if the series is not built
    server = HTTPServer(('127.0.0.1', port), CourseHandler)
    server.workspace = workspace
    server.series = series
    server.courses = courses
    server.session_token = secrets.token_urlsafe(32)
    return server


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workspace', type=Path)
    parser.add_argument('--port', type=int, default=8080)
    parser.add_argument('--series', type=Path,
                        help='series.json: serve its course list at / and the course at /portal/')
    args = parser.parse_args()
    with create_server(args.workspace, args.port, args.series) as server:
        if args.series:
            print(f'Series: http://127.0.0.1:{server.server_port}/', flush=True)
        print(f'Course viewer: http://127.0.0.1:{server.server_port}/portal/', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
