#!/usr/bin/env python3
"""Export or import one learner as a versioned, hash-checked JSON bundle.

Text records only: state, course plans, lessons, manifests, and interaction
records. Media files stay on disk and are reported, not embedded.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
SCHEMA_VERSION = 1
TEXT_SUFFIXES = {'.json', '.md'}
MAX_FILE_BYTES = 2_000_000


def _digest(files: dict[str, str]) -> str:
    hasher = hashlib.sha256()
    for name in sorted(files):
        hasher.update(name.encode('utf-8'))
        hasher.update(b'\0')
        hasher.update(files[name].encode('utf-8'))
        hasher.update(b'\0')
    return hasher.hexdigest()


def export_bundle(root: Path, learner: str, output: Path) -> dict:
    root = Path(root)
    source = root / learner
    if not (source / 'state.json').is_file():
        raise FileNotFoundError(f'No learner record at {source}')
    files: dict[str, str] = {}
    media = []
    for path in sorted(source.rglob('*')):
        if not path.is_file():
            continue
        relative = path.relative_to(source)
        if path.suffix not in TEXT_SUFFIXES:
            media.append(str(relative))
            continue
        if path.stat().st_size > MAX_FILE_BYTES:
            media.append(str(relative))
            continue
        files[str(relative)] = path.read_text()
    payload = {
        'schema_version': SCHEMA_VERSION,
        'learner': learner,
        'exported_at': datetime.now(timezone.utc).replace(microsecond=0).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'files': files,
        'not_embedded': media,
        'sha256': _digest(files),
    }
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False) + '\n')
    return payload


def import_bundle(bundle_path: Path, root: Path, force: bool = False) -> dict:
    data = json.loads(Path(bundle_path).read_text())
    if data.get('schema_version') != SCHEMA_VERSION:
        raise ValueError(f'Unsupported bundle schema: {data.get("schema_version")!r}')
    files = data.get('files')
    if not isinstance(files, dict) or not all(isinstance(v, str) for v in files.values()):
        raise ValueError('Bundle files must be a string map')
    if _digest(files) != data.get('sha256'):
        raise ValueError('Bundle hash mismatch; the file changed after export')
    learner = data.get('learner')
    if not isinstance(learner, str) or not learner or '/' in learner or learner.startswith('.'):
        raise ValueError('Bundle learner name is invalid')
    if 'state.json' not in files:
        raise ValueError('Bundle has no learner state')
    target = Path(root).resolve() / learner
    if target.exists() and any(target.iterdir()) and not force:
        raise ValueError(f'{target} already has records; pass --force to replace them')
    for name, text in files.items():
        destination = (target / name).resolve()
        if target.resolve() not in destination.parents:
            raise ValueError(f'Bundle path escapes the learner folder: {name}')
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(text)
    return {'learner': learner, 'files': len(files), 'not_embedded': data.get('not_embedded', [])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path.cwd() / 'learners')
    sub = parser.add_subparsers(dest='command', required=True)
    export = sub.add_parser('export')
    export.add_argument('learner')
    export.add_argument('output', type=Path)
    imp = sub.add_parser('import')
    imp.add_argument('bundle', type=Path)
    imp.add_argument('--force', action='store_true')
    args = parser.parse_args()
    try:
        if args.command == 'export':
            result = export_bundle(args.root, args.learner, args.output)
            print(f'Exported {len(result["files"])} files; {len(result["not_embedded"])} media files stay on disk')
        else:
            result = import_bundle(args.bundle, args.root, args.force)
            print(f'Imported {result["files"]} files for {result["learner"]}')
            if result['not_embedded']:
                print('Not embedded (copy separately): ' + ', '.join(result['not_embedded'][:5]))
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        parser.exit(1, f'Bundle error: {exc}\n')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
