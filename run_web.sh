#!/usr/bin/env bash
set -euo pipefail

PYTHON=".venv/bin/python"
PORT="${PORT:-5000}"

if [ ! -d ".venv" ]; then
  echo "Creating virtual environment..."
  python3 -m venv .venv
fi

if ! "$PYTHON" -m pip --version >/dev/null 2>&1; then
  echo "pip is missing inside .venv. Trying to install pip with ensurepip..."
  if ! "$PYTHON" -m ensurepip --upgrade >/dev/null 2>&1; then
    cat <<'EOF'
Could not install pip inside .venv.

On Ubuntu/Debian, install venv support first:

  sudo apt install python3-venv

Then recreate the virtual environment:

  rm -rf .venv
  bash run_web.sh
EOF
    exit 1
  fi
fi

if ! "$PYTHON" - <<'PY' >/dev/null 2>&1
import flask
import img2pdf
import instaloader
import PIL
import rich
PY
then
  echo "Installing missing requirements inside .venv..."
  "$PYTHON" -m pip install -r requirements.txt
fi

echo "Starting local web app at http://127.0.0.1:${PORT}"
"$PYTHON" -m insta_carousel_pdf.web
