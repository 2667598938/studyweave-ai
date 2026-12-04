#!/usr/bin/env python3
"""AUTH-A1 G03 preparation: real two-connection lock verification (NOT frozen implementation).
Verifies A1R9-12 (no cap oversell under FOR UPDATE), A1R9-13 (FK implicit lock),
A1R9-14 (deadlock retry after rollback). Isolated probe DB only; synthetic data.
Run: STUDYWEAVE_DB_ROOT_PASSWORD=... python3 g03-lock-probe.py
(pymysql required; connects via 127.0.0.1:13306 loopback forwarder.)
"""
import os
import sys
import threading
import time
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
            cur.execute("DELETE FROM a1_auth_limit_buckets")
            cur.execute("DELETE FROM a1_auth_sessions")
            cur.execute("DELETE FROM a1_login_identities")
            # A6-09 bucket with cap=1 for oversell test.
            cur.execute("INSERT INTO a1_auth_limit_buckets VALUES('g03',REPEAT('b',64),'2026-03-01','2026-03-02',0,0,1)")
            # identity + session for FK implicit lock test.
            cur.execute("INSERT INTO a1_login_identities VALUES('g03',1,'EMAIL',REPEAT('c',64),1,NULL)")
        c.commit()
    finally:
        c.close()

# A1R9-12: two connections both try to reserve the only slot (cap=1) under FOR UPDATE.
# Each: BEGIN; SELECT ... FOR UPDATE; if used<cap then used=used+1; COMMIT.
results = []
def try_reserve(idx):
    c = conn()
    try:
        with c.cursor() as cur:
            cur.execute("SELECT used, cap FROM a1_auth_limit_buckets WHERE environment='g03' AND bucket_digest=REPEAT('b',64) AND window_start='2026-03-01' FOR UPDATE")
            row = cur.fetchone()
            used, cap = row
            if used < cap:
                cur.execute("UPDATE a1_auth_limit_buckets SET used=used+1 WHERE environment='g03' AND bucket_digest=REPEAT('b',64) AND window_start='2026-03-01'")
                c.commit()
                results.append((idx, "reserved"))
            else:
                c.rollback()
                results.append((idx, "rejected"))
    except Exception as e:
        try: c.rollback()
        except Exception: pass
        results.append((idx, "error:" + str(e)[:60]))
    finally:
        c.close()

def test_oversell():
    setup()
    t1 = threading.Thread(target=try_reserve, args=(1,))
    t2 = threading.Thread(target=try_reserve, args=(2,))
    t1.start(); t2.start(); t1.join(); t2.join()
    c = conn()
    try:
        with c.cursor() as cur:
            cur.execute("SELECT used FROM a1_auth_limit_buckets WHERE environment='g03' AND bucket_digest=REPEAT('b',64)")
            used = cur.fetchone()[0]
    finally:
        c.close()
    reserved = sum(1 for _, r in results if r == "reserved")
    if used == 1 and reserved == 1:
        ok(f"A1R9-12 双连接并发 cap=1 仅1次成功(used={used}, results={results})")
    else:
        no(f"A1R9-12 超卖! used={used}, reserved={reserved}, results={results}")

# A1R9-13: FK implicit lock — inserting a session referencing identity holds a shared
# lock on the parent row; a concurrent delete of the parent must block until commit.
def test_fk_implicit_lock():
    setup()
    c1 = conn(); c2 = conn()
    blocked = {"v": False}
    done = {"v": False}
    def child_insert():
        try:
            with c1.cursor() as cur:
                cur.execute("INSERT INTO a1_auth_sessions VALUES('g03',1,1,1,1,REPEAT('d',64),'2026-03-01','2026-03-02')")
            c1.commit()
        except Exception:
            c1.rollback()
        done["v"] = True
    def parent_delete():
        time.sleep(0.3)  # let child insert first and hold the FK shared lock
        c2.begin()
        try:
            with c2.cursor() as cur:
                cur.execute("DELETE FROM a1_login_identities WHERE environment='g03' AND id=1")
            c2.commit()
        except Exception:
            c2.rollback()
        blocked["v"] = True
    # Start child transaction WITHOUT commit to hold the FK lock.
    with c1.cursor() as cur:
        cur.execute("INSERT INTO a1_auth_sessions VALUES('g03',1,1,2,1,REPEAT('e',64),'2026-03-01','2026-03-02')")
    # parent delete in another connection should block
    t = threading.Thread(target=parent_delete); t.start()
    time.sleep(1.0)
    if not blocked["v"]:
        ok("A1R9-13 FK隐式锁: 子事务未提交时父行删除被阻塞(真实双连接)")
    else:
        no("A1R9-13 FK隐式锁: 父行删除未被阻塞")
    c1.commit()  # release lock -> parent delete can proceed
    t.join(10)
    c1.close(); c2.close()

# A1R9-14: deadlock retry — two connections lock bucket rows in opposite order;
# InnoDB detects deadlock and one txn must roll back; retrying the rolled-back
# txn with the same key then succeeds (no partial IO).
def test_deadlock_retry():
    c = conn()
    try:
        with c.cursor() as cur:
            cur.execute("DELETE FROM a1_auth_limit_buckets WHERE environment IN ('dl')")
            cur.execute("INSERT INTO a1_auth_limit_buckets VALUES('dl',REPEAT('a',64),'2026-04-01','2026-04-02',0,0,10)")
            cur.execute("INSERT INTO a1_auth_limit_buckets VALUES('dl',REPEAT('b',64),'2026-04-01','2026-04-02',0,0,10)")
        c.commit()
    finally:
        c.close()
    err = {"a": None, "b": None}
    def worker(order, key):
        c = conn()
        try:
            c.begin()
            with c.cursor() as cur:
                for d in order:
                    cur.execute(f"SELECT used FROM a1_auth_limit_buckets WHERE environment='dl' AND bucket_digest=REPEAT('{d}',64) AND window_start='2026-04-01' FOR UPDATE")
                    time.sleep(0.2)
                cur.execute("UPDATE a1_auth_limit_buckets SET used=used+1 WHERE environment='dl' AND bucket_digest=REPEAT('a',64)")
            c.commit()
            err[key] = None
        except Exception as e:
            c.rollback()
            err[key] = str(e)
        finally:
            c.close()
    t1 = threading.Thread(target=worker, args=("ab", "a"))
    t2 = threading.Thread(target=worker, args=("ba", "b"))
    t1.start(); t2.start(); t1.join(); t2.join()
    deadlock = any(e and "Deadlock" in e for e in err.values())
    if deadlock:
        ok("A1R9-14 InnoDB检测到死锁且一事务回滚(真实双连接)")
        # Retry the failed transaction with the same key (canonical order) -> should succeed.
        key = "a" if err.get("a") else "b"
        c = conn()
        try:
            c.begin()
            with c.cursor() as cur:
                cur.execute("SELECT used FROM a1_auth_limit_buckets WHERE environment='dl' AND bucket_digest=REPEAT('a',64) FOR UPDATE")
                cur.execute("UPDATE a1_auth_limit_buckets SET used=used+1 WHERE environment='dl' AND bucket_digest=REPEAT('a',64)")
            c.commit()
            ok(f"A1R9-14 回滚后同键重试成功(失败方={key})")
        except Exception as e:
            c.rollback()
            no(f"A1R9-14 重试失败: {e}")
        finally:
            c.close()
    else:
        no(f"A1R9-14 未观察到死锁(err={err})")

if __name__ == "__main__":
    try:
        test_oversell()
        test_fk_implicit_lock()
        test_deadlock_retry()
    except Exception as e:
        no(f"探针未捕获异常: {type(e).__name__}: {e}")
    print("===")
    print(f"G03 lock probe: PASS={PASS} FAIL={FAIL}")
    sys.exit(0 if FAIL == 0 else 1)
