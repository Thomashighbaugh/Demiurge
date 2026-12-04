#!/usr/bin/env python3
"""Create a Demiurge workspace outside the checkout: data here, tooling there."""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]


def _is_harness_copy(target: Path) -> bool:
    """True when the target is a real copy of the checkout, not an installed workspace."""
    skills = target / 'skills'
    return bool((target / '.git').exists() and not skills.is_symlink()
                and (skills / 'learning-orchestrator/SKILL.md').is_file()
                and (target / 'AGENTS.md').is_file())


def _harness_config(repo: Path) -> dict:
    """Read the harness config so the workspace inherits its servers and guards."""
    path = repo / 'opencode.jsonc'
    if not path.is_file():
        return {}
    try:
        text = re.sub(r'^\s*//.*$', '', path.read_text(), flags=re.M)
        data = json.loads(text)
    except (OSError, json.JSONDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


def init_workspace(repo: Path, target: Path, force: bool = False, write: bool = True,
                   git_init: bool = False) -> dict:
    repo = repo.resolve()
    target = target.expanduser().resolve()
    for required in (repo / 'AGENTS.md', repo / 'skills/learning-orchestrator/SKILL.md'):
        if not required.is_file():
            raise ValueError(f'{repo} is not a Demiurge checkout: missing {required.relative_to(repo)}')
    if target == repo or repo in target.parents:
        raise ValueError('Workspace must be outside the checkout; otherwise learner data re-enters the git tree')
    config = {
        '$schema': 'https://opencode.ai/config.json',
        'skills': [str(repo / 'skills')],
        'references': {
            'demiurge': {
                'path': str(repo),
                'description': 'Demiurge harness source: teachers, references, and scripts',
            },
        },
        'instructions': [str(repo / 'AGENTS.md')],
    }
    # Without this, the workspace has skills but no MCP servers, so diagrams fall
    # back to hand-authored SVG. Permissions and watcher travels with them.
    harness = _harness_config(repo)
    for key in ('mcp', 'permissions', 'watcher'):
        if key in harness:
            config[key] = harness[key]
    config_path = target / 'opencode.jsonc'
    if config_path.exists() and not force:
        raise ValueError(f'{config_path} already exists; pass --force to replace it')
    if write:
        target.mkdir(parents=True, exist_ok=True)
        notes = []
        if _is_harness_copy(target):
            shutil.rmtree(target / '.git')
            notes.append('Removed the inherited harness .git directory')
        for folder in ('learners', 'courses'):
            (target / folder).mkdir(exist_ok=True)
        # The commands and skills address `skills/...` relative to the workspace
        # root, so link the harness in rather than duplicating it.
        for name in ('skills', 'teachers'):
            link = target / name
            if not link.exists() and not link.is_symlink():
                link.symlink_to(repo / name, target_is_directory=True)
        agents_md = target / 'AGENTS.md'
        if not agents_md.exists() and not agents_md.is_symlink():
            agents_md.symlink_to(repo / 'AGENTS.md')
        for source_dir, name in ((repo / '.opencode/commands', 'commands'),
                                 (repo / '.opencode/agents', 'agents')):
            if source_dir.is_dir():
                destination = target / '.opencode' / name
                destination.mkdir(parents=True, exist_ok=True)
                for source in sorted(source_dir.glob('*.md')):
                    (destination / source.name).write_text(source.read_text())
        (target / '.gitignore').write_text(
            'learners/\ncourses/\noutput/\nmedia/\naudio_out/\n.opencode/state/\n')
        flake = target / 'flake.nix'
        if not flake.exists():
            flake.write_text(
                '{\n'
                '  description = "Demiurge workspace environment";\n'
                f'  inputs.demiurge.url = "path:{repo}";\n'
                '  outputs = { self, demiurge }: {\n'
                '    devShells = demiurge.devShells;\n'
                '  };\n'
                '}\n')
        if git_init and not (target / '.git').exists():
            subprocess.run(['git', 'init', '-q', str(target)], check=True)
            notes.append('Initialised an empty git repository')
        vcs_note = (
            'Version control: this workspace is a git repository. `learners/`, `courses/`, '
            'and `.opencode/state/` are already ignored.\n\n'
            if (target / '.git').exists() else
            'Version control: this directory is not a git repository. Run `git init` here to '
            'keep your own history; `learners/`, `courses/`, and `.opencode/state/` are '
            'already ignored.\n\n')
        (target / 'README.md').write_text(
            '# Demiurge workspace\n\n'
            'Learner records live in `learners/`; course plans live in `courses/`.\n'
            f'The harness itself stays in `{repo}`, linked here as `skills/`, `teachers/`, '
            'and `AGENTS.md`.\n\n'
            'Environment: run `nix develop` in this directory before starting OpenCode to get '
            'Python, ffmpeg, Node, Chrome, and `opencode2`; an interactive shell returns you to '
            'your login shell (`flake.nix` delegates to '
            f'`{repo}`). Without Nix, install `python3` and `ffmpeg` '
            'yourself.\n\n'
            + vcs_note +
            'Start OpenCode in this directory and run `/demiurge-teach <topic>`.\n\n'
            'If OpenCode opens here without the `/demiurge-*` commands, run '
            '`opencode2 reload` or `opencode2 service restart` once: a background '
            'service started before this directory existed can keep the location it '
            'first resolved.\n')
        config_path.write_text(json.dumps(config, indent=2) + '\n')
    return {'target': str(target), 'config': config, 'repo': str(repo),
            'notes': notes if write else []}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=ROOT)
    parser.add_argument('--target', type=Path, default=Path.home() / 'Demiurge')
    parser.add_argument('--force', action='store_true', help='Replace an existing opencode.jsonc')
    parser.add_argument('--git', dest='git_init', action='store_true',
                        help='Initialise an empty git repository in the workspace')
    parser.add_argument('--print', dest='print_only', action='store_true', help='Show the config without writing')
    args = parser.parse_args()
    try:
        result = init_workspace(args.repo, args.target, args.force, write=not args.print_only,
                                git_init=args.git_init)
    except (OSError, ValueError) as exc:
        parser.exit(1, f'Workspace setup failed: {exc}\n')
    if args.print_only:
        print(json.dumps(result['config'], indent=2))
        return
    print(f'Workspace: {result["target"]}')
    print(f'Harness:   {result["repo"]}')
    commands = Path(result["target"]) / '.opencode/commands'
    count = len(list(commands.glob('*.md'))) if commands.is_dir() else 0
    print(f'Commands:  {count} in .opencode/commands')
    print(f'Skills:    skills -> {result["repo"]}/skills')
    for note in result.get('notes') or []:
        print(f'Note:      {note}')
    print('Next: cd there, run opencode, then /demiurge-teach <topic>.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
