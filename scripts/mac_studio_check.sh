#!/bin/sh
# Slices offline with the official Mac Studio, in a copy of the checkout. Run from the repository root.
[ "$(uname -s)" = Darwin ] || { echo 'not macOS: the Mac Studio package was not checked'; exit 0; }

# Only a comparison that worked and found nothing leaves early.
unchanged() {
  base=$(git merge-base origin/printlab HEAD) &&
    changed=$(git diff --name-only "$base" -- "$@") &&
    new=$(git ls-files -o --exclude-standard -- "$@") &&
    [ -z "$changed$new" ]
}
if unchanged scripts/mac_studio_check.sh scripts/verify_studio_install.py scripts/requirements.lock \
  scripts/setup.sh scripts/setup.py scripts/install_inspector.py scripts/inspector-dependencies \
  Harness/printlab Harness/pyproject.toml ':(glob)Harness/*.py' ':(glob)Harness/*.mjs' ':(glob)Harness/*.json'; then
  echo 'Mac Studio check skipped: nothing it depends on differs from where this branch left printlab'
  exit 0
fi

copy=$(mktemp -d) && trap 'rm -rf "$copy"' EXIT
git ls-files -z -co --exclude-standard | tar --null -T - -cf - | tar -xf - -C "$copy" && cd "$copy" || exit 1
unset PRINTLAB_ROOT PYTHONPATH VIRTUAL_ENV
PRINTLAB_PYTHON=$(uv python find 3.13) bash scripts/setup.sh || exit 1
PYTHONUTF8=1 Runtime/venv/bin/python scripts/verify_studio_install.py
