#!/bin/sh
# Brickville Studio 3D no Mac ou Linux:  sh iniciar.sh
cd "$(dirname "$0")" || exit 1
[ -x .venv/bin/python ] || python3 -m venv .venv || exit 1
[ -f .venv/pronto.txt ] || { .venv/bin/python -m pip install -q --disable-pip-version-check -r requirements.txt && echo ok > .venv/pronto.txt; } || exit 1
exec .venv/bin/python backend/main.py 8765 --abrir
