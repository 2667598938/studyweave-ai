# -*- coding: utf-8 -*-
"""OS01 离线包格式与一致性校验（机器可判定项）。

不判断教学正确性、不判断版权合规、不替代独立学科审稿。
输出：quality/format-validation.json；退出码 0＝无 ERROR，1＝有 ERROR。
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

RESULTS: list[dict] = []


def rec(check: str, ok: bool, detail: str, level: str = "ERROR") -> None:
    RESULTS.append({"check": check, "ok": ok, "level": level, "detail": detail})


def read_csv(rel: str) -> list[dict]:
    with (ROOT / rel).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def read_jsonl(rel: str) -> list[dict]:
    return [json.loads(l) for l in (ROOT / rel).read_text(encoding="utf-8").splitlines() if l.strip()]


def check_encoding() -> None:
    bad = []
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in {".md", ".csv", ".json", ".jsonl", ".txt", ".py"}:
            continue
        if p.name == "SHA256SUMS.txt":
            continue
        raw = p.read_bytes()
        if raw.startswith(b"\xef\xbb\xbf"):
            bad.append(f"{p.relative_to(ROOT)}: BOM")
        try:
            txt = raw.decode("utf-8")
        except UnicodeDecodeError:
            bad.append(f"{p.relative_to(ROOT)}: 非法 UTF-8")
            continue
        if "\ufffd" in txt:
            bad.append(f"{p.relative_to(ROOT)}: U+FFFD")
        if "\x00" in txt:
            bad.append(f"{p.relative_to(ROOT)}: NUL")
    rec("ENC-01 UTF-8 / 无 BOM / 无替换字符", not bad, "；".join(bad) or "全部通过")


def check_json() -> None:
    for rel in ["formula/formulas.json", "examples/examples.json", "manifest.json"]:
        try:
            json.loads((ROOT / rel).read_text(encoding="utf-8"))
            rec(f"JSON-{rel}", True, "可解析")
        except Exception as e:  # noqa: BLE001
            rec(f"JSON-{rel}", False, repr(e))
    for rel in ["knowledge/structured-blocks.jsonl", "knowledge/retrieval-chunks.jsonl", "review/flashcards.jsonl"]:
        try:
            rows = read_jsonl(rel)
            rec(f"JSONL-{rel}", len(rows) > 0, f"{len(rows)} 行可解析")
        except Exception as e:  # noqa: BLE001
            rec(f"JSONL-{rel}", False, repr(e))


def check_csv_columns() -> None:
    for rel in [
        "knowledge/knowledge-points.csv",
        "terminology/terms.csv",
        "review/misconceptions.csv",
        "sources/source-references.csv",
        "relations/prerequisites.csv",
        "relations/cross-chapter-links.csv",
        "media/teaching-requirements.csv",
        "import/field-mapping.csv",
        "quality/editorial-checklist.csv",
    ]:
        rows = read_csv(rel)
        fields = rows[0].keys() if rows else []
        widths = {len(r) for r in rows}
        ok = bool(rows) and widths == {len(fields)} and all(None not in r for r in rows)
        rec(f"CSV-{rel}", ok, f"{len(rows)} 行 / {len(list(fields))} 列")


def check_lessons() -> None:
    kps = read_csv("knowledge/knowledge-points.csv")
    kids = [r["knowledge_id"] for r in kps]
    if len(kids) != 10:
        rec("LESSON-COUNT", False, f"知识点 {len(kids)} 条，期望 10")
    for kid in kids:
        p = ROOT / "lessons" / f"{kid}.md"
        if not p.exists():
            rec(f"LESSON-{kid}", False, "文件缺失")
            continue
        txt = p.read_text(encoding="utf-8")
        codes = re.findall(r"^## (B\d{2}) ", txt, flags=re.MULTILINE)
        expect = [f"B{i:02d}" for i in range(1, 22)]
        ok = codes == expect
        rec(f"LESSON-{kid}", ok, f"块 {len(codes)}/21" + ("" if ok else f"，实际 {codes}"))
        if not txt.startswith(f"# {kid} "):
            rec(f"LESSON-HEAD-{kid}", False, "标题与文件名不一致")


def check_id_closure() -> None:
    kps = [r["knowledge_id"] for r in read_csv("knowledge/knowledge-points.csv")]
    block_rows = read_jsonl("knowledge/structured-blocks.jsonl")
    chunk_rows = read_jsonl("knowledge/retrieval-chunks.jsonl")
    formulas = json.loads((ROOT / "formula/formulas.json").read_text(encoding="utf-8"))["formulas"]
    examples = json.loads((ROOT / "examples/examples.json").read_text(encoding="utf-8"))["items"]
    terms = read_csv("terminology/terms.csv")
    mis = read_csv("review/misconceptions.csv")
    cards = read_jsonl("review/flashcards.jsonl")
    prereq = read_csv("relations/prerequisites.csv")
    cross = read_csv("relations/cross-chapter-links.csv")
    media = read_csv("media/teaching-requirements.csv")

    problems = []
    seen_blocks = set()
    for b in block_rows:
        if b["knowledge_id"] not in kps:
            problems.append(f"block 知识点不存在 {b['block_id']}")
        if b["block_id"] in seen_blocks:
            problems.append(f"block_id 重复 {b['block_id']}")
        seen_blocks.add(b["block_id"])
        for f in b["formula_refs"]:
            if f not in {x["label"] for x in formulas}:
                problems.append(f"{b['block_id']} 引用不存在公式 {f}")
        for e in b["example_refs"]:
            if e not in {x["example_id"] for x in examples}:
                problems.append(f"{b['block_id']} 引用不存在例题 {e}")
    for c in chunk_rows:
        if c["parent_block_id"] not in seen_blocks:
            problems.append(f"chunk 父块不存在 {c['chunk_id']}")
        if not c["text"].strip():
            problems.append(f"空分片 {c['chunk_id']}")
    for f in formulas:
        for e in f.get("related_examples", []):
            if e not in {x["example_id"] for x in examples}:
                problems.append(f"{f['label']} 关联例题不存在 {e}")
    for e in examples:
        for f in e.get("formula_refs", []):
            if f not in {x["label"] for x in formulas}:
                problems.append(f"{e['example_id']} 公式不存在 {f}")
    for t in terms:
        for k in t["knowledge_ids"].split(";"):
            if k and k not in kps:
                problems.append(f"{t['term_id']} 知识点不存在 {k}")
    for m in mis:
        if m["knowledge_id"] not in kps:
            problems.append(f"{m['misconception_id']} 知识点不存在")
        if m["related_example"] and m["related_example"] not in {x["example_id"] for x in examples}:
            problems.append(f"{m['misconception_id']} 例题不存在 {m['related_example']}")
    for c in cards:
        if c["knowledge_id"] not in kps:
            problems.append(f"{c['card_id']} 知识点不存在")
    for r in prereq:
        for side in ("from_id", "to_id"):
            if r[side] not in kps:
                problems.append(f"{r['edge_id']} {side}={r[side]} 不存在")
    for r in cross:
        if r["from_id"] not in kps:
            problems.append(f"{r['link_id']} 源知识点不存在")
        if r["target_artifact_state"] == "LESSON_DRAFT_EXISTS" and not (ROOT.parent / "OS02" / "lessons" / f"{r['to_id']}.md").exists():
            # 兼容同目录结构与 ../OS02 两种布局
            alt = ROOT.parents[2] / "batch-01-408-os" / "OS02" / "lessons" / f"{r['to_id']}.md"
            if not alt.exists():
                problems.append(f"{r['link_id']} 目标讲义不存在 {r['to_id']}")
    for r in media:
        if r["knowledge_id"] not in kps:
            problems.append(f"{r['requirement_id']} 知识点不存在")
    rec("ID-CLOSURE", not problems, "；".join(problems[:20]) or "全部闭合")


def check_formula_tex() -> None:
    formulas = json.loads((ROOT / "formula/formulas.json").read_text(encoding="utf-8"))["formulas"]
    bad = []
    for f in formulas:
        tex = f["tex"]
        if tex.count("{") != tex.count("}"):
            bad.append(f"{f['label']}: 花括号不平衡")
        if re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", tex):
            bad.append(f"{f['label']}: 控制字符")
        if "\\\\" in tex:
            bad.append(f"{f['label']}: 疑似双重转义")
        if not f.get("variables"):
            bad.append(f"{f['label']}: 缺变量定义")
        if not f.get("conditions"):
            bad.append(f"{f['label']}: 缺适用条件")
        if not f.get("unit_note"):
            bad.append(f"{f['label']}: 缺单位说明")
    rec("FORMULA-TEX", not bad, "；".join(bad) or f"{len(formulas)} 条通过结构检查")


def check_sums() -> None:
    p = ROOT / "SHA256SUMS.txt"
    if not p.exists():
        rec("SHA-01", False, "SHA256SUMS.txt 缺失")
        return
    bad = []
    lines = p.read_text(encoding="utf-8").splitlines()
    for line in lines:
        if not line.strip():
            continue
        digest, rel = line.split("  ", 1)
        f = ROOT / rel
        if not f.exists():
            bad.append(f"{rel}: 文件缺失")
            continue
        actual = hashlib.sha256(f.read_bytes()).hexdigest()
        if actual != digest:
            bad.append(f"{rel}: 摘要不符")
    listed = {line.split("  ", 1)[1] for line in lines if line.strip()}
    skip = {"SHA256SUMS.txt", "quality/format-validation.json"}
    all_files = {str(x.relative_to(ROOT)) for x in ROOT.rglob("*") if x.is_file() and str(x.relative_to(ROOT)) not in skip}
    missing = sorted(all_files - listed)
    if missing:
        bad.append("未列入清单: " + ", ".join(missing))
    rec("SHA-02 逐文件摘要与清单", not bad, f"{len(lines)} 条；" + ("；".join(bad) if bad else "全部匹配"))


def main() -> int:
    check_encoding()
    check_json()
    check_csv_columns()
    check_lessons()
    check_id_closure()
    check_formula_tex()
    check_sums()

    errors = [r for r in RESULTS if not r["ok"]]
    level = "FORMAT_VALID" if not errors else "FORMAT_INVALID"
    summary = {
        "schema": "sw.format-validation.v1",
        "chapter_id": "OS01",
        "generated_at": "2026-12-05",
        "status": level,
        "checks": len(RESULTS),
        "errors": len(errors),
        "warnings": 0,
        "note": "仅机器可判定项；教学正确性、原创性、版权与独立审稿不在本文件结论内。",
        "results": RESULTS,
    }
    out = ROOT / "quality" / "format-validation.json"
    out.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{level}: {len(RESULTS)} checks, {len(errors)} errors")
    for e in errors:
        print(" -", e["check"], e["detail"])
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
