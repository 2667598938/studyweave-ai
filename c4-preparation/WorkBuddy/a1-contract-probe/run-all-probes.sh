#!/bin/bash
# StudyWeave AUTH-A1 preparation probes — one-shot reproducible runner.
# Runs ALL candidate-contract probes against the isolated probe DB.
# Usage: STUDYWEAVE_DB_ROOT_PASSWORD=... bash run-all-probes.sh
# Exit 0 only if every probe exits 0.
set -u
DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$DIR/../../.." && pwd)"
export STUDYWEAVE_DB_ROOT_PASSWORD="${STUDYWEAVE_DB_ROOT_PASSWORD:?must be set}"
PW="$STUDYWEAVE_DB_ROOT_PASSWORD"

echo "============================================"
echo " StudyWeave A1 preparation probes (NOT frozen implementation)"
echo " $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "============================================"

if ! docker ps --format '{{.Names}}' | grep -q '^studyweave-a0-mysql$'; then echo "FATAL: mysql container not running"; exit 2; fi
if ! ss -ltn 2>/dev/null | grep -q ':13306'; then echo "FATAL: :13306 forwarder not listening"; exit 2; fi

RC_ALL=0
LOGDIR="$DIR/run-logs-$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -p "$LOGDIR"
mark(){ if [ "$1" -ne 0 ]; then RC_ALL=1; echo ">>> PROBE FAILED rc=$1 (log dir $LOGDIR)"; fi; }

# C4-RV-03: schema loading must be checked; never continue on stale tables.
apply_schema(){ local name="$1" file="$2" rc
  echo "[schema] applying $name from $file" | tee "$LOGDIR/$name-schema.log"
  docker exec -i studyweave-a0-mysql mysql -u root -p"$PW" studyweave_a1_contract_probe < "$file" >>"$LOGDIR/$name-schema.log" 2>&1
  rc=$?
  if [ $rc -ne 0 ]; then echo "FATAL: schema $name failed rc=$rc (see log)"; return 1; fi
  # Verify expected tables really exist in the ISOLATED probe DB.
  local found
  found=$(docker exec studyweave-a0-mysql mysql -u root -p"$PW" studyweave_a1_contract_probe -N \
    -e "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='studyweave_a1_contract_probe' AND table_name IN ('a1_login_identities','a1_auth_sessions','a1_auth_limit_buckets','a1_outbox')" 2>/dev/null)
  if [ "$found" != "4" ]; then echo "FATAL: G02 tables not present ($found/4) after schema $name"; return 1; fi
  echo "[schema] $name OK (4 required tables present)"; return 0
}

echo; echo "--- G01 route authority (static) ---"
python3 "$DIR/g01-route-authority-probe.py" >"$LOGDIR/g01.log" 2>&1; rc=$?; tail -2 "$LOGDIR/g01.log"; mark $rc

echo; echo "--- G01 negative tests ---"
sh "$DIR/test-g01-negative.sh" >"$LOGDIR/g01-negative.log" 2>&1; rc=$?; tail -2 "$LOGDIR/g01-negative.log"; mark $rc

echo; echo "--- G02 candidate constraints ---"
bash "$DIR/run.sh" >"$LOGDIR/g02.log" 2>&1; rc=$?; tail -3 "$LOGDIR/g02.log"; mark $rc

echo; echo "--- G03 two-connection locks ---"
if apply_schema g03 "$DIR/schema.sql"; then
  python3 "$DIR/g03-lock-probe.py" >"$LOGDIR/g03.log" 2>&1; rc=$?; tail -3 "$LOGDIR/g03.log"; mark $rc
else
  # Audit C5-A1-09: a failed schema must not be followed by a probe that
  # depends on it — a partial success would look like coverage.
  mark 1; echo "SKIP G03 probe: schema failed (see $LOGDIR/g03-schema.log)"
fi

echo; echo "--- G04 event transactions ---"
if apply_schema g04 "$DIR/g04-schema.sql"; then
  python3 "$DIR/g04-event-probe.py" >"$LOGDIR/g04.log" 2>&1; rc=$?; tail -3 "$LOGDIR/g04.log"; mark $rc
else
  mark 1; echo "SKIP G04 probe: schema failed (see $LOGDIR/g04-schema.log)"
fi

echo; echo "--- A0 infra regression ---"
sh "$ROOT/tests/evidence/infra-regression.sh" >"$LOGDIR/infra.log" 2>&1; rc=$?; tail -2 "$LOGDIR/infra.log"; mark $rc

echo; echo "--- A0-SC-01 maven-proxy ---"
python3 "$ROOT/infra/local/test-maven-proxy.py" >"$LOGDIR/sc01.log" 2>&1; rc=$?; tail -2 "$LOGDIR/sc01.log"; mark $rc

echo; echo "--- A0-SC-02 dependency checksum ---"
python3 "$ROOT/infra/local/test-fetch-maven-deps.py" >"$LOGDIR/sc02.log" 2>&1; rc=$?; tail -2 "$LOGDIR/sc02.log"; mark $rc

echo; echo "--- RV-02 fault injection ---"
bash "$DIR/test-sql-fail-fault-injection.sh" >"$LOGDIR/rv02-fault.log" 2>&1; rc=$?; tail -2 "$LOGDIR/rv02-fault.log"; mark $rc

echo; echo "============================================"
[ $RC_ALL -eq 0 ] && echo "ALL PROBES PASSED" || echo "SOME PROBES FAILED"
echo "============================================"
exit $RC_ALL
