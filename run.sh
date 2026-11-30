#!/usr/bin/env bash
# Script peluncur otomatis PantauPangan (Flask)
cd "$(dirname "$0")"

if [ -f ".venv/bin/python" ]; then
    echo "⚡ Menggunakan virtual environment (.venv)..."
    exec .venv/bin/python app.py "$@"
else
    echo "⚡ Menggunakan python3..."
    exec python3 app.py "$@"
fi
