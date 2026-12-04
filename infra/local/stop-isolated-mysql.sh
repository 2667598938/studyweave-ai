#!/bin/sh
# Stop the isolated MySQL for AUTH-A0 (started by run-isolated-mysql.sh).
set -eu
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
DATA="$ROOT/infra/local/data/mysql"
PID_FILE="$DATA/mysql.pid"
if [ -f "$PID_FILE" ]; then
  PID="$(cat "$PID_FILE")"
  if kill -0 "$PID" 2>/dev/null; then
    echo "stopping isolated mysqld (pid $PID)"
    sudo kill "$PID"
    for i in $(seq 1 30); do
      kill -0 "$PID" 2>/dev/null || break
      sleep 1
    done
  fi
fi
echo "isolated mysqld stopped"
