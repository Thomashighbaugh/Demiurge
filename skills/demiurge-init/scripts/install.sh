#!/usr/bin/env bash
# Install Demiurge into a workspace you own, outside this checkout.
#
#   curl -fsSL https://raw.githubusercontent.com/Thomashighbaugh/Demiurge/main/skills/demiurge-init/scripts/install.sh \
#     | bash -s -- ~/Demiurge-workspace
#
# The script clones the harness once under $DEMIURGE_HOME, then creates the
# workspace: skills and references point at the clone, and the slash commands
# land in <target>/.opencode/commands so they exist only in that workspace.
set -euo pipefail

TARGET="${1:-}"
if [[ -z "$TARGET" ]]; then
	echo "usage: install.sh <target-directory> [--force]" >&2
	exit 2
fi
shift || true

FORCE=""
GITFLAG=""
for arg in "$@"; do
	case "$arg" in
	--force) FORCE="--force" ;;
	--git) GITFLAG="--git" ;;
	*)
		echo "unknown option: $arg" >&2
		exit 2
		;;
	esac
done

command -v git >/dev/null 2>&1 || {
	echo "git is required" >&2
	exit 1
}
command -v python3 >/dev/null 2>&1 || {
	echo "python3 is required" >&2
	exit 1
}

REPO_URL="${DEMIURGE_REPO_URL:-https://github.com/Thomashighbaugh/Demiurge.git}"
REF="${DEMIURGE_REF:-main}"
BASE="${DEMIURGE_HOME:-$HOME/.local/share/demiurge}"
REPO="$BASE/repo"

mkdir -p "$BASE"
if [[ ! -d "$REPO/.git" ]]; then
	echo "Cloning Demiurge into $REPO"
	git clone --depth 1 --branch "$REF" "$REPO_URL" "$REPO"
else
	echo "Updating $REPO"
	git -C "$REPO" fetch --depth 1 origin "$REF"
	git -C "$REPO" checkout -f --detach "origin/$REF"
fi

python3 "$REPO/skills/demiurge-init/scripts/init_workspace.py" \
	--repo "$REPO" --target "$TARGET" $FORCE $GITFLAG

# Re-lock the workspace flake so nix develop uses the harness we just updated.
rm -f "$TARGET/flake.lock"

echo
echo "Workspace ready: $TARGET"
if command -v nix >/dev/null 2>&1; then
	echo "Environment: cd $(printf '%q' "$TARGET") && nix develop    # then run opencode"
else
	echo "Environment: install Nix, then run 'nix develop' in the workspace; or install python3 and ffmpeg yourself"
fi
if [[ -z "$GITFLAG" ]]; then
	echo "Version control: none by default. Run 'git init' in the workspace for your own history."
fi
if command -v opencode2 >/dev/null 2>&1; then
	echo "Reloading OpenCode so it discovers $TARGET"
	opencode2 reload >/dev/null 2>&1 || true
elif command -v opencode >/dev/null 2>&1; then
	opencode reload >/dev/null 2>&1 || true
fi
echo "Start it with:  cd $(printf '%q' "$TARGET") && opencode"
echo "Then run:       /demiurge-teach <what you want to learn>"
