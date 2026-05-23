#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

PYTHON_BIN="${PYTHON_BIN:-python3}"

if [ ! -d ".venv" ]; then
  "$PYTHON_BIN" -m venv .venv
fi

. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

if [ ! -f ".env" ]; then
  cp .env.example .env
  echo "Created .env from .env.example; fill API keys before running."
fi

python manage.py migrate

if ! python scripts/verify_chroma_import.py >/dev/null 2>&1; then
  python scripts/ingest_question_bank.py --rebuild
fi

cd frontend
npm ci
npm run build

echo "Release environment is ready."
