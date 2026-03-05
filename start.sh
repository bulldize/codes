#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

if [[ ! -d ".venv" ]]; then
  python3 -m venv .venv
fi

source .venv/bin/activate

if ! python -c "import dash, dash_cytoscape, networkx, numpy" >/dev/null 2>&1; then
  python -m pip install -r requirements.txt
fi

PORT="${LOOP_DETECTOR_PORT:-8050}"
HOST="${LOOP_DETECTOR_HOST:-0.0.0.0}"
DEBUG="${LOOP_DETECTOR_DEBUG:-1}"

if lsof -nP -iTCP:"${PORT}" -sTCP:LISTEN >/dev/null 2>&1; then
  echo "端口 ${PORT} 已被占用："
  lsof -nP -iTCP:"${PORT}" -sTCP:LISTEN
  echo
  echo "请先停止占用进程后再启动。"
  echo "示例：pkill -f '/Users/bulldize/Desktop/核反应堆回环检测/codes/run_app.py'"
  exit 1
fi

echo "启动 Dash: http://${HOST}:${PORT}"
LOOP_DETECTOR_PORT="${PORT}" LOOP_DETECTOR_HOST="${HOST}" LOOP_DETECTOR_DEBUG="${DEBUG}" python run_app.py
