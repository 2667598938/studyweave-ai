#!/bin/bash
# AUTH-A1 candidate constraint probe runner (G02 preparation evidence, NOT frozen implementation).
# Runs candidate DDL + positive/negative constraint cases against an ISOLATED probe DB.
# Never touches studyweave_a0 or production.
# Usage: STUDYWEAVE_DB_ROOT_PASSWORD=... bash a1-contract-probe/run.sh
set -u
DIR="$(cd "$(dirname "$0")" && pwd)"
DB="studyweave_a1_contract_probe"
PW="${STUDYWEAVE_DB_ROOT_PASSWORD:?must be set}"
# Explicit docker exec -i so stdin redirect actually reaches mysql inside the container.
MYSQL_BASE="docker exec studyweave-a0-mysql mysql -u root -p$PW $DB"
sql_in(){ docker exec -i studyweave-a0-mysql mysql -u root -p"$PW" "$DB" 2>/dev/null; }
PASS=0; FAIL=0
ok(){ echo "PASS: $1"; PASS=$((PASS+1)); }
no(){ echo "FAIL: $1"; FAIL=$((FAIL+1)); }

echo "=== 应用候选 DDL（显式 docker exec -i）==="
if sql_in < "$DIR/schema.sql" >/dev/null 2>&1; then ok "候选DDL应用成功(真实MySQL 8.0.46)"; else no "候选DDL应用失败"; fi
# Verify tables really exist before any case (prevents empty-table false negatives).
# Require the 4 G02 tables to exist; do NOT assert an exact total because
# G03/G04 probes add their own tables to the same isolated probe DB.
MISSING=$($MYSQL_BASE -N -e "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='$DB' AND table_name IN ('a1_login_identities','a1_auth_sessions','a1_auth_limit_buckets','a1_outbox')" 2>/dev/null)
[ "$MISSING" = "4" ] && ok "G02必需的4张候选表确实存在($MISSING)" || { no "G02候选表缺失(找到$MISSING/4)"; echo "中止: 表不存在时负例无意义"; exit 1; }

sql_ok(){ local d="$1" s="$2"; if $MYSQL_BASE -e "$s" >/dev/null 2>&1; then ok "$d"; else no "$d"; fi; }
# C4-RV-02: a negative case must fail with the EXPECTED MySQL error code,
# not with any non-zero exit (network/permission/syntax errors must not pass).
# Usage: sql_fail EXPECTED_ERRNO DESCRIPTION SQL
sql_fail(){ local want="$1" d="$2" s="$3"; local out; out=$($MYSQL_BASE -e "$s" 2>&1); local rc=$?;
  if [ $rc -eq 0 ]; then no "$d (本应被拒绝却成功)"; return; fi
  if echo "$out" | grep -q "ERROR $want "; then ok "$d (MySQL错误码 $want 符合期望)";
  else no "$d (期望错误码 $want，实际: $(echo "$out" | grep -m1 ERROR | cut -c1-80))"; fi; }
rowcount(){ $MYSQL_BASE -N -e "SELECT COUNT(*) FROM $1" 2>/dev/null; }

echo "=== A6-06 identity namespace 唯一性 ==="
sql_ok "正例: 插入 identity (env=prod,id=1,provider=EMAIL,user=1)" \
  "INSERT INTO a1_login_identities VALUES('prod',1,'EMAIL',REPEAT('a',64),1,1)"
[ "$(rowcount a1_login_identities)" -ge 1 ] && ok "正例数据确实落库(否则负例无效)" || no "正例数据未落库"
sql_fail 1062 "负例: 重复 namespace (同env+provider+key_digest 应拒绝)" \
  "INSERT INTO a1_login_identities VALUES('prod',2,'EMAIL',REPEAT('a',64),2,NULL)"
sql_ok "正例: 不同namespace允许 (provider=PHONE)" \
  "INSERT INTO a1_login_identities VALUES('prod',3,'PHONE',REPEAT('a',64),1,NULL)"

echo "=== A6-06 session FK + secret UNIQUE + expiry CHECK ==="
sql_ok "正例: 合法session (FK指向identity)" \
  "INSERT INTO a1_auth_sessions VALUES('prod',1,1,1,1,REPEAT('b',64),'2026-01-01 00:00:00','2026-01-02 00:00:00')"
[ "$(rowcount a1_auth_sessions)" -ge 1 ] && ok "session正例数据确实落库" || no "session正例数据未落库"
sql_fail 1452 "负例: FK违约 (identity_ref不存在应拒绝)" \
  "INSERT INTO a1_auth_sessions VALUES('prod',1,999,1,1,REPEAT('c',64),'2026-01-01','2026-01-02')"
sql_fail 1062 "负例: secret_digest重复应拒绝" \
  "INSERT INTO a1_auth_sessions VALUES('prod',1,1,2,1,REPEAT('b',64),'2026-01-01','2026-01-02')"
sql_fail 3819 "负例: idle>absolute 违反CHECK应拒绝" \
  "INSERT INTO a1_auth_sessions VALUES('prod',1,1,3,1,REPEAT('d',64),'2026-01-03','2026-01-02')"

echo "=== A6-09 bucket PK + CHECK window ==="
sql_ok "正例: 合法bucket" \
  "INSERT INTO a1_auth_limit_buckets VALUES('prod',REPEAT('e',64),'2026-01-01','2026-01-02',0,0,100)"
[ "$(rowcount a1_auth_limit_buckets)" -ge 1 ] && ok "bucket正例数据确实落库" || no "bucket正例数据未落库"
sql_fail 1062 "负例: 重复PK (同env+digest+window_start 应拒绝)" \
  "INSERT INTO a1_auth_limit_buckets VALUES('prod',REPEAT('e',64),'2026-01-01','2026-01-03',0,0,100)"
sql_fail 3819 "负例: window_end<=window_start 违反CHECK应拒绝" \
  "INSERT INTO a1_auth_limit_buckets VALUES('prod',REPEAT('f',64),'2026-01-02','2026-01-01',0,0,100)"

echo "=== A1R9-05 U64 边界 ==="
sql_ok "正例: BIGINT UNSIGNED 最大值 18446744073709551615 可写" \
  "INSERT INTO a1_auth_limit_buckets VALUES('prod',REPEAT('9',64),'2026-02-01','2026-02-02',0,0,18446744073709551615)"
U64READ=$($MYSQL_BASE -N -e "SELECT cap FROM a1_auth_limit_buckets WHERE bucket_digest=REPEAT('9',64)" 2>/dev/null)
[ "$U64READ" = "18446744073709551615" ] && ok "U64最大值正确读出($U64READ)" || no "U64读出异常($U64READ)"
sql_fail 1264 "负例: 超U64最大值 18446744073709551616 应拒绝" \
  "INSERT INTO a1_auth_limit_buckets VALUES('prod',REPEAT('8',64),'2026-02-01','2026-02-02',0,0,18446744073709551616)"

echo "=== A6-12 outbox 唯一性 + U64版本 ==="
sql_ok "正例: 合法outbox事件" \
  "INSERT INTO a1_outbox(event_key,environment,aggregate_type,aggregate_id,aggregate_version,event_type) VALUES(REPEAT('1',64),'prod','USER','1',1,'auth.account.created.v1')"
[ "$(rowcount a1_outbox)" -ge 1 ] && ok "outbox正例数据确实落库" || no "outbox正例数据未落库"
sql_fail 1062 "负例: 重复event_key应拒绝" \
  "INSERT INTO a1_outbox(event_key,environment,aggregate_type,aggregate_id,aggregate_version,event_type) VALUES(REPEAT('1',64),'prod','USER','2',2,'auth.account.created.v1')"
sql_fail 1062 "负例: 重复aggregate_version应拒绝" \
  "INSERT INTO a1_outbox(event_key,environment,aggregate_type,aggregate_id,aggregate_version,event_type) VALUES(REPEAT('2',64),'prod','USER','1',1,'auth.account.created.v1')"

echo "---"
echo "A1 contract probe: PASS=$PASS FAIL=$FAIL"
[ "$FAIL" -eq 0 ] && exit 0 || exit 1
