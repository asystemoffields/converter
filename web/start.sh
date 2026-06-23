#!/usr/bin/env bash
# ===== heic2img web app — macOS / Linux launcher =====
# Sets itself up on first run, then starts the local web app.
set -e
cd "$(dirname "$0")"

if [ ! -x "venv/bin/python" ]; then
  echo "First-time setup, please wait..."
  python3 -m venv venv
  ./venv/bin/python -m pip install --upgrade pip >/dev/null
  ./venv/bin/python -m pip install -r requirements.txt
fi

echo "Starting the converter... your browser should open shortly."
echo "Keep this terminal open while you use it; press Ctrl+C to stop."
exec ./venv/bin/python app.py
