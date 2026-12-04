#!/bin/sh
# Stop the isolated MySQL for AUTH-A0 (started by run-isolated-mysql.sh).
# C4-AUD-05 remediation: verify the PID is really OUR isolated mysqld
# (process name + our datadir in its command line) before signalling it;
# never blind-kill an arbitrary PID; fail loudly (non-zero exit) when the
# instance does not stop within the timeout; only claim success after the
# process is gone AND the socket no longer accepts connections.
set -u
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
DATA="$ROOT/infra/local/data/mysql"
PID_FILE="$DATA/mysql.pid"
SOCK="$DATA/mysql.sock"
TIMEOUT_SECS=30
FATAL=no

# Is the PID really an isolated mysqld bound to OUR datadir?
verify_pid() {
  PID="$1"
  [ -n "$PID" ] || return 1
  [ "$PID" -gt 0 ] 2>/dev/null || return 1
  CMDLINE="/proc/$PID/cmdline"
  [ -r "$CMDLINE" ] || return 1
  # cmdline args are NUL-separated; tr to spaces then match both markers.
  ARGS="$(tr '\0' ' ' < "$CMDLINE"")"
  case "$ARGS" in
    *mysqld*) ;;
    *) return 1 ;;
  esac
  case "$ARGS" in
    *"--datadir=$DATA"*) ;;
    *) return 1 ;;
  esac
  return 0
}

if [ -f "$PID_FILE" ]; then
  PID="$(cat "$PID_FILE" 2>/dev/null)"
  if [ -n "$PID" ] && verify_pid "$PID"; then
    echo "verified isolated mysqld (pid $PID, datadir $DATA); sending TERM"
    kill "$PID" 2>/dev/null || true
    i=0
    while [ $i -lt $TIMEOUT_SECS ]; do
      if ! kill -0 "$PID" 2>/dev/null; then
        break
      fi
      sleep 1
      i=$((i + 1))
    done
    if kill -0 "$PID" 2>/dev/null; then
      echo "ERROR: isolated mysqld (pid $PID) still running after ${TIMEOUT_SECS}s" >&2
      FATAL=yes
    fi
  else
    # No live verifiable process: stale pid file only. Nothing to signal.
    echo "no live isolated mysqld at pid file (stale pid file: '$PID')"
  fi
else
  echo "no pid file at $PID_FILE (never started or already cleaned)"
fi

# Confirm the socket is really gone / not accepting.
if [ -S "$SOCK" ]; then
  echo "WARNING: socket $SOCK still exists after stop attempt" >&2
  FATAL=yes
fi

rm -f "$PID_FILE" 2>/dev/null || true

if [ "$FATAL" = yes ]; then
  echo "isolated mysqld stop FAILED" >&2
  exit 1
fi
echo "isolated mysqld stopped (verified: process gone, socket $SOCK absent)"
exit 0
