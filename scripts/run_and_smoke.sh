#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if ! command -v python >/dev/null 2>&1; then
  echo "python is required" >&2
  exit 1
fi

PY_VERSION="$(python -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"
if python - <<'PY'
import sys
raise SystemExit(0 if sys.version_info >= (3, 11) else 1)
PY
then
  :
else
  echo "Python 3.11+ required. Found ${PY_VERSION}." >&2
  exit 1
fi

if [[ ! -d .venv ]]; then
  python -m venv .venv
fi
source .venv/bin/activate

python -m pip install --upgrade pip >/dev/null
pip install -e '.[dev]'

uvicorn app.main:app --host 127.0.0.1 --port 8000 >/tmp/auto3dmm_uvicorn.log 2>&1 &
SERVER_PID=$!

cleanup() {
  if ps -p "$SERVER_PID" >/dev/null 2>&1; then
    kill "$SERVER_PID" >/dev/null 2>&1 || true
    wait "$SERVER_PID" 2>/dev/null || true
  fi
}
trap cleanup EXIT

for _ in $(seq 1 20); do
  if curl -fsS http://127.0.0.1:8000/health >/dev/null 2>&1; then
    break
  fi
  sleep 0.5
done

HEALTH_JSON="$(curl -fsS http://127.0.0.1:8000/health)"
echo "Health: ${HEALTH_JSON}"

PROJECT_JSON="$(curl -fsS -X POST http://127.0.0.1:8000/projects \
  -H 'Content-Type: application/json' \
  -d '{"name":"Missing Dishwasher Clip","description":"Need replacement","target_printer":"Bambu Lab P1S"}')"
PROJECT_ID="$(python -c 'import json,sys; print(json.loads(sys.stdin.read())["id"])' <<<"$PROJECT_JSON")"
echo "Project ID: ${PROJECT_ID}"

curl -fsS -X POST "http://127.0.0.1:8000/projects/${PROJECT_ID}/inputs" \
  -H 'Content-Type: application/json' \
  -d '{"input_type":"image","content":"front-angle.jpg"}' >/dev/null

curl -fsS -X POST "http://127.0.0.1:8000/projects/${PROJECT_ID}/inputs" \
  -H 'Content-Type: application/json' \
  -d '{"input_type":"dimensions","content":"overall width is 21.4mm"}' >/dev/null

curl -fsS -X POST "http://127.0.0.1:8000/projects/${PROJECT_ID}/interview" \
  -H 'Content-Type: application/json' \
  -d '{"where_it_goes":"Top dishwasher rack","what_it_does":"Locks rack wheel axle in place","critical_surfaces":"Clip channel and axle hole"}' >/dev/null

PREVIEW_JSON="$(curl -fsS "http://127.0.0.1:8000/projects/${PROJECT_ID}/preview")"
echo "Preview: ${PREVIEW_JSON}"

GENERATE_JSON="$(curl -fsS -X POST "http://127.0.0.1:8000/projects/${PROJECT_ID}/generate" \
  -H 'Content-Type: application/json' \
  -d '{"quality":"prototype"}')"
VERSION="$(python -c 'import json,sys; print(json.loads(sys.stdin.read())["version"])' <<<"$GENERATE_JSON")"
echo "Generate: ${GENERATE_JSON}"

TWEAK_JSON="$(curl -fsS -X POST "http://127.0.0.1:8000/projects/${PROJECT_ID}/tweak" \
  -H 'Content-Type: application/json' \
  -d "{\"previous_version\":${VERSION},\"fit_assessment\":\"too_tight\",\"user_notes\":\"Needs force to fit\"}")"
echo "Tweak: ${TWEAK_JSON}"

echo "Smoke test completed successfully."
