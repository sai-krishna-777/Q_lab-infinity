#!/usr/bin/env bash
# Run Q-LAB INFINITY on http://localhost:8000
#   ./start.sh          use the included frontend build (only Python is needed)
#   ./start.sh build    rebuild the frontend first (needs Node.js 22.12+)
#   ./start.sh lan      also allow other devices on your Wi-Fi (e.g. an Android phone)
set -euo pipefail
cd "$(dirname "$0")"
HOST=127.0.0.1
BUILD=
for arg in "$@"; do
  case "$arg" in
    lan) HOST=0.0.0.0 ;;
    build) BUILD=1 ;;
    *) echo "Unknown option: $arg (use: lan, build)"; exit 1 ;;
  esac
done
[ -f frontend/dist/index.html ] || BUILD=1

if [ -n "$BUILD" ]; then
  command -v npm >/dev/null || { echo "Node.js 22.12 or newer is required to build the frontend."; exit 1; }
  (cd frontend && { [ -d node_modules ] || npm ci; } && npm run build)
fi

[ -d .venv ] || python3 -m venv .venv
. .venv/bin/activate
python -m pip install -q -r backend/requirements.txt
cd backend
echo "Open http://localhost:8000"
exec python -m uvicorn app.main:app --host "$HOST" --port 8000
