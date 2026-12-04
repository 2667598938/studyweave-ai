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
mark(){ if [ "$1" -ne 0 ]; then RC_ALL=1; echo ">>> PROBE FAILED rc=$1"; fi; }

echo; echo "--- G02 candidate constraints ---"
bash "$DIR/run.sh"; mark $?

echo; echo "--- G03 two-connection locks ---"
docker exec -i studyweave-a0-mysql mysql -u root -p"$PW" studyweave_a1_contract_probe < "$DIR/schema.sql" >/dev/null 2>&1
python3 "$DIR/g03-lock-probe.py"; mark $?

echo; echo "--- G04 event transactions ---"
docker exec -i studyweave-a0-mysql mysql -u root -p"$PW" studyweave_a1_contract_probe < "$DIR/g04-schema.sql" >/dev/null 2>&1
python3 "$DIR/g04-event-probe.py"; mark $?

echo; echo "--- A0 infra regression ---"
sh "$ROOT/tests/evidence/infra-regression.sh"; mark $?

echo; echo "--- A0-SC-01 maven-proxy ---"
python3 "$ROOT/infra/local/test-maven-proxy.py"; mark $?

echo; echo "--- A0-SC-02 dependency checksum ---"
python3 "$ROOT/infra/local/test-fetch-maven-deps.py"; mark $?

echo; echo "============================================"
[ $RC_ALL -eq 0 ] && echo "ALL PROBES PASSED" || echo "SOME PROBES FAILED"
echo "============================================"
exit $RC_ALL
