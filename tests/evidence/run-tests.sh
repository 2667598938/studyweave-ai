#!/bin/sh
# Run AUTH-A0 Core tests against the isolated MySQL.
# Requires the isolated MySQL up (infra/local/run-isolated-mysql.sh)
# and STUDYWEAVE_DB_* env vars set.
# Uses system Maven offline: ./mvnw cannot download its distribution
# in this VM (Java TCP is blocked by the sandbox; see
# docs/implementation/known-issues.md 7). System mvn is 3.8.7, the
# same version the wrapper targets.
# NOTE (2026-12-04): the tests currently FAIL in this VM because Java
# TCP is blocked, so the Spring context cannot reach MySQL (see
# known-issues.md 8). Run this after other_tcp is flipped to Ask/Allow.
set -eu
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
: "${STUDYWEAVE_DB_URL:?STUDYWEAVE_DB_URL must be set}"
: "${STUDYWEAVE_DB_USER:?STUDYWEAVE_DB_USER must be set}"
: "${STUDYWEAVE_DB_PASSWORD:?STUDYWEAVE_DB_PASSWORD must be set}"
cd "$ROOT/apps/core"
mvn -o test
echo "A0 Core tests done (exit $?)"
