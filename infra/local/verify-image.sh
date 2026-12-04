#!/bin/bash
# C4-RV-05: enforce the approved MySQL image digest, then start the isolated
# stack. NEVER call `docker compose up` directly — always go through this
# script so an arbitrary/tampered image cannot be used.
#
# Usage: STUDYWEAVE_DB_PASSWORD=... STUDYWEAVE_DB_ROOT_PASSWORD=... \
#          STUDYWEAVE_ALLOWED_MIRROR=docker.1ms.run \
#          bash infra/local/verify-image.sh up|check
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR"

# The ONLY approved image digest (mysql:8.0.46). Mirrors acceptable only if
# their local image resolves to this exact digest.
APPROVED_DIGEST="sha256:7dcddc01f13bab2f15cde676d44d01f61fc9f99fe7785e86196dfc07d358ae2b"
PIN_TAG="studyweave-a0-mysql:8.0.46-pinned"
MIRROR="${STUDYWEAVE_ALLOWED_MIRROR:-docker.1ms.run}"
MIRROR_REF="$MIRROR/library/mysql@$APPROVED_DIGEST"

echo "=== C4-RV-05 image verification ==="
echo "approved digest: $APPROVED_DIGEST"

# Resolve the local image by digest and confirm it exists & is the approved one.
# `docker inspect <ref>` returns RepoDigests; match our exact digest.
ACTUAL=$(docker image inspect "$MIRROR_REF" --format '{{index .RepoDigests 0}}' 2>/dev/null || echo "")
if [ "$ACTUAL" != "$MIRROR_REF" ]; then
  echo "FATAL: approved digest image not present locally ($MIRROR_REF)."
  echo "  Pull it with: docker pull $MIRROR_REF"
  echo "  Refusing to start with an unverified/arbitrary image."
  exit 1
fi
echo "OK: local image matches approved digest ($ACTUAL)"

# Tag to the fixed compose reference (from the verified image only).
docker tag "$MIRROR_REF" "$PIN_TAG"
PINNED_ID=$(docker image inspect "$PIN_TAG" --format '{{.Id}}')
MIRROR_ID=$(docker image inspect "$MIRROR_REF" --format '{{.Id}}')
if [ "$PINNED_ID" != "$MIRROR_ID" ]; then
  echo "FATAL: pinned tag does not resolve to the verified image"; exit 1
fi
echo "OK: pinned tag -> verified image id ($PINNED_ID)"

# C4-RV-05: write credentials to an uncommitted env file (mode 600), so the
# password is not inlined in compose interpolation / process argv.
: "${STUDYWEAVE_DB_PASSWORD:?must be set}"
: "${STUDYWEAVE_DB_ROOT_PASSWORD:?must be set}"
umask 077
cat > .env.db <<EOF
MYSQL_PASSWORD=${STUDYWEAVE_DB_PASSWORD}
MYSQL_ROOT_PASSWORD=${STUDYWEAVE_DB_ROOT_PASSWORD}
EOF
chmod 600 .env.db
echo "OK: .env.db written (mode 600, gitignored, never committed)"

ACTION="${1:-check}"
if [ "$ACTION" = "up" ]; then
  echo "=== starting isolated stack via compose ==="
  docker compose up -d
  echo "started; health: $(docker inspect --format '{{.State.Health.Status}}' studyweave-a0-mysql 2>/dev/null)"
else
  echo "check-only: image digest verified, no stack started."
fi
