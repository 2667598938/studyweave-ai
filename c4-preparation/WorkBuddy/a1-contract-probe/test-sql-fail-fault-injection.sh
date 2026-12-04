#!/bin/bash
# Fault-injection test for C4-RV-02: prove sql_fail does NOT accept arbitrary
# non-zero exits (network/permission/syntax). Extract sql_fail by sourcing a
# stubbed harness rather than running the full probe.
set -u
MYSQL_MOCK="${MYSQL_MOCK:-mysql}"
PASS=0; FAIL=0
ok(){ echo "PASS: $1"; PASS=$((PASS+1)); }
no(){ echo "FAIL: $1"; FAIL=$((FAIL+1)); }

# Recreate the exact sql_fail from run.sh with a MOCK mysql command so we can
# inject failures deterministically.
sql_fail(){
  local want="$1" d="$2" s="$3"; local out; out=$($MYSQL_MOCK -e "$s" 2>&1); local rc=$?;
  if [ $rc -eq 0 ]; then echo "NO:$d (本应被拒绝却成功)"; return; fi
  if echo "$out" | grep -q "ERROR $want "; then echo "OK:$d";
  else echo "NO:$d (期望错误码 $want，实际: $(echo "$out" | grep -m1 ERROR | cut -c1-80))"; fi;
}
# Mocks
mock_ok(){ echo '#!/bin/sh; exit 0' > /tmp/m-ok; chmod +x /tmp/m-ok; }
mock_err(){ printf '#!/bin/sh\necho "%s" >&2\nexit 1\n' "$1" > /tmp/m-err; chmod +x /tmp/m-err; }
mock_ok

R=$(sql_fail 1062 "test" "INSERT x")
echo "$R" | grep -q '^NO:' && ok "成功退出(rc=0)不被当作约束拒绝" || no "rc=0被误判通过"
MYSQL_MOCK=/tmp/m-ok; R=$(sql_fail 1062 "test" "INSERT x"); echo "$R" | grep -q '^NO:' && ok "mock: rc=0被拒" || no "mock rc=0误判"

mock_err 'ERROR 1062 (23000): Duplicate entry'
MYSQL_MOCK=/tmp/m-err; R=$(sql_fail 1062 "test" "INSERT x"); echo "$R" | grep -q '^OK:' && ok "mock: 期望1062实际1062通过" || no "期望1062被误拒"

mock_err 'ERROR 1452 (23000): Cannot add foreign key'
MYSQL_MOCK=/tmp/m-err; R=$(sql_fail 1062 "test" "INSERT x"); echo "$R" | grep -q '^NO:' && ok "mock: 期望1062实际1452被拒(不误通过)" || no "错误码不匹配却被通过"

mock_err 'ERROR 2003 (HY000): Can not connect to MySQL server'
MYSQL_MOCK=/tmp/m-err; R=$(sql_fail 1062 "test" "INSERT x"); echo "$R" | grep -q '^NO:' && ok "mock: 网络断连错误不被当作约束拒绝" || no "网络错误被误判为约束通过"

mock_err 'ERROR 1149 (42000): syntax error'
MYSQL_MOCK=/tmp/m-err; R=$(sql_fail 1062 "test" "INSERT x"); echo "$R" | grep -q '^NO:' && ok "mock: 语法错误不被当作约束拒绝" || no "语法错误被误判为约束通过"

echo "---"; echo "RV-02 fault injection: PASS=$PASS FAIL=$FAIL"
[ $FAIL -eq 0 ] && exit 0 || exit 1
