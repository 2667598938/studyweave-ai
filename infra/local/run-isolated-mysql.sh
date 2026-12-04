#!/bin/sh
# Start the isolated MySQL 8.0.46 for AUTH-A0.
# Separate datadir under infra/local/data/mysql (gitignored, never committed),
# loopback only, port 13306. Creates database studyweave_a0 and the dedicated
# user studyweave_a0. Passwords come from environment variables only
# (single-quote-free passwords; generated values are used in evidence runs).
# Usage:
#   STUDYWEAVE_DB_PASSWORD='<app-password>' \
#   STUDYWEAVE_DB_ROOT_PASSWORD='<root-password>' \
#   sh infra/local/run-isolated-mysql.sh
set -eu
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
DATA="$ROOT/infra/local/data/mysql"
CNF="$ROOT/infra/local/mysql-isolated.cnf"
SOCK="$DATA/mysql.sock"

: "${STUDYWEAVE_DB_PASSWORD:?STUDYWEAVE_DB_PASSWORD must be set}"
: "${STUDYWEAVE_DB_ROOT_PASSWORD:?STUDYWEAVE_DB_ROOT_PASSWORD must be set}"

# Connect as root: with password if already set, otherwise no password
# (first run after --initialize-insecure).
mysql_root() {
  if sudo mysql --socket="$SOCK" -u root -p"$STUDYWEAVE_DB_ROOT_PASSWORD" -e "SELECT 1;" >/dev/null 2>&1; then
    sudo mysql --socket="$SOCK" -u root -p"$STUDYWEAVE_DB_ROOT_PASSWORD" "$@"
  else
    sudo mysql --socket="$SOCK" -u root "$@"
  fi
}

if [ ! -d "$DATA" ]; then
  echo "initializing isolated datadir: $DATA"
  sudo mkdir -p "$DATA"
  sudo chown mysql:mysql "$DATA"
  sudo mysqld --defaults-file="$CNF" --initialize-insecure \
    --datadir="$DATA" --socket="$SOCK" \
    --pid-file="$DATA/mysql.pid" --log-error="$DATA/error.log"
  sudo chown -R mysql:mysql "$DATA"
fi

if [ -S "$SOCK" ] && mysql_root -e "SELECT 1;" >/dev/null 2>&1; then
  echo "isolated mysqld already running (socket $SOCK)"
else
  echo "starting isolated mysqld on 127.0.0.1:13306"
  sudo mysqld --defaults-file="$CNF" \
    --datadir="$DATA" --socket="$SOCK" \
    --pid-file="$DATA/mysql.pid" --log-error="$DATA/error.log" \
    >>"$DATA/error.log" 2>&1 </dev/null &
  for i in $(seq 1 30); do
    if mysql_root -e "SELECT 1;" >/dev/null 2>&1; then
      break
    fi
    sleep 1
  done
fi

mysql_root <<SQL
ALTER USER 'root'@'localhost' IDENTIFIED BY '${STUDYWEAVE_DB_ROOT_PASSWORD}';
CREATE DATABASE IF NOT EXISTS studyweave_a0;
CREATE USER IF NOT EXISTS 'studyweave_a0'@'127.0.0.1' IDENTIFIED BY '${STUDYWEAVE_DB_PASSWORD}';
CREATE USER IF NOT EXISTS 'studyweave_a0'@'localhost' IDENTIFIED BY '${STUDYWEAVE_DB_PASSWORD}';
GRANT ALL PRIVILEGES ON studyweave_a0.* TO 'studyweave_a0'@'127.0.0.1';
GRANT ALL PRIVILEGES ON studyweave_a0.* TO 'studyweave_a0'@'localhost';
FLUSH PRIVILEGES;
SQL
echo "isolated MySQL ready: 127.0.0.1:13306 / studyweave_a0"
