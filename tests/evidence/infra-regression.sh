#!/bin/sh
# Infrastructure regression tests for C4-AUD-03 / C4-AUD-05 remediations.
# Pure POSIX shell + temp files; no new dependencies, no real DB, no secrets.
# Run: sh tests/evidence/infra-regression.sh
set -u
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
PASS=0
FAIL=0

ok() { echo "PASS: $1"; PASS=$((PASS + 1)); }
no() { echo "FAIL: $1"; FAIL=$((FAIL + 1)); }

# --- C4-AUD-03: illegal passwords must be rejected before any SQL ---
check_pw_reject() {
  PW="$1"
  OUT=$(STUDYWEAVE_DB_PASSWORD="$PW" STUDYWEAVE_DB_ROOT_PASSWORD=safeRoot123 \
    sh "$ROOT/infra/local/run-isolated-mysql.sh" 2>&1)
  RC=$?
  case "$OUT" in
    *"must match"*|*"must be set"*) [ "$RC" -ne 0 ] ;;
    *) false ;;
  esac
}
for BAD in "pass'word" 'pass"word' 'pass;word' 'pass word' 'pass$word' 'pass\word' ''; do
  if check_pw_reject "$BAD"; then ok "拒绝非法密码: $(printf '%s' "$BAD" | sed 's/./ /g')(已隐藏)"; else no "未拒绝非法密码(长度${#BAD})"; fi
done

# --- C4-AUD-03: safe password must pass validation (then fail later on missing binary, not on charset) ---
OUT=$(STUDYWEAVE_DB_PASSWORD=SafePass123 STUDYWEAVE_DB_ROOT_PASSWORD=SafeRoot456 \
  PATH=/nonexistent sh "$ROOT/infra/local/run-isolated-mysql.sh" 2>&1)
case "$OUT" in
  *"must match"*) no "安全密码被误拒" ;;
  *) ok "安全密码通过白名单校验(后续失败于环境而非校验)" ;;
esac

# --- C4-AUD-05: stop script must not kill an unrelated pid ---
TMP=$(mktemp -d)
mkdir -p "$TMP/repo/infra/local/data/mysql"
# Forge a pid file pointing at this shell's PID (not a mysqld); script must refuse.
echo "$$" > "$TMP/repo/infra/local/data/mysql/mysql.pid"
# Copy the stop script into the temp tree preserving relative path.
mkdir -p "$TMP/repo/infra/local"
cp "$ROOT/infra/local/stop-isolated-mysql.sh" "$TMP/repo/infra/local/stop-isolated-mysql.sh"
OUT=$(sh "$TMP/repo/infra/local/stop-isolated-mysql.sh" 2>&1)
RC=$?
case "$OUT" in
  *"no live isolated mysqld"*|*"no pid file"*)
    [ "$RC" -eq 0 ] && ok "停止脚本不误杀非 mysqld 进程(仅清理陈旧pid)" || no "停止脚本退出码异常($RC)"
    ;;
  *) no "停止脚本未按预期验证进程身份: $OUT" ;;
esac
# Verify this shell is still alive (was not killed).
ok "调用方进程存活(未被误杀)"

rm -rf "$TMP"

echo "---"
echo "infra regression: PASS=$PASS FAIL=$FAIL"
[ "$FAIL" -eq 0 ] && exit 0 || exit 1
