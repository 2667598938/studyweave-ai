#!/bin/bash
# Negative test for audit C5-A1-09: when a schema fails to load, the dependent
# probe must be skipped, not run against stale/absent tables.
#
# It temporarily replaces both probe schemas with invalid SQL, runs the full
# runner, asserts both SKIP lines appear and the runner exits non-zero, then
# restores the originals via a trap (so an interrupt cannot leave the repo broken).
set -u
DIR="$(cd "$(dirname "$0")" && pwd)"
SCHEMA_G03="$DIR/schema.sql"
SCHEMA_G04="$DIR/g04-schema.sql"
BACKUP_G03="$(mktemp)"
BACKUP_G04="$(mktemp)"

cp "$SCHEMA_G03" "$BACKUP_G03"
cp "$SCHEMA_G04" "$BACKUP_G04"
restore() {
  cp "$BACKUP_G03" "$SCHEMA_G03"
  cp "$BACKUP_G04" "$SCHEMA_G04"
  rm -f "$BACKUP_G03" "$BACKUP_G04"
}
trap restore EXIT INT TERM

printf 'THIS IS NOT VALID SQL;\n' > "$SCHEMA_G03"
printf 'THIS IS NOT VALID SQL;\n' > "$SCHEMA_G04"

set -a
. /root/.studyweave-a0-env
set +a
export STUDYWEAVE_DB_ROOT_PASSWORD

OUT="$(bash "$DIR/run-all-probes.sh" 2>&1)"
RC=$?

pass=0
fail=0

if [ "$RC" -ne 0 ]; then
  echo "  PASS  runner exits non-zero when schemas fail (rc=$RC)"
  pass=$((pass+1))
else
  echo "  FAIL  runner exited 0 despite broken schemas"
  fail=$((fail+1))
fi

if printf '%s\n' "$OUT" | grep -q "SKIP G03 probe: schema failed"; then
  echo "  PASS  G03 probe skipped after schema failure"
  pass=$((pass+1))
else
  echo "  FAIL  G03 probe was not skipped"
  fail=$((fail+1))
fi

if printf '%s\n' "$OUT" | grep -q "SKIP G04 probe: schema failed"; then
  echo "  PASS  G04 probe skipped after schema failure"
  pass=$((pass+1))
else
  echo "  FAIL  G04 probe was not skipped"
  fail=$((fail+1))
fi

echo
echo "schema-failure skip test: PASS=$pass FAIL=$fail"
[ "$fail" -eq 0 ]
