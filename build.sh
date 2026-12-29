#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
PY="${PYTHON:-python3}"
if [[ -z ${PYTHON:-} && -x .venv/bin/python ]]; then PY=.venv/bin/python; fi
export SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy
"$PY" -m pip install -r requirements-build.txt
"$PY" icon_gen.py
"$PY" voice.py
"$PY" -m PyInstaller --clean --noconfirm --onefile --name ray-nova \
    --add-data 'levels:levels' --add-data 'assets:assets' main.py
marker=$(mktemp)
trap 'rm -f "$marker"' EXIT
rm -f "$marker"
dist/ray-nova --smoke-test "$marker"
[[ $(cat "$marker") == $(cat VERSION) ]]
echo 'Build and bundled smoke test complete: dist/ray-nova'
