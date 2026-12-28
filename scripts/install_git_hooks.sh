#!/usr/bin/env bash
# Install the privacy pre-commit hook and the self-test pre-push hook.
# Changes only this repository's own hooks folder, never global git config.
#
# Usage: bash scripts/install_git_hooks.sh
set -euo pipefail

fail() { printf 'ERROR: %s\n' "$1" >&2; exit 2; }

command -v git >/dev/null 2>&1 || fail "git is not installed or not on PATH."
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
cd "$root"
top="$(git rev-parse --show-toplevel 2>/dev/null)" || fail "Not a git repository. Run: git init"
top="$(cd "$top" && pwd -P)"
[ "$top" = "$root" ] || fail "seo-lead-os must be the top level of its own git repository."

# A shared core.hooksPath points outside this repository. Never write there.
if [ -n "$(git config --get core.hooksPath || true)" ]; then
  fail "core.hooksPath is set, so hooks may be shared with other repositories. Unset it or add the checks to that hook manually. Nothing was changed."
fi
hooks="$(git rev-parse --git-path hooks)"
mkdir -p "$hooks"

write_hook() {
  local name="$1" command="$2" file="$hooks/$1"
  if [ -e "$file" ] && ! grep -q 'seo-lead-os hook' "$file"; then
    [ -e "$file.backup" ] && fail "$name and $name.backup both exist. Resolve them first."
    mv "$file" "$file.backup"
    printf 'Existing %s saved as %s.backup\n' "$name" "$name"
  fi
  cat > "$file" <<HOOK
#!/bin/sh
# seo-lead-os hook: $name
cd "\$(git rev-parse --show-toplevel)" || exit 1
for candidate in python3 python py; do
  if "\$candidate" -c 'import sys; sys.exit(sys.version_info < (3, 10))' >/dev/null 2>&1; then
    exec "\$candidate" $command
  fi
done
echo "Blocked: Python 3.10 or newer is required for the seo-lead-os $name check." >&2
exit 1
HOOK
  chmod +x "$file"
}

write_hook pre-commit "scripts/secret_scan.py --staged"
write_hook pre-push "tests/run_self_tests.py"
printf 'Installed pre-commit and pre-push hooks for this repository only.\n'
