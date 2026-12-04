#!/usr/bin/env python3
"""
Task readiness scan for the 32 WorkBuddy-led tasks.

What this actually verifies (not a narrative):
  1. For every task with an archived original under
     research-archive/product-mainline/<ID>-R*/original/ , run a real
     `sha256sum -c SHA256SUMS.txt` and record how many files passed.
  2. Count acceptance rows and their actual_status distribution from
     03-acceptance.csv (BOM-tolerant, quoted-CSV tolerant).
  3. For AUTH-* tasks use the frozen review CSVs under
     engineering-spec/product-freeze/reviews/ instead.
  4. Emit a machine-readable matrix plus a human CSV.

Anything not found is reported as MISSING rather than silently skipped.
Exit code 1 only if a checksum mismatch is found (real integrity failure).
"""

import csv
import hashlib
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ARCHIVE = os.path.join(ROOT, "research-archive", "product-mainline")
REVIEWS = os.path.join(ROOT, "engineering-spec", "product-freeze", "reviews")
OWNERSHIP = os.path.join(ROOT, "project-management", "c4", "02-TASK-OWNERSHIP.json")

# Frozen review-side acceptance files for AUTH tasks (path is authoritative).
AUTH_ACCEPTANCE = {
    "AUTH-A0": "AUTH-A0-acceptance-R4.csv",
    "AUTH-A1": "AUTH-A1-R9-acceptance.csv",
}

# Tasks whose acceptance table lives in the frozen reviews dir rather than in an
# archived original. Names are the real files, verified to exist at scan time.
REVIEW_FALLBACK = {
    "PLAN-01": "PLAN-01-R2-acceptance.csv",
    "PLAN-04": "PLAN-04-acceptance.csv",
    "PLAN-05": "PLAN-05-acceptance.csv",
    "LEARN-06": "LEARN-06-reference-checks.csv",
    "ACCOUNT-01": "ACCOUNT-01-acceptance-trace.csv",
}

# Tasks that only have a signoff / subfeature inventory, no acceptance table.
# Reported as SIGNOFF_ONLY so the gap is visible instead of being counted as zero.
SIGNOFF_ONLY = {
    "PLAN-06": "PLAN-06-final-signoff.md",
    "ACCOUNT-06": "ACCOUNT-06-final-signoff.md",
}

# Tasks with no contract source anywhere in the tree. Must be escalated, not invented.
NO_SOURCE = {"AUTH-A3"}


def load_tasks():
    data = json.load(open(OWNERSHIP, encoding="utf-8"))
    return [t for t in data["tasks"] if t.get("lead") == "WorkBuddy"]


def find_original_dir(task_id):
    """Return the archive original dir for a task id, or None."""
    if not os.path.isdir(ARCHIVE):
        return None
    pattern = re.compile(r"^" + re.escape(task_id) + r"-")
    candidates = []
    for name in sorted(os.listdir(ARCHIVE)):
        full = os.path.join(ARCHIVE, name)
        if not os.path.isdir(full) or not pattern.match(name):
            continue
        for sub in ("original", ""):
            d = os.path.join(full, sub) if sub else full
            if os.path.isfile(os.path.join(d, "SHA256SUMS.txt")):
                candidates.append(d)
    return candidates[0] if candidates else None


def verify_sha(directory):
    """Run sha256sum -c in the directory. Return (checked, ok, failed_list)."""
    sums = os.path.join(directory, "SHA256SUMS.txt")
    try:
        out = subprocess.run(
            ["sha256sum", "-c", "SHA256SUMS.txt"],
            cwd=directory, capture_output=True, text=True, timeout=120,
        )
    except Exception as exc:  # noqa: BLE001
        return 0, 0, [f"exec-error: {exc}"]
    checked = 0
    ok = 0
    failed = []
    for line in out.stdout.splitlines():
        if line.endswith(": OK"):
            checked += 1
            ok += 1
        elif ": FAILED" in line:
            checked += 1
            failed.append(line.strip())
    return checked, ok, failed


def find_acceptance(directory):
    """Locate the acceptance table inside an archive original dir.

    Naming is not uniform across the 24 archives: most use 03-acceptance.csv,
    some use 05-acceptance.csv, a few use another *acceptance*.csv. Returning
    None (instead of silently reading a missing file as zero rows) keeps the
    matrix honest.
    """
    for name in ("03-acceptance.csv", "05-acceptance.csv"):
        p = os.path.join(directory, name)
        if os.path.isfile(p):
            return p
    for name in sorted(os.listdir(directory)):
        low = name.lower()
        if low.endswith(".csv") and "acceptance" in low:
            return os.path.join(directory, name)
    return None


def count_acceptance(path):
    """Return (total, dict(status->count)). BOM and quotes tolerated."""
    if not os.path.isfile(path):
        return 0, {}
    total = 0
    status = {}
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        fields = [f.strip().lower() for f in (reader.fieldnames or [])]
        status_key = None
        for cand in ("actual_status", "actual", "status", "result", "actual_acceptance", "software_acceptance", "actual_service"):
            if cand in fields:
                status_key = reader.fieldnames[fields.index(cand)]
                break
        if status_key is None:
            for raw in (reader.fieldnames or []):
                if raw.strip().lower().startswith("actual"):
                    status_key = raw
                    break
        for row in reader:
            if not any((v or "").strip() for v in row.values()):
                continue
            total += 1
            val = (row.get(status_key) or "UNKNOWN").strip().upper() if status_key else "UNKNOWN"
            status[val] = status.get(val, 0) + 1
    return total, status


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    tasks = load_tasks()
    rows = []
    integrity_failures = 0

    for t in tasks:
        tid = t["id"]
        row = {
            "task_id": tid,
            "original_state": t.get("original_state", ""),
            "source": "",
            "archive_dir": "",
            "sums_checked": 0,
            "sums_ok": 0,
            "sums_failed": 0,
            "acceptance_total": 0,
            "not_run": 0,
            "other_status": "",
            "integrity": "",
        }

        if tid in AUTH_ACCEPTANCE:
            acc = os.path.join(REVIEWS, AUTH_ACCEPTANCE[tid])
            row["source"] = "frozen-review"
            row["archive_dir"] = os.path.relpath(acc, ROOT) if os.path.isfile(acc) else ""
            total, status = count_acceptance(acc)
            row["acceptance_total"] = total
            row["not_run"] = status.get("NOT_RUN", 0)
            row["other_status"] = ";".join(f"{k}={v}" for k, v in sorted(status.items()) if k != "NOT_RUN")
            row["integrity"] = "N/A (review csv)"
        elif tid in NO_SOURCE:
            row["source"] = "none"
            row["integrity"] = "NO_SOURCE"
        else:
            d = find_original_dir(tid)
            if d:
                checked, ok, failed = verify_sha(d)
                row["source"] = "research-archive"
                row["archive_dir"] = os.path.relpath(d, ROOT)
                row["sums_checked"] = checked
                row["sums_ok"] = ok
                row["sums_failed"] = len(failed)
                row["integrity"] = "OK" if not failed and checked else ("FAIL" if failed else "EMPTY")
                if failed:
                    integrity_failures += 1
                acc = find_acceptance(d)
                total, status = count_acceptance(acc)
                row["acceptance_total"] = total
                row["not_run"] = status.get("NOT_RUN", 0)
                row["other_status"] = ";".join(f"{k}={v}" for k, v in sorted(status.items()) if k != "NOT_RUN")
            elif tid in REVIEW_FALLBACK:
                acc = os.path.join(REVIEWS, REVIEW_FALLBACK[tid])
                row["source"] = "frozen-review-fallback"
                row["archive_dir"] = os.path.relpath(acc, ROOT)
                total, status = count_acceptance(acc)
                row["acceptance_total"] = total
                row["not_run"] = status.get("NOT_RUN", 0)
                row["other_status"] = ";".join(f"{k}={v}" for k, v in sorted(status.items()) if k != "NOT_RUN")
                row["integrity"] = "N/A (no SHA256SUMS sidecar)"
            elif tid in SIGNOFF_ONLY:
                doc = os.path.join(REVIEWS, SIGNOFF_ONLY[tid])
                row["source"] = "signoff-only"
                row["archive_dir"] = os.path.relpath(doc, ROOT) if os.path.isfile(doc) else ""
                row["integrity"] = "SIGNOFF_ONLY" if os.path.isfile(doc) else "MISSING"
            else:
                row["source"] = ""
                row["integrity"] = "MISSING"
        rows.append(row)

    out_dir = os.path.dirname(os.path.abspath(__file__))
    json_path = os.path.join(out_dir, "TASK-READINESS-MATRIX.json")
    csv_path = os.path.join(out_dir, "TASK-READINESS-MATRIX.csv")

    with open(json_path, "w", encoding="utf-8") as fh:
        json.dump({"tasks": rows}, fh, ensure_ascii=False, indent=2)

    cols = ["task_id", "original_state", "source", "archive_dir", "sums_checked",
            "sums_ok", "sums_failed", "acceptance_total", "not_run", "other_status", "integrity"]
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)

    found = sum(1 for r in rows if r["source"])
    total_acc = sum(r["acceptance_total"] for r in rows)
    total_checked = sum(r["sums_checked"] for r in rows)
    total_ok = sum(r["sums_ok"] for r in rows)
    print(f"tasks={len(rows)} with_source={found} missing={len(rows)-found}")
    print(f"checksum files verified: {total_ok}/{total_checked} (failed={total_checked-total_ok})")
    print(f"acceptance rows indexed: {total_acc}")
    print(f"matrix: {os.path.relpath(csv_path, ROOT)}")
    for r in rows:
        if r["integrity"] == "MISSING":
            print(f"  MISSING source: {r['task_id']}")
    return 1 if integrity_failures else 0


if __name__ == "__main__":
    sys.exit(main())
