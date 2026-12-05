# -*- coding: utf-8 -*-
"""OS02 离线包格式与一致性校验。

只做机器可判定的检查：编码、JSON/CSV 可解析、ID 引用闭合、块结构、图谱无环、题目答案配对。
不判断教学正确性，也不判断版权合规；这两项必须由独立审稿人与权利核验完成。
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KP_CSV = ROOT / "knowledge" / "knowledge-points.csv"
SCOPE_CSV = ROOT / "scope" / "scope-map.csv"
QUESTIONS_CSV = ROOT / "questions" / "questions.csv"
ANSWERS_JSON = ROOT / "questions" / "answers.json"
FORMULAS_JSON = ROOT / "formula" / "formulas.json"
NODES_CSV = ROOT / "graph" / "nodes.csv"
EDGES_CSV = ROOT / "graph" / "edges.csv"
EXAM_CSV = ROOT / "sources" / "exam-map.csv"
SOURCES_CSV = ROOT / "sources" / "sources.csv"
LESSONS = ROOT / "lessons"

RESULTS: list[dict] = []


def record(check: str, ok: bool, detail: str, level: str = "ERROR") -> None:
    RESULTS.append({"check": check, "ok": ok, "level": level, "detail": detail})


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def check_encoding() -> None:
    bad = []
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in {".md", ".csv", ".json", ".py", ".txt", ".dot"}:
            continue
        raw = p.read_bytes()
        if raw.startswith(b"\xef\xbb\xbf"):
            bad.append(f"{p.name}: BOM")
        try:
            raw.decode("utf-8")
        except UnicodeDecodeError:
            bad.append(f"{p.name}: 非UTF-8")
    record("UTF-8/无BOM", not bad, "; ".join(bad) if bad else "全部文本文件为 UTF-8 且无 BOM")


def check_json() -> None:
    ok = True
    details = []
    for p in [ANSWERS_JSON, FORMULAS_JSON, ROOT / "experiments" / "reference-runs.json", ROOT / "experiments" / "quant-models.json"]:
        try:
            json.loads(p.read_text(encoding="utf-8"))
            details.append(f"{p.name}: OK")
        except Exception as e:  # noqa: BLE001
            ok = False
            details.append(f"{p.name}: {e}")
    record("JSON 可解析", ok, "; ".join(details))


def check_id_closure() -> None:
    kps = read_csv(KP_CSV)
    ids = [r["knowledge_id"] for r in kps]
    record("知识点数量=15", len(ids) == 15, f"实际 {len(ids)}")
    record("知识点ID唯一", len(ids) == len(set(ids)), f"{len(ids)} 行 / {len(set(ids))} 唯一")

    scope = read_csv(SCOPE_CSV)
    scope_ids = [r["knowledge_id"] for r in scope]
    record("考纲映射覆盖全部知识点", set(ids) == set(scope_ids), f"scope={len(scope_ids)}")

    missing_lessons = [i for i in ids if not (LESSONS / f"{i}.md").is_file()]
    record("每点均有教学正文文件", not missing_lessons, f"缺失 {missing_lessons}")

    blocks_bad = []
    for i in ids:
        text = (LESSONS / f"{i}.md").read_text(encoding="utf-8")
        for b in range(1, 12):
            if f"## B{b:02d}" not in text:
                blocks_bad.append(f"{i}:B{b:02d}")
        if i not in text:
            blocks_bad.append(f"{i}:缺少自身ID")
    record("每篇含 B01–B11 结构块", not blocks_bad, f"缺失 {blocks_bad[:8]}")

    formulas = json.loads(FORMULAS_JSON.read_text(encoding="utf-8"))
    fids = [f["knowledge_id"] for f in formulas]
    record("公式引用知识点均存在", all(x in ids for x in fids), f"{len(formulas)} 条公式")

    qs = read_csv(QUESTIONS_CSV)
    qids = [q["question_id"] for q in qs]
    record("题目ID唯一", len(qids) == len(set(qids)), f"{len(qids)} 题")
    record("题目引用知识点均存在", all(q["knowledge_id"] in ids for q in qs), f"{len(qs)} 题")

    ans = json.loads(ANSWERS_JSON.read_text(encoding="utf-8"))["answers"]
    aids = [a["question_id"] for a in ans]
    record("题目与答案一一对应", set(qids) == set(aids), f"题 {len(qids)} / 答 {len(aids)}")

    nodes = read_csv(NODES_CSV)
    node_ids = [n["node_id"] for n in nodes]
    record("图谱节点覆盖15个知识点", set(ids).issubset(set(node_ids)), f"节点 {len(node_ids)}")

    edges = read_csv(EDGES_CSV)
    dangling = [e for e in edges if e["from_id"] not in node_ids or e["to_id"] not in node_ids]
    record("图谱边端点均存在", not dangling, f"{len(edges)} 条边；悬挂 {len(dangling)}")


def check_graph_acyclic() -> None:
    edges = read_csv(EDGES_CSV)
    nodes = read_csv(NODES_CSV)
    ids = {n["node_id"] for n in nodes}
    adj = {i: [] for i in ids}
    for e in edges:
        if e["edge_type_code"] == "PREREQ_REQUIRED":
            adj[e["from_id"]].append(e["to_id"])
    indeg = {i: 0 for i in ids}
    for u in adj:
        for v in adj[u]:
            indeg[v] += 1
    queue = [i for i in ids if indeg[i] == 0]
    seen = 0
    while queue:
        u = queue.pop()
        seen += 1
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                queue.append(v)
    record("必需先修子图无环", seen == len(ids), f"拓扑排序访问 {seen}/{len(ids)}")


def check_scope() -> None:
    scope = read_csv(SCOPE_CSV)
    allowed = {"CONFIRMED_AGAINST_REPRODUCTION", "INFERRED_TEACHING_CANON", "INFERRED_METRIC_SET"}
    bad = [r["knowledge_id"] for r in scope if r["scope_status"] not in allowed]
    record("考纲映射状态在允许集合内", not bad, f"非法 {bad}")
    record("无“官方原件已核”表述", all("官方原件已" not in r["verification_note"] for r in scope), "避免越权声称")


def check_questions() -> None:
    qs = read_csv(QUESTIONS_CSV)
    record("题目全部标记为原创", all(q["source_type"] == "ORIGINAL_PRACTICE" for q in qs), f"{len(qs)} 题")
    allowed_exposure = {"INDEX_ONLY", "AFTER_LESSON", "AFTER_REVIEW"}
    record("曝光状态合法", all(q["exposure_status"] in allowed_exposure for q in qs), "三种状态")


def check_exam_map() -> None:
    rows = read_csv(EXAM_CSV)
    record("真题映射行数=15", len(rows) == 15, f"实际 {len(rows)}")
    filled = [r["mapping_id"] for r in rows if r["paper_year"] or r["question_no"]]
    record("未填写任何年份/题号", not filled, f"越权填写 {filled}")
    record("全部为待核状态", all(r["verification_status"] == "UNVERIFIED_PENDING" for r in rows), "0 条已核真题")


def check_sources() -> None:
    rows = read_csv(SOURCES_CSV)
    sids = [r["source_id"] for r in rows]
    record("来源ID唯一", len(sids) == len(set(sids)), f"{len(sids)} 条")
    refs = set()
    for r in read_csv(SCOPE_CSV):
        for token in re.split(r"[;；]", r["syllabus_ref_id"]):
            token = token.strip()
            if token.startswith("SRC-"):
                refs.add(token)
    missing = [r for r in refs if r not in sids]
    record("考纲映射引用的来源均登记", not missing, f"缺失 {missing}")
    no_url = [r["source_id"] for r in rows if not r["url"] or r["url"].startswith("NOT_RECORDED")]
    record("来源URL完整（允许1条书目缺URL）", len(no_url) <= 1, f"缺URL {no_url}", level="WARN")


def check_formulas() -> None:
    fs = json.loads(FORMULAS_JSON.read_text(encoding="utf-8"))
    bad = []
    for f in fs:
        tex = f["tex"]
        if tex.count("{") != tex.count("}"):
            bad.append(f"{f['label']}:花括号不配对")
        if "$" in tex:
            bad.append(f"{f['label']}:含$")
        if not f.get("condition"):
            bad.append(f"{f['label']}:缺适用条件")
    record("公式TeX括号配对且含条件", not bad, "; ".join(bad) if bad else f"{len(fs)} 条公式通过静态检查")


def check_manifest_files() -> None:
    required = [
        "README.md", "scope/scope-map.csv", "knowledge/knowledge-points.csv",
        "formula/formulas.json", "graph/nodes.csv", "graph/edges.csv",
        "questions/questions.csv", "questions/answers.json",
        "media/design.md", "media/timecodes.csv", "import/field-mapping.csv",
        "import/open-issues.md", "sources/sources.csv", "sources/exam-map.csv",
        "experiments/scheduler_sim.py", "experiments/reference-runs.json",
        "experiments/quant-models.json", "experiments/selftest.py",
    ]
    missing = [f for f in required if not (ROOT / f).is_file()]
    record("必需文件齐全", not missing, f"缺失 {missing}")


def inventory() -> dict:
    files = []
    for p in sorted(ROOT.rglob("*")):
        if p.is_file() and p.name not in {"format-validation.json"}:
            files.append({
                "path": str(p.relative_to(ROOT)).replace("\\", "/"),
                "bytes": p.stat().st_size,
                "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
            })
    return {"file_count": len(files), "total_bytes": sum(f["bytes"] for f in files), "files": files}


def main() -> int:
    check_encoding()
    check_json()
    check_manifest_files()
    check_id_closure()
    check_graph_acyclic()
    check_scope()
    check_questions()
    check_exam_map()
    check_sources()
    check_formulas()

    errors = [r for r in RESULTS if not r["ok"] and r["level"] == "ERROR"]
    warnings = [r for r in RESULTS if not r["ok"] and r["level"] == "WARN"]
    payload = {
        "pack": "B01-408-OS02",
        "schema": "sw.offline.validation.v1",
        "generated_at": "2026-12-05",
        "status": "FORMAT_VALID" if not errors else "FORMAT_INVALID",
        "errors": len(errors),
        "warnings": len(warnings),
        "checks": RESULTS,
        "inventory": inventory(),
        "scope_note": "仅证明格式与引用闭合，不证明教学正确性、版权合规或可导入。",
    }
    out = ROOT / "quality" / "format-validation.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    for r in RESULTS:
        mark = "PASS" if r["ok"] else ("WARN" if r["level"] == "WARN" else "FAIL")
        print(f"[{mark}] {r['check']}: {r['detail']}")
    print(f"[SUMMARY] errors={len(errors)} warnings={len(warnings)} files={payload['inventory']['file_count']}")
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
