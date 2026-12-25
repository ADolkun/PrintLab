#!/bin/sh
# `mac_check.sh studio` slices offline with the official Mac Studio; `mac_check.sh browser` clicks a send through in
# the built front end. Both work in a copy of the checkout. Run from the repository root.
case ${1:-} in
  studio) name='Mac Studio check' ;;
  browser) name='Mac browser send check' ;;
  *) echo 'usage: mac_check.sh studio|browser' >&2 && exit 2 ;;
esac
check=$1
[ "$(uname -s)" = Darwin ] || {
  echo "not macOS: the $name did not run"
  exit 0
}

# Only a comparison that worked and found nothing leaves early.
unchanged() {
  base=$(git merge-base origin/printlab HEAD) &&
    changed=$(git diff --name-only "$base" -- "$@") &&
    new=$(git ls-files -o --exclude-standard -- "$@") &&
    [ -z "$changed$new" ]
}
# What both set up and run, then what each alone reads.
set -- scripts/mac_check.sh scripts/requirements.lock scripts/setup.sh scripts/setup.py scripts/init_workspace.py \
  scripts/install_inspector.py scripts/inspector-dependencies config Harness/studio Harness/printlab \
  Harness/pyproject.toml ':(glob)Harness/*.py' ':(glob)Harness/*.mjs' ':(glob)Harness/*.json'
case $check in
  studio) set -- "$@" scripts/verify_studio_install.py ;;
  browser)
    set -- "$@" scripts/verify_prepared_browser.py Harness/tests/test_prepared.py \
      Harness/tests/test_public_inspector.py Harness/tests/fixtures
    ;;
esac
if unchanged "$@"; then
  echo "$name skipped: nothing it depends on differs from where this branch left printlab"
  exit 0
fi

copy=$(mktemp -d) && trap 'rm -rf "$copy"' EXIT
git ls-files -z -co --exclude-standard | tar --null -T - -cf - | tar -xf - -C "$copy" && cd "$copy" || exit 1
unset PRINTLAB_ROOT PYTHONPATH VIRTUAL_ENV
python=$(uv python find 3.13) || exit 1
PRINTLAB_PYTHON=$python bash scripts/setup.sh || exit 1
export PYTHONUTF8=1
case $check in
  studio) Runtime/venv/bin/python scripts/verify_studio_install.py ;;
  browser)
    Runtime/venv/bin/python -m pip install -q playwright &&
      Runtime/venv/bin/python -m playwright install chromium &&
      Runtime/venv/bin/python scripts/verify_prepared_browser.py
    ;;
esac
