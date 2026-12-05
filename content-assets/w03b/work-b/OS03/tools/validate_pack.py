# -*- coding: utf-8 -*-
"""W03b 离线包格式与一致性校验（仅机器可判定项）。

不判断教学正确性、不判断版权合规、不替代独立学科审稿。
输出 quality/format-validation.json；退出码 0=无 ERROR，1=有 ERROR。
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = []
KIDS = ["K-OS03-006", "K-OS03-007", "K-OS03-008", "K-OS03-009", "K-OS03-010"]


def rec(check, ok, detail, level="ERROR"):
    RESULTS.append({"check": check, "ok": bool(ok), "level": level, "detail": detail})


def read_csv(rel):
    with (ROOT / rel).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def read_jsonl(rel):
    return [json.loads(l) for l in (ROOT / rel).read_text(encoding="utf-8").splitlines() if l.strip()]


def sha(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(65536), b""):
            h.update(c)
    return h.hexdigest()


def check_encoding():
    bad = []
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in {".md", ".csv", ".json", ".jsonl", ".txt", ".py"}:
            continue
        if p.name == "SHA256SUMS.txt":
            continue
        raw = p.read_bytes()
        if raw.startswith(b"\xef\xbb\xbf"):
            bad.append(f"{p.name}: BOM")
        try:
            txt = raw.decode("utf-8")
        except UnicodeDecodeError:
            bad.append(f"{p.name}: 非法 UTF-8")
            continue
        if "\ufffd" in txt:
            bad.append(f"{p.name}: U+FFFD")
        if "\x00" in txt:
            bad.append(f"{p.name}: NUL")
    rec("ENC-01 UTF-8/无 BOM/无替换字符", not bad, "；".join(bad) or "全部通过")


def check_parse():
    for rel in ["formula/formulas.json", "examples/examples.json", "manifest.json"]:
        try:
            json.loads((ROOT / rel).read_text(encoding="utf-8"))
        except Exception as e:
            rec(f"JSON-{rel}", False, str(e))
        else:
            rec(f"JSON-{rel}", True, "可解析")
    for rel in ["knowledge/structured-blocks.jsonl", "knowledge/retrieval-chunks.jsonl", "review/flashcards.jsonl"]:
        try:
            rows = read_jsonl(rel)
        except Exception as e:
            rec(f"JSONL-{rel}", False, str(e))
        else:
            rec(f"JSONL-{rel}", True, f"{len(rows)} 行可解析")
    for rel in ["knowledge/knowledge-points.csv", "terminology/terms.csv", "review/misconceptions.csv",
                "relations/prerequisites.csv", "relations/cross-chapter-links.csv", "sources/source-references.csv",
                "media/teaching-requirements.csv", "import/field-mapping.csv", "quality/editorial-checklist.csv"]:
        try:
            rows = read_csv(rel)
        except Exception as e:
            rec(f"CSV-{rel}", False, str(e))
        else:
            rec(f"CSV-{rel}", True, f"{len(rows)} 行可解析")


def check_kp():
    rows = read_csv("knowledge/knowledge-points.csv")
    rec("KP-01 数量", len(rows) == 5, f"{len(rows)} 行")
    ids = [r["knowledge_id"] for r in rows]
    rec("KP-02 ID 唯一", len(set(ids)) == len(ids), ",".join(ids))
    rec("KP-03 ID 集合", set(ids) == set(KIDS), ",".join(sorted(ids)))
    lesson_ids = [re.match(r"(K-OS03-\d{3})", p.name).group(1) for p in sorted((ROOT / "lessons").glob("K-OS03-*.md"))]
    rec("KP-04 正文覆盖", set(lesson_ids) == set(KIDS), ",".join(sorted(lesson_ids)))
    for r in rows:
        rec(f"KP-05 {r['knowledge_id']} 目标非空", bool(r["learning_objective"].strip()), "非空")


def check_lessons():
    for kid in KIDS:
        p = ROOT / f"lessons/{kid}.md"
        text = p.read_text(encoding="utf-8")
        codes = re.findall(r"^## (B\d{2}) ", text, re.M)
        rec(f"LESSON-{kid} B01–B21", codes == [f"B{i:02d}" for i in range(1, 22)], f"{len(codes)} 块")
        head = text[:400]
        rec(f"LESSON-{kid} 状态口径", "DRAFT" in head and "NOT_REVIEWED" in text and "教材原文未复制" in text, "DRAFT/NOT_REVIEWED/未复制声明")
        rec(f"LESSON-{kid} 字符量", len(text) >= 8000, f"{len(text)} 字符")


def check_blocks():
    blocks = read_jsonl("knowledge/structured-blocks.jsonl")
    chunks = read_jsonl("knowledge/retrieval-chunks.jsonl")
    rec("BLK-01 数量", len(blocks) == 105, f"{len(blocks)} 块")
    ids = [b["block_id"] for b in blocks]
    rec("BLK-02 ID 唯一", len(set(ids)) == len(ids), f"{len(set(ids))} 唯一")
    by_kid = {k: [b for b in blocks if b["knowledge_id"] == k] for k in KIDS}
    for k, arr in by_kid.items():
        rec(f"BLK-03 {k} 21 块", len(arr) == 21, f"{len(arr)} 块")
    chunk_ids = [c["chunk_id"] for c in chunks]
    rec("CHK-01 数量", len(chunks) >= 120, f"{len(chunks)} 片")
    rec("CHK-02 ID 唯一", len(set(chunk_ids)) == len(chunk_ids), f"{len(set(chunk_ids))} 唯一")
    bset = set(ids)
    rec("CHK-03 父块存在", all(c["parent_block_id"] in bset for c in chunks), "全部存在")
    covered = {c["parent_block_id"] for c in chunks}
    rec("CHK-04 每块有分片", covered == bset, f"{len(covered)}/{len(bset)}")
    vals = [c["est_tokens"] for c in chunks]
    rec("CHK-05 token 区间", all(40 <= v <= 900 for v in vals), f"min={min(vals)} max={max(vals)}", level="ERROR")
    for b in blocks:
        rec(f"BLK-04 {b['block_id']} 哈希", len(b["content_sha256"]) == 32, b["content_sha256"])


def check_formulas():
    data = json.loads((ROOT / "formula/formulas.json").read_text(encoding="utf-8"))
    fs = data["formulas"]
    rec("FRM-01 数量", len(fs) == 15, f"{len(fs)} 条")
    labels = [f["label"] for f in fs]
    rec("FRM-02 标签唯一", len(set(labels)) == len(labels), ",".join(labels))
    for f in fs:
        rec(f"FRM-03 {f['label']} 知识ID", f["knowledge_id"] in KIDS, f["knowledge_id"])
        rec(f"FRM-04 {f['label']} 变量非空", bool(f["variables"]) and all(v["symbol"] and v["meaning"] for v in f["variables"]), f"{len(f['variables'])} 变量")
        rec(f"FRM-05 {f['label']} 来源/原创", bool(f.get("source_refs")) or f.get("origin_type") == "ORIGINAL_DERIVATION", str(f.get("source_refs")))
        rec(f"FRM-06 {f['label']} 条件", bool(f["conditions"].strip()), "非空")
    template_labels = set(re.findall(r"F-OS03-\d{3}[a-z]?", "\n".join(b["body_md"] for b in read_jsonl("knowledge/structured-blocks.jsonl"))))
    missing = template_labels - set(labels)
    rec("FRM-07 正文引用存在", not missing, "缺失:" + ",".join(sorted(missing)) if missing else "全部存在")


def check_examples():
    data = json.loads((ROOT / "examples/examples.json").read_text(encoding="utf-8"))
    items = data["items"]
    rec("EX-01 数量", len(items) == 20, f"{len(items)} 题")
    ids = [e["example_id"] for e in items]
    rec("EX-02 ID 唯一", len(set(ids)) == len(ids), f"{len(set(ids))} 唯一")
    rec("EX-03 全部原创", all(e["source_type"] == "ORIGINAL" for e in items), "ORIGINAL")
    for e in items:
        rec(f"EX-04 {e['example_id']} 知识ID", e["knowledge_id"] in KIDS, e["knowledge_id"])
        rec(f"EX-05 {e['example_id']} 答案", bool(e["answer"].strip()), "非空")
    for k in KIDS:
        rec(f"EX-06 {k} ≥3 题", sum(1 for e in items if e["knowledge_id"] == k) >= 3, str(sum(1 for e in items if e["knowledge_id"] == k)))
    block_ex = set()
    for b in read_jsonl("knowledge/structured-blocks.jsonl"):
        block_ex.update(b.get("example_refs", []))
    rec("EX-07 正文块引用例题存在", block_ex <= set(ids), "缺失:" + ",".join(sorted(block_ex - set(ids))) if block_ex - set(ids) else f"{len(block_ex)} 个引用全部存在")


def check_terms():
    rows = read_csv("terminology/terms.csv")
    rec("TRM-01 数量", len(rows) == 40, f"{len(rows)} 条")
    ids = [r["term_id"] for r in rows]
    rec("TRM-02 ID 唯一", len(set(ids)) == len(ids), f"{len(set(ids))} 唯一")
    bad = []
    for r in rows:
        for k in r["knowledge_ids"].split(";"):
            if k and not re.match(r"K-OS03-\d{3}$", k):
                bad.append(f"{r['term_id']}:{k}")
        if not r["definition_zh"].strip():
            bad.append(f"{r['term_id']}:空定义")
    rec("TRM-03 引用/定义", not bad, "；".join(bad) or "全部通过")


def check_mis():
    rows = read_csv("review/misconceptions.csv")
    rec("MIS-01 数量", len(rows) == 35, f"{len(rows)} 条")
    ids = [r["misconception_id"] for r in rows]
    rec("MIS-02 ID 唯一", len(set(ids)) == len(ids), f"{len(set(ids))} 唯一")
    bad = [r["misconception_id"] for r in rows if r["knowledge_id"] not in KIDS]
    rec("MIS-03 知识ID", not bad, ",".join(bad) or "全部存在")
    per = {k: sum(1 for r in rows if r["knowledge_id"] == k) for k in KIDS}
    rec("MIS-04 每点≥6", all(v >= 6 for v in per.values()), str(per))


def check_cards():
    rows = read_jsonl("review/flashcards.jsonl")
    rec("FC-01 数量", len(rows) == 30, f"{len(rows)} 张")
    ids = [r["card_id"] for r in rows]
    rec("FC-02 ID 唯一", len(set(ids)) == len(ids), f"{len(set(ids))} 唯一")
    rec("FC-03 知识ID", all(r["knowledge_id"] in KIDS for r in rows), "全部存在")


def check_prereq():
    rows = read_csv("relations/prerequisites.csv")
    rec("PRE-01 数量", len(rows) == 15, f"{len(rows)} 边")
    ids = [r["edge_id"] for r in rows]
    rec("PRE-02 ID 唯一", len(set(ids)) == len(ids), f"{len(set(ids))} 唯一")
    bad = [r["edge_id"] for r in rows if not re.match(r"K-OS0[23]-\d{3}$", r["from_id"])
           or not re.match(r"K-OS0[23]-\d{3}$", r["to_id"]) or r["from_id"] == r["to_id"]]
    rec("PRE-03 端点", not bad, ",".join(bad) or "全部合法")
    graph = {}
    for r in rows:
        graph.setdefault(r["from_id"], []).append(r["to_id"])
        graph.setdefault(r["to_id"], [])
    cyc = []

    def dfs(n, stack, seen):
        for m in graph.get(n, []):
            if m in stack:
                cyc.append(f"{n}->{m}")
            elif m not in seen:
                seen.add(m)
                dfs(m, stack + [m], seen)

    for k in KIDS:
        dfs(k, [k], {k})
    rec("PRE-04 无环", not cyc, ",".join(cyc) or "DAG")


def check_cross():
    rows = read_csv("relations/cross-chapter-links.csv")
    rec("CRS-01 数量", len(rows) == 16, f"{len(rows)} 条")
    ids = [r["link_id"] for r in rows]
    rec("CRS-02 ID 唯一", len(set(ids)) == len(ids), f"{len(set(ids))} 唯一")
    bad = []
    for r in rows:
        if r["from_id"] not in KIDS:
            bad.append(r["link_id"] + ":from")
        if not re.match(r"K-OS\d{2}-\d{3}$", r["to_id"]):
            bad.append(r["link_id"] + ":to格式")
    rec("CRS-03 端点", not bad, ",".join(bad) or "全部合法")
    rec("CRS-04 目标状态", all(r["target_artifact_state"] in {"LESSON_DRAFT_EXISTS", "PLANNED_NOT_PRODUCED"} for r in rows), "状态受控")


def check_sources():
    rows = read_csv("sources/source-references.csv")
    rec("SRC-01 数量", len(rows) == 8, f"{len(rows)} 条")
    ids = [r["source_id"] for r in rows]
    rec("SRC-02 ID 唯一", len(set(ids)) == len(ids), ",".join(ids))
    rec("SRC-03 URL", all(r["url"].startswith("http") for r in rows), "全部 http(s)")
    rec("SRC-04 无原件复制", all("NO_ORIGINAL_COPY" in r["copy_status"] for r in rows), "NO_ORIGINAL_COPY")
    rec("SRC-05 页面核验口径", "目录" in rows[0]["page_locator_verified"] and "未核" in rows[0]["notes"], "目录已核/正文未核")


def check_media():
    rows = read_csv("media/teaching-requirements.csv")
    rec("MED-01 数量", len(rows) == 20, f"{len(rows)} 条")
    ids = [r["requirement_id"] for r in rows]
    rec("MED-02 ID 唯一", len(set(ids)) == len(ids), f"{len(set(ids))} 唯一")
    rec("MED-03 知识ID", all(r["knowledge_id"] in KIDS for r in rows), "全部存在")
    types = {r["asset_type"] for r in rows}
    rec("MED-04 类型", types == {"ANIMATION", "EXPERIMENT", "VIDEO", "QUESTION_BANK"}, ",".join(sorted(types)))


def check_mapping():
    rows = read_csv("import/field-mapping.csv")
    rec("MAP-01 数量", len(rows) == 26, f"{len(rows)} 条")
    ids = [r["mapping_id"] for r in rows]
    rec("MAP-02 ID 唯一", len(set(ids)) == len(ids), f"{len(set(ids))} 唯一")
    rec("MAP-03 候选状态", all(r["status"] == "CANDIDATE" for r in rows), "全部 CANDIDATE")
    rec("MAP-04 未宣称可导入", all("不得据此宣称可导入" in r["note"] for r in rows), "备注齐备")


def check_checklist():
    rows = read_csv("quality/editorial-checklist.csv")
    rec("EC-01 数量", len(rows) == 108, f"{len(rows)} 条")
    ids = [r["check_id"] for r in rows]
    rec("EC-02 ID 唯一", len(set(ids)) == len(ids), f"{len(set(ids))} 唯一")
    rec("EC-03 知识ID", all(r["knowledge_id"] in KIDS + ["PACKAGE"] for r in rows), "全部存在")
    rec("EC-04 非人工宣称", all(r["result"] in {"SELF_CHECK", "PASS_STRUCTURAL"} for r in rows), "无 PASS_MANUAL")


def check_manifest():
    man = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    counts = man["counts"]
    rec("MAN-01 知识点", counts["knowledge_points"] == 5, str(counts["knowledge_points"]))
    rec("MAN-02 块", counts["structured_blocks"] == len(read_jsonl("knowledge/structured-blocks.jsonl")), str(counts["structured_blocks"]))
    rec("MAN-03 片", counts["retrieval_chunks"] == len(read_jsonl("knowledge/retrieval-chunks.jsonl")), str(counts["retrieval_chunks"]))
    rec("MAN-04 公式", counts["formulas"] == len(json.loads((ROOT / "formula/formulas.json").read_text(encoding="utf-8"))["formulas"]), str(counts["formulas"]))
    rec("MAN-05 例题", counts["examples"] == len(json.loads((ROOT / "examples/examples.json").read_text(encoding="utf-8"))["items"]), str(counts["examples"]))
    rec("MAN-06 状态", man["status"]["review"] == "NOT_REVIEWED" and man["status"]["import"] == "NOT_IMPORTABLE", str(man["status"]))
    rec("MAN-07 真题 0", counts["verified_exam_questions"] == 0, str(counts["verified_exam_questions"]))


def check_sha():
    listed = {}
    for line in (ROOT / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        if line.strip():
            h, rel = line.split("  ", 1)
            listed[rel] = h
    excluded = {"manifest.json", "SHA256SUMS.txt", "quality/format-validation.json"}
    disk = {str(p.relative_to(ROOT)).replace("\\", "/") for p in ROOT.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc"} - excluded
    rec("SHA-01 覆盖", set(listed) == disk, f"listed={len(listed)} disk={len(disk)} 缺失={sorted(disk - set(listed))} 多余={sorted(set(listed) - disk)}")
    bad = []
    for rel, h in listed.items():
        p = ROOT / rel
        if not p.exists() or sha(p) != h:
            bad.append(rel)
    rec("SHA-02 哈希一致", not bad, ",".join(bad) or f"{len(listed)} 文件一致")


def check_exam():
    slots = 0
    for p in sorted((ROOT / "lessons").glob("K-OS03-*.md")):
        text = p.read_text(encoding="utf-8")
        if "UNVERIFIED_PENDING" in text:
            slots += text.count("UNVERIFIED_PENDING")
    rec("EXAM-01 槽位", slots == 4, f"{slots} 个未核槽位")
    rec("EXAM-02 已核 0", "已核真题 **0 条**" in (ROOT / "lessons/K-OS03-006.md").read_text(encoding="utf-8") and "HISTORICAL_UNVERIFIED" in (ROOT / "lessons/K-OS03-010.md").read_text(encoding="utf-8"), "K-006 声明 0；K-010 历史槽位")


def main():
    check_encoding()
    check_parse()
    check_kp()
    check_lessons()
    check_blocks()
    check_formulas()
    check_examples()
    check_terms()
    check_mis()
    check_cards()
    check_prereq()
    check_cross()
    check_sources()
    check_media()
    check_mapping()
    check_checklist()
    check_manifest()
    check_sha()
    check_exam()
    errors = [r for r in RESULTS if not r["ok"] and r["level"] == "ERROR"]
    warnings = [r for r in RESULTS if not r["ok"] and r["level"] == "WARN"]
    out = {
        "schema": "sw.validation.v1",
        "pack_id": "W03b-408-OS03",
        "generated_at": "2026-12-06",
        "tool": "tools/validate_pack.py",
        "scope": "格式/编号/外键/计数/哈希；不含教学正确性、版权合规、独立审稿",
        "summary": {
            "total": len(RESULTS),
            "passed": sum(1 for r in RESULTS if r["ok"]),
            "errors": len(errors),
            "warnings": len(warnings),
            "status": "FORMAT_VALID" if not errors else "FORMAT_INVALID",
        },
        "checks": RESULTS,
    }
    (ROOT / "quality/format-validation.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"checks={len(RESULTS)} passed={out['summary']['passed']} errors={len(errors)} warnings={len(warnings)} status={out['summary']['status']}")
    for r in errors:
        print("ERROR:", r["check"], r["detail"])
    sys.exit(0 if not errors else 1)


if __name__ == "__main__":
    main()
