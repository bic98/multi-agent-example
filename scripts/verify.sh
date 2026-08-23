#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")/.."
python -m compileall -q src examples frameworks agents
python -m unittest discover -s tests -v
python scripts/check_repo.py
