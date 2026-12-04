#!/usr/bin/env python3
"""
G01 (P3-G01) route authority probe.

Contract source (frozen, read-only):
  project-management/preparation/P5-A1-LEGACY-ROUTE-MATRIX.csv
  project-management/preparation/P3-A1-REMAINING-GATES.csv  (P3-G01)

G01 issue: "3 old /api/v1 auth routes collide".
Resolution required: a single authority per path (one handler), not two; legacy
semantics must not be revived for the three routes A1 explicitly does NOT own.

This probe separates three outcomes so that "not implemented yet" is never
reported as PASS and a real duplicate handler is never hidden as "pending":

  PASS     contract satisfied by current tree / running service
  PENDING  not implemented yet (A1 implementation is gated by P3-G06)
  FAIL     actual violation (duplicate handler, or a forbidden legacy route is live)

Static mode runs offline. Dynamic mode (--base-url) adds real HTTP assertions.

Exit code: 0 when no FAIL (PENDING allowed, printed explicitly), 1 on any FAIL.
"""

import argparse
import csv
import json
import os
import re
import sys
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
MATRIX = os.path.join(ROOT, "project-management", "preparation", "P5-A1-LEGACY-ROUTE-MATRIX.csv")
SCAN_DIRS = [
    os.path.join(ROOT, "apps", "core", "src", "main", "java"),
    os.path.join(ROOT, "apps", "web", "src"),
]
SCAN_EXT = (".java", ".ts", ".tsx", ".js", ".mjs")

# Spring / Express style route declarations.
RE_SPRING = re.compile(
    r'@(RequestMapping|PostMapping|GetMapping|PutMapping|DeleteMapping|PatchMapping)\s*\(\s*(?:value\s*=\s*|path\s*=\s*)?"([^"]*)"',
    re.S,
)
RE_EXPRESS = re.compile(
    r'\.(get|post|put|delete|patch)\s*\(\s*[\'"](/[^\'"]*)[\'"]', re.I)
HTTP_METHODS = {"POST", "GET", "PUT", "DELETE", "PATCH"}


def load_matrix():
    """Return [(method, path, a1_operation)] from the frozen legacy matrix."""
    rows = []
    with open(MATRIX, newline="", encoding="utf-8") as fh:
        for rec in csv.reader(fh):
            if not rec or not rec[0].strip() or rec[0].startswith("legacy"):
                continue
            first = rec[0].strip()
            parts = first.split()
            if len(parts) >= 2 and parts[0].upper() in HTTP_METHODS:
                a1_op = rec[2].strip() if len(rec) > 2 else ""
                rows.append((parts[0].upper(), parts[1], a1_op))
    return rows


def scan_handlers():
    """Collect (method, normalized_path, file:line) from the tree."""
    found = []
    for base in SCAN_DIRS:
        if not os.path.isdir(base):
            continue
        for dirpath, _dirnames, filenames in os.walk(base):
            for name in filenames:
                if not name.endswith(SCAN_EXT):
                    continue
                full = os.path.join(dirpath, name)
                try:
                    text = open(full, encoding="utf-8", errors="replace").read()
                except OSError:
                    continue
                is_java = name.endswith(".java")
                for lineno, line in enumerate(text.splitlines(), 1):
                    for m in RE_SPRING.finditer(line):
                        ann, path = m.group(1), m.group(2)
                        methods = {
                            "PostMapping": "POST",
                            "GetMapping": "GET",
                            "PutMapping": "PUT",
                            "DeleteMapping": "DELETE",
                            "PatchMapping": "PATCH",
                        }
                        found.append((methods.get(ann, "ANY"), norm(path), f"{full}:{lineno}"))
                    # Only non-Java sources use Express-style router calls. In Java,
                    # `row.get("state")` is a Map access, not a route; matching it
                    # produced ten false duplicates (audit of this probe itself).
                    if not is_java:
                        for m in RE_EXPRESS.finditer(line):
                            found.append((m.group(1).upper(), norm(m.group(2)), f"{full}:{lineno}"))
    return found


def norm(path):
    """Normalize path parameters and trailing slash for comparison."""
    p = re.sub(r"\{[^}]*\}", "{p}", path.strip())
    p = re.sub(r":[A-Za-z_][A-Za-z0-9_]*", "{p}", p)
    if len(p) > 1:
        p = p.rstrip("/")
    return p


def http_probe(base_url, method, path, timeout=5):
    """Return status code, or None on transport error."""
    url = base_url.rstrip("/") + path
    data = b"{}" if method == "POST" else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status
    except urllib.error.HTTPError as exc:
        return exc.code
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="", help="e.g. http://127.0.0.1:8080 (enables HTTP assertions)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    matrix = load_matrix()
    handlers = scan_handlers()

    results = []

    def add(check, target, outcome, detail):
        results.append({"check": check, "target": target, "outcome": outcome, "detail": detail})

    # 1) No duplicate handler per (method, path) anywhere in the tree.
    seen = {}
    for method, path, where in handlers:
        seen.setdefault((method, path), []).append(where)
    dupes = {k: v for k, v in seen.items() if len(v) > 1}
    if dupes:
        for (method, path), wheres in dupes.items():
            add("single-handler", f"{method} {path}", "FAIL", "duplicate: " + ", ".join(wheres))
    else:
        add("single-handler", "all declared routes", "PASS",
            f"{len(handlers)} handler declaration(s), 0 duplicate")

    # 2) Per legacy route: forbidden ones must have zero handlers; owned ones exactly one.
    for method, legacy_path, a1_op in matrix:
        owned = a1_op.upper() not in ("NONE", "")
        hits = [w for (m, p, w) in handlers if m == method and p == norm(legacy_path)]
        target = f"{method} {legacy_path}"
        if not owned:
            if hits:
                add("forbidden-legacy", target, "FAIL",
                    f"A1 owns no handler but {len(hits)} found: " + ", ".join(hits))
            else:
                add("forbidden-legacy", target, "PASS", "0 handler, as required")
        else:
            if len(hits) == 1:
                add("owned-single", target, "PASS", f"1 handler: {hits[0]}")
            elif len(hits) == 0:
                add("owned-single", target, "PENDING", "not implemented (A1 gated by P3-G06)")
            else:
                add("owned-single", target, "FAIL", f"{len(hits)} handlers: " + ", ".join(hits))

    # 3) Dynamic assertions only when a base URL is supplied.
    if args.base_url:
        for method, legacy_path, a1_op in matrix:
            owned = a1_op.upper() not in ("NONE", "")
            code = http_probe(args.base_url, method, legacy_path)
            target = f"{method} {legacy_path}"
            if code is None:
                add("http", target, "FAIL", "transport error (service unreachable)")
            elif not owned:
                add("http", target, "PASS" if code == 404 else "FAIL",
                    f"status={code} (must be 404: no A1 route)")
            else:
                add("http", target, "PASS" if code != 404 else "PENDING",
                    f"status={code} (404 means not implemented yet)")
    else:
        add("http", "all legacy routes", "PENDING",
            "no --base-url supplied; dynamic evidence requires a running A1 service")

    counts = {"PASS": 0, "PENDING": 0, "FAIL": 0}
    for r in results:
        counts[r["outcome"]] += 1

    if args.json:
        print(json.dumps({"counts": counts, "results": results}, ensure_ascii=False, indent=2))
    else:
        for r in results:
            print(f"[{r['outcome']:7}] {r['check']:16} {r['target']:38} {r['detail']}")
        print()
        print(f"PASS={counts['PASS']} PENDING={counts['PENDING']} FAIL={counts['FAIL']} total={len(results)}")

    return 1 if counts["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main())
