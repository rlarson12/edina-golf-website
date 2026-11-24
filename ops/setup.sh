#!/bin/bash
# One-time setup on the machine that runs the site. Safe to run again.
# Builds a private Python environment in .venv so a system Python upgrade
# cannot break the score pipeline (that happened after the 2026 season).
set -euo pipefail
cd "$(dirname "$0")/.."

PY="${PYTHON:-}"
if [ -z "$PY" ]; then
  for c in python3.14 python3.13 python3.12 python3; do
    if command -v "$c" >/dev/null 2>&1; then PY="$c"; break; fi
  done
fi
[ -n "$PY" ] || { echo "No python3 found. Install Python first."; exit 1; }
echo "Using $("$PY" --version) at $(command -v "$PY")"

"$PY" -m venv .venv
.venv/bin/python -m pip install --quiet --upgrade pip
if [ -f ops/requirements.lock ]; then
  .venv/bin/python -m pip install --quiet -r ops/requirements.lock
else
  .venv/bin/python -m pip install --quiet -r ops/requirements.txt
  .venv/bin/python -m pip freeze > ops/requirements.lock
  echo "Wrote ops/requirements.lock. Commit it once the pipeline is proven."
fi
.venv/bin/python -m playwright install chromium
# Optional package for roster headshots. A failure here does not block score updates.
.venv/bin/python -m pip install --quiet -r ops/requirements-photo.txt \
  || echo "NOTE: opencv did not install. Only ops/process-player-photo.py needs it."

git config core.hooksPath .githooks
npm ci

mkdir -p "$HOME/.config/edina-golf"
chmod 700 "$HOME/.config/edina-golf"
if [ -f "$HOME/.config/edina-golf/iwanamaker.env" ]; then
  chmod 600 "$HOME/.config/edina-golf/iwanamaker.env"
  echo "iWanamaker login file: found"
else
  echo "iWanamaker login file: MISSING. See docs/PLAYBOOK.md, section Setup."
fi
echo "Setup complete. Next: bash ops/pre-deploy-check.sh"
