#!/bin/sh
# Run AUTH-A0 Core tests against the isolated MySQL.
# Requires the isolated MySQL up (infra/local/run-isolated-mysql.sh or the
# Compose topology in infra/local/docker-compose.yml) and STUDYWEAVE_DB_*
# env vars set.
#
# C4-AUD-04 remediation: this script is now a thin wrapper that ALWAYS
# records the real exit code and never swallows failures. The full log,
# the surefire XML and the exit code are copied into
# tests/evidence/run-tests-<timestamp>/ so a failing run leaves real
# negative evidence behind instead of a truncated success-looking tail.
# (Previously `set -e` + `echo "done (exit $?)"` printed nothing on
# failure because the script aborted before the echo.)
#
# Usage: sh tests/evidence/run-tests.sh
# Env:   STUDYWEAVE_DB_URL / STUDYWEAVE_DB_USER / STUDYWEAVE_DB_PASSWORD
#        JAVA_HOME (optional; must be JDK 21 for the locked release level)
set -u

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
: "${STUDYWEAVE_DB_URL:?STUDYWEAVE_DB_URL must be set}"
: "${STUDYWEAVE_DB_USER:?STUDYWEAVE_DB_USER must be set}"
: "${STUDYWEAVE_DB_PASSWORD:?STUDYWEAVE_DB_PASSWORD must be set}"

STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
OUT="$ROOT/tests/evidence/run-tests-$STAMP"
mkdir -p "$OUT"
LOG="$OUT/mvn-test.log"

cd "$ROOT/apps/core"
mvn -B test >"$LOG" 2>&1
RC=$?

# Preserve the surefire XML reports (real pass/fail evidence).
if [ -d "$ROOT/apps/core/target/surefire-reports" ]; then
  cp -R "$ROOT/apps/core/target/surefire-reports" "$OUT/surefire-reports"
fi

{
  echo "exit_code=$RC"
  echo "timestamp=$STAMP"
  echo "maven_java=$(cd "$ROOT/apps/core" && mvn -v 2>/dev/null | grep '^Java version')"
  echo "log=$LOG"
  echo "surefire_xml=$OUT/surefire-reports"
  grep -E "Tests run:.*Failures" "$LOG" | tail -3 || true
} >"$OUT/exit-summary.txt"

cat "$OUT/exit-summary.txt"
echo "A0 Core tests real exit code: $RC (evidence: $OUT)"
exit $RC
