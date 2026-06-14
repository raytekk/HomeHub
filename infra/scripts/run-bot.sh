#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
BOT_ROOT="$PROJECT_ROOT/apps/discord-bot"
VENV_PYTHON="$BOT_ROOT/.venv/bin/python"

if [ ! -f "$PROJECT_ROOT/.env" ]; then
  echo "Missing .env file at $PROJECT_ROOT/.env" >&2
  exit 1
fi

if [ ! -x "$VENV_PYTHON" ]; then
  echo "Creating Python virtual environment..."
  python3 -m venv "$BOT_ROOT/.venv"
fi

echo "Installing dependencies..."
"$VENV_PYTHON" -m pip install --upgrade pip
"$VENV_PYTHON" -m pip install -r "$BOT_ROOT/requirements.txt"

echo "Starting HomeHub Discord bot..."
cd "$BOT_ROOT"
"$VENV_PYTHON" -m bot.main
