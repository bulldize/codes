#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
TARGET="${SCRIPT_DIR}/run_app.py"

PIDS="$(pgrep -f "$TARGET" || true)"

if [[ -z "${PIDS}" ]]; then
  echo "未发现运行中的进程：${TARGET}"
  exit 0
fi

echo "准备停止以下进程："
ps -fp ${PIDS}

kill ${PIDS}
sleep 1

REMAINING="$(pgrep -f "$TARGET" || true)"
if [[ -n "${REMAINING}" ]]; then
  echo "仍有进程未退出，执行强制停止：${REMAINING}"
  kill -9 ${REMAINING}
fi

echo "已停止：${TARGET}"
