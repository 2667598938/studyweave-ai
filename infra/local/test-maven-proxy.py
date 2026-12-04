#!/usr/bin/env python3
"""Regression tests for A0-SC-01 remediation (maven-proxy allowlist).
Tests pure predicates + a real loopback CONNECT rejection. No real egress.
Run: HTTPS_PROXY=http://user:tok@127.0.0.1:9 python3 test-maven-proxy.py
"""
import importlib.util
import os
import socket
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PROXY = os.path.join(HERE, "maven-proxy.py")

# Load the proxy module with a synthetic HTTPS_PROXY so build_upstream_auth works.
os.environ.setdefault("HTTPS_PROXY", "http://user:token@127.0.0.1:9")
spec = importlib.util.spec_from_file_location("mp", PROXY)
mp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mp)

PASS = FAIL = 0
def ok(d):
    global PASS
    PASS += 1; print("PASS:", d)
def no(d):
    global FAIL
    FAIL += 1; print("FAIL:", d)

# parse_target
if mp.parse_target("repo.maven.apache.org:443") == ("repo.maven.apache.org", 443): ok("parse_target 正常 host:port")
else: no("parse_target 正常 host:port")
if mp.parse_target("REPO.MAVEN.APACHE.ORG:443") == ("repo.maven.apache.org", 443): ok("parse_target 小写化")
else: no("parse_target 小写化")
for bad in ["evil.com:443 repo.maven.apache.org:443", "user@repo.maven.apache.org:443",
            "repo.maven.apache.org:443/path", "[::1]:443", "repo.maven.apache.org",
            "", "host:notaport", "host:"]:
    if mp.parse_target(bad) is None: ok(f"parse_target 拒绝畸形输入: {bad[:30]!r}")
    else: no(f"parse_target 未拒绝畸形输入: {bad[:30]!r}")
# A syntactically valid but non-allowlisted target parses fine; is_allowed rejects it.
if mp.parse_target("127.0.0.1:22") == ("127.0.0.1", 22): ok("parse_target 正确解析合法格式(白名单由is_allowed拒绝)")
else: no("parse_target 合法格式解析异常")

# is_allowed allowlist
for good in ["repo.maven.apache.org:443", "mirrors.tencent.com:443", "repo1.maven.org:443"]:
    if mp.is_allowed(good): ok(f"is_allowed 允许: {good}")
    else: no(f"is_allowed 误拒: {good}")
for bad in ["evil.com:443", "192.168.1.1:443", "127.0.0.1:22", "repo.maven.apache.org:8080",
            "notrepo.maven.apache.org.evil.com:443", "repo.maven.apache.org:443 evil:443"]:
    if not mp.is_allowed(bad): ok(f"is_allowed 拒绝: {bad}")
    else: no(f"is_allowed 未拒绝: {bad}")

# Real loopback CONNECT to a non-allowlisted target must get 403 (no egress).
def real_connect_rejection():
    srv = mp.Server(("127.0.0.1", 0), mp.Handler)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True); t.start()
    try:
        c = socket.create_connection(("127.0.0.1", port), timeout=5)
        c.sendall(b"CONNECT evil.com:443 HTTP/1.1\r\nHost: evil.com:443\r\n\r\n")
        resp = c.recv(200); c.close()
        return b"403" in resp
    finally:
        srv.shutdown(); srv.server_close()

if real_connect_rejection(): ok("真实loopback CONNECT 非白名单 -> 403 (无外联)")
else: no("真实loopback CONNECT 非白名单未被拒")

print("---")
print(f"maven-proxy regression: PASS={PASS} FAIL={FAIL}")
sys.exit(0 if FAIL == 0 else 1)
