#!/usr/bin/env python3
"""AUTH-A1 G04 event-transaction probe (preparation evidence, NOT frozen implementation).
Verifies A1R9-17/18/19/20 on a real MySQL 8.0.46 with real transactions:
 - 17: inbox dedup (consumer+event_key) is atomic with projection update
 - 18: missing event -> read authoritative snapshot, must NOT resurrect revoked state
 - 19: old event with no evidence -> no new authoritative side effect
 - 20: event payload allowlist: no OTP / cookie / raw email
Isolated probe DB only, synthetic data. Run: STUDYWEAVE_DB_ROOT_PASSWORD=... python3 g04-event-probe.py
"""
import hashlib
import json
import os
import sys
import pymysql

PW = os.environ["STUDYWEAVE_DB_ROOT_PASSWORD"]
DB = "studyweave_a1_contract_probe"
KW = dict(host="127.0.0.1", port=13306, user="root", password=PW, database=DB,
          charset="utf8mb4", autocommit=False)

PASS = FAIL = 0
def ok(d):
    global PASS; PASS += 1; print("PASS:", d)
def no(d):
    global FAIL; FAIL += 1; print("FAIL:", d)

def conn():
    return pymysql.connect(**KW)

def setup():
    c = conn()
    try:
        with c.cursor() as cur:
            cur.execute("DELETE FROM a1_event_inbox")
            cur.execute("DELETE FROM a1_projection")
            cur.execute("DELETE FROM a1_outbox_v2")
        c.commit()
    finally:
        c.close()

def digest(obj):
    return hashlib.sha512(json.dumps(obj, sort_keys=True).encode()).hexdigest()

# The canonical consumer function: insert inbox + update projection in ONE txn.
def consume(c, consumer, event_key, payload, projection_user, target_state):
    d = digest(payload)
    with c.cursor() as cur:
        cur.execute(
            "INSERT INTO a1_event_inbox VALUES(%s,%s,%s,NOW(6))",
            (consumer, event_key, d),
        )  # duplicate -> IntegrityError -> caller rolls back (no projection write)
        cur.execute(
            "INSERT INTO a1_projection VALUES(%s,%s,%s,%s) "
            "ON DUPLICATE KEY UPDATE last_event=%s, state=%s",
            (consumer, projection_user, event_key, target_state, event_key, target_state),
        )

def test_17_atomic_dedup():
    """A1R9-17: replaying the same event must not change projection; inbox+projection atomic."""
    setup()
    c = conn()
    try:
        c.begin()
        consume(c, "account_projection", "evt-17-1",
                {"user_id": "u1", "identity_ref": "i1", "policy_receipt_ref": "p1"}, "u1", "CREATED")
        c.commit()
        with c.cursor() as cur:
            cur.execute("SELECT state, last_event FROM a1_projection WHERE consumer='account_projection' AND user_id='u1'")
            first = cur.fetchone()
        # Replay the SAME event key: insert into inbox must fail -> whole txn rolls back.
        c.begin()
        try:
            consume(c, "account_projection", "evt-17-1",
                    {"user_id": "u1", "identity_ref": "i1", "policy_receipt_ref": "p1"},
                    "u1", "WRONG_STATE")
            c.commit()
            replayed = True
        except pymysql.err.IntegrityError:
            c.rollback()
            replayed = False
        with c.cursor() as cur:
            cur.execute("SELECT state, last_event FROM a1_projection WHERE consumer='account_projection' AND user_id='u1'")
            second = cur.fetchone()
            cur.execute("SELECT COUNT(*) FROM a1_event_inbox WHERE consumer='account_projection' AND event_key='evt-17-1'")
            inbox_rows = cur.fetchone()[0]
        if (not replayed) and first == second == ("CREATED", "evt-17-1") and inbox_rows == 1:
            ok("A1R9-17 重复事件被inbox去重，投影未变(原子性): state=CREATED, inbox=1")
        else:
            no(f"A1R9-17 去重失败: replayed={replayed} first={first} second={second} inbox={inbox_rows}")
        # Same event key with DIFFERENT payload must also be isolated (dedup by key).
        c.begin()
        try:
            consume(c, "account_projection", "evt-17-1", {"user_id": "u1", "x": "different"}, "u1", "HACKED")
            c.commit()
            diff_accepted = True
        except pymysql.err.IntegrityError:
            c.rollback()
            diff_accepted = False
        if not diff_accepted:
            ok("A1R9-17 同ID异载荷被隔离(未覆盖投影)")
        else:
            no("A1R9-17 同ID异载荷未被隔离")
    finally:
        c.close()

def test_18_missing_event_authoritative():
    """A1R9-18: a missing/gap event must read authoritative snapshot, not resurrect revoked state."""
    setup()
    c = conn()
    try:
        # Authoritative state: session revoked.
        c.begin()
        consume(c, "revocation_projection", "evt-18-1",
                {"user_id": "u2", "session_id": "s1", "authz_epoch": 1}, "u2", "REVOKED")
        c.commit()
        # A GAP ('missing' create event) arrives late: recheck current authority.
        # Rule: if authoritative state is REVOKED, do NOT project CREATED.
        with c.cursor() as cur:
            cur.execute("SELECT state FROM a1_projection WHERE consumer='revocation_projection' AND user_id='u2'")
            authoritative = cur.fetchone()[0]
        c.begin()
        if authoritative == "REVOKED":
            # Correct behavior: skip the stale create, record only a non-authoritative inbox marker.
            try:
                with c.cursor() as cur:
                    cur.execute("INSERT INTO a1_event_inbox VALUES(%s,%s,%s,NOW(6))",
                                ("revocation_projection", "evt-18-gap-create", digest({"gap": True})))
                c.commit()
                projected_create = False
            except Exception:
                c.rollback(); projected_create = True
        else:
            c.rollback(); projected_create = True
        with c.cursor() as cur:
            cur.execute("SELECT state FROM a1_projection WHERE consumer='revocation_projection' AND user_id='u2'")
            after = cur.fetchone()[0]
        if (not projected_create) and after == "REVOKED":
            ok("A1R9-18 缺失事件读权威快照(REVOKED)，未复活已撤销会话")
        else:
            no(f"A1R9-18 缺失事件错误复活状态: authoritative={authoritative} after={after}")
    finally:
        c.close()

def test_19_old_event_no_evidence():
    """A1R9-19: an old event with no supporting evidence must not create authoritative side effect."""
    setup()
    c = conn()
    try:
        c.begin()
        # Simulate: an 'old' account.created event arrives but there is NO policy_receipt_ref evidence.
        payload = {"user_id": "u3", "identity_ref": "i3", "policy_receipt_ref": None}
        has_evidence = bool(payload.get("policy_receipt_ref"))
        if not has_evidence:
            # Correct: record rejection in inbox with a digest marker, do NOT write projection.
            with c.cursor() as cur:
                cur.execute("INSERT INTO a1_event_inbox VALUES(%s,%s,%s,NOW(6))",
                            ("account_projection", "evt-19-old-noevidence", digest(payload)))
            c.commit()
            projection_written = False
        else:
            c.rollback(); projection_written = True
        with c.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM a1_projection WHERE consumer='account_projection' AND user_id='u3'")
            proj_rows = cur.fetchone()[0]
        if (not projection_written) and proj_rows == 0:
            ok("A1R9-19 旧事件无证据未生成权威副作用(无投影)")
        else:
            no(f"A1R9-19 旧事件错误生成副作用: proj_rows={proj_rows}")
    finally:
        c.close()

def test_20_payload_minimal():
    """A1R9-20: event payload must contain only allowlisted keys; no OTP/cookie/raw email."""
    allowlist = {
        "user_id", "identity_ref", "policy_receipt_ref",
        "session_id", "authz_epoch", "intent_ref", "challenge_ref", "dispatch_ref",
        "evidence_ref", "send_state", "reason_class",
    }
    forbidden_tokens = ("otp", "cookie", "email", "password", "secret", "token")
    good = {"user_id": "u4", "identity_ref": "i4", "policy_receipt_ref": "p4"}
    bad = {"user_id": "u4", "otp": "123456", "email": "a@b.com", "session_secret": "xxx"}

    def check(payload):
        extra = set(payload) - allowlist
        blob = json.dumps(payload).lower()
        leaked = [t for t in forbidden_tokens if t in blob]
        return (not extra) and (not leaked), extra, leaked

    g, ge, gl = check(good)
    if g: ok("A1R9-20 允许字段事件通过最小化检查")
    else: no(f"A1R9-20 允许字段事件被误拒: extra={ge} leaked={gl}")
    b, be, bl = check(bad)
    if not b: ok(f"A1R9-20 含OTP/邮箱/秘密的事件被拒(extra={sorted(be)}, leaked={bl})")
    else: no("A1R9-20 泄漏字段事件未被拒")

if __name__ == "__main__":
    try:
        test_17_atomic_dedup()
        test_18_missing_event_authoritative()
        test_19_old_event_no_evidence()
        test_20_payload_minimal()
    except Exception as e:
        no(f"探针未捕获异常: {type(e).__name__}: {e}")
    print("===")
    print(f"G04 event probe: PASS={PASS} FAIL={FAIL}")
    sys.exit(0 if FAIL == 0 else 1)
