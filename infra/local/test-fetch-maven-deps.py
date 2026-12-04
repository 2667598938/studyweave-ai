#!/usr/bin/env python3
"""Regression tests for A0-SC-02 remediation (checksum verification).
Pure/local tests: no network, no real artifact downloads.
Run: python3 test-fetch-maven-deps.py
"""
import importlib.util
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TARGET = os.path.join(HERE, "fetch-maven-deps.py")
spec = importlib.util.spec_from_file_location("fd", TARGET)
fd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fd)

PASS = FAIL = 0
def ok(d):
    global PASS; PASS += 1; print("PASS:", d)
def no(d):
    global FAIL; FAIL += 1; print("FAIL:", d)

# sha512_of correctness against a known vector (empty file).
with tempfile.TemporaryDirectory() as td:
    empty = os.path.join(td, "empty")
    open(empty, "wb").close()
    known = "cf83e1357eefb8bdf1542850d66d8007d620e4050b5715dc83f4a921d36ce9ce" \
            "47d0d13c5d85f2b0ff8318d2877eec2f63b931bd47417a81a538327af927da3e"
    if fd.sha512_of(empty) == known: ok("sha512_of 与已知空文件哈希一致")
    else: no("sha512_of 哈希错误")
    if fd.sha512_of(os.path.join(td, "missing")) is None: ok("sha512_of 缺失文件返回None")
    else: no("sha512_of 缺失文件未返回None")

    # fetch_checksum rejects malformed sidecars (via monkeypatch of subprocess).
    class R:
        def __init__(self, out, rc=0): self.stdout = out; self.returncode = rc
    orig = fd.subprocess.run
    try:
        fd.subprocess.run = lambda *a, **k: R("not a checksum\n")
        if fd.fetch_checksum("http://x") is None: ok("fetch_checksum 拒绝非hex内容")
        else: no("fetch_checksum 接受了非hex")
        fd.subprocess.run = lambda *a, **k: R("A" * 128 + "\n")
        if fd.fetch_checksum("http://x", "sha512") == "a" * 128: ok("fetch_checksum 接受合法sha512并小写化")
        else: no("fetch_checksum 合法sha512处理错误")
        fd.subprocess.run = lambda *a, **k: R("a" * 128 + "  filename\n")
        if fd.fetch_checksum("http://x", "sha512") == "a" * 128: ok("fetch_checksum 解析带文件名的sidecar")
        else: no("fetch_checksum 带文件名解析错误")
    finally:
        fd.subprocess.run = orig

    # verify_artifact: missing file fails closed.
    good = os.path.join(td, "art.jar")
    okv, why = fd.verify_artifact(os.path.join(td, "nope.jar"), "http://x")
    if (not okv) and why == "MISSING": ok("verify_artifact 缺失文件 fail-closed")
    else: no(f"verify_artifact 缺失文件处理错误: {okv}/{why}")

    # verify_artifact: matching checksum passes; mismatch fails.
    with open(good, "wb") as f: f.write(b"hello studyweave")
    digest = fd.sha512_of(good)
    orig = fd.fetch_checksum
    try:
        fd.fetch_checksum = lambda url, algo="sha512": digest
        if fd.verify_artifact(good, "http://x")[0]: ok("verify_artifact 匹配校验通过")
        else: no("verify_artifact 匹配校验失败")
        fd.fetch_checksum = lambda url, algo="sha512": "0" * 128
        if not fd.verify_artifact(good, "http://x")[0]: ok("verify_artifact 不匹配校验拒绝")
        else: no("verify_artifact 未拒绝不匹配")
        fd.fetch_checksum = lambda url, algo="sha512": None
        okv, why = fd.verify_artifact(good, "http://x")
        if (not okv) and why == "UNVERIFIED": ok("verify_artifact 无sidecar标记UNVERIFIED而非信任")
        else: no(f"verify_artifact UNVERIFIED处理错误: {okv}/{why}")
    finally:
        fd.fetch_checksum = orig

    # fetch(): cached file with failing checksum must be rejected then fail closed.
    orig = fd.fetch_checksum
    try:
        fd.fetch_checksum = lambda url, algo="sha512": "0" * 128
        with open(good, "wb") as f: f.write(b"tampered cache")
        # No network available: after removing bad cache, download fails -> ok False.
        okv, code = fd.fetch("http://127.0.0.1:1/never", good)
        if (not okv) and code == -1: ok("fetch 缓存校验失败返回完整性错误码-1(fail closed)")
        else: no(f"fetch 缓存校验失败处理错误: {okv}/{code}")
    finally:
        fd.fetch_checksum = orig

    # Config: no hardcoded absolute path to another user's home.
    src = open(TARGET).read()
    if "/home/hatch/" not in src: ok("无硬编码 /home/hatch 路径")
    else: no("仍存在硬编码 /home/hatch 路径")

print("---")
# Audit C5-A1-09: optional JAR semantics for pom-packaged artifacts.
#   genuine 404  -> acceptable (no JAR published)
#   code -1      -> checksum failure, must fail closed
with tempfile.TemporaryDirectory() as td:
    orig_ensure = fd.ensure_artifact
    orig_gav = fd.gav_path
    try:
        fd.gav_path = lambda g, a, v, ext: os.path.join(td, f"{a}-{v}.{ext}")

        # case 1: pom ok, jar 404 -> success, no jar recorded
        def ensure_404(g, a, v, ext):
            return (True, 200) if ext == "pom" else (False, 404)
        fd.ensure_artifact = ensure_404
        ok1, why1 = fd.install_artifact("g", "a", "v", "pom")
        if ok1 and why1 is None:
            ok("pom 打包且 JAR 404 视为可接受")
        else:
            no(f"pom 打包且 JAR 404 被误判: ok={ok1} why={why1}")

        # case 2: pom ok, jar integrity failure (-1) -> must fail closed
        def ensure_bad(g, a, v, ext):
            return (True, 200) if ext == "pom" else (False, -1)
        fd.ensure_artifact = ensure_bad
        ok2, why2 = fd.install_artifact("g", "a", "v", "pom")
        if (not ok2) and why2 == "jar(optional-verify)":
            ok("pom 打包但 JAR 校验失败时 fail closed")
        else:
            no(f"optional JAR 校验失败被放过: ok={ok2} why={why2}")
    finally:
        fd.ensure_artifact = orig_ensure
        fd.gav_path = orig_gav

print(f"fetch-maven-deps regression: PASS={PASS} FAIL={FAIL}")
sys.exit(0 if FAIL == 0 else 1)
