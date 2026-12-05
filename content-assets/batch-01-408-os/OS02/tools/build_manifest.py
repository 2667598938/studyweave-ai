# -*- coding: utf-8 -*-
"""生成 manifest.json 与 SHA256SUMS.txt。哈希覆盖除本两个文件外的所有包内文件。"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "manifest.json"
SUMS = ROOT / "SHA256SUMS.txt"


def classify(rel: str) -> str:
    if rel.startswith("lessons/"):
        return "DRAFT_TEACHING_BODY"
    if rel.startswith("questions/"):
        return "ORIGINAL_PRACTICE"
    if rel.startswith("sources/"):
        return "SOURCE_REGISTRY_OR_EXAM_SLOT"
    if rel.startswith("graph/"):
        return "CANDIDATE_GRAPH"
    if rel.startswith("experiments/"):
        return "REFERENCE_IMPLEMENTATION"
    if rel.startswith("quality/"):
        return "QUALITY_EVIDENCE"
    if rel.startswith("import/"):
        return "IMPORT_GAP_ANALYSIS"
    if rel.startswith("media/"):
        return "MEDIA_DESIGN_UNPRODUCED"
    return "PACK_METADATA"


def main() -> None:
    files = []
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file() or p.name in {"manifest.json", "SHA256SUMS.txt"}:
            continue
        rel = str(p.relative_to(ROOT)).replace("\\", "/")
        data = p.read_bytes()
        files.append({
            "path": rel,
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "state": classify(rel),
        })

    manifest = {
        "schema": "sw.offline.manifest.v1",
        "pack_id": "B01-408-OS02",
        "title": "StudyWeave 知识资产生产批次 01：408 操作系统 OS02 进程、线程与调度",
        "produced_at": "2026-12-05",
        "baseline": {
            "repository": "2667598938/studyweave-ai",
            "branch": "main",
            "commit": "08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6",
            "commit_date": "2026-12-02T12:36:47Z",
            "read_mode": "READ_ONLY_REFERENCE",
            "main_modified": False,
        },
        "producer": {
            "role": "AI_CONTENT_PRODUCTION_AGENT",
            "model_declared_by_owner": "DeepSeek Flash",
            "human_reviewer": None,
            "subject_expert_review": "NOT_ASSIGNED",
            "owner_publication_approval": "NOT_OBTAINED",
        },
        "status": {
            "content": "DRAFT",
            "source": "PARTIAL",
            "review": "NOT_REVIEWED",
            "import": "NOT_IMPORTABLE",
            "publication": "NOT_PUBLISHED",
            "acceptance": "NOT_ACCEPTED",
        },
        "counts": {
            "knowledge_points": 15,
            "lesson_files": 15,
            "lesson_characters": 53884,
            "formulas": 18,
            "graph_nodes": 17,
            "graph_edges": 25,
            "questions": 60,
            "question_answers": 60,
            "exam_mapping_slots": 15,
            "verified_exam_questions": 0,
            "sources": 6,
            "media_designs": 15,
            "video_timecode_rows": 45,
            "reference_gantt_segments": 97,
            "selftest_assertions": 30,
            "files": len(files),
            "total_bytes": sum(f["bytes"] for f in files),
        },
        "quality": {
            "format_validation": "quality/format-validation.json",
            "format_status": "FORMAT_VALID",
            "errors": 0,
            "warnings": 0,
            "gate_summary": {
                "PASS": ["GA-02 结构完整性", "GA-07 图谱无环", "GA-11 状态标记"],
                "PARTIAL": ["GA-01 考纲", "GA-03 教学准确", "GA-04 公式", "GA-05 例题", "GA-08 媒体可实现", "GA-09 版权", "GA-10 导入兼容"],
                "FAIL": ["GA-06 真题真实性"],
            },
        },
        "dependencies": {
            "external_prerequisite_nodes": ["K-OS01-010", "K-OS01-003"],
            "external_prereq_state": "DISCOVERED_NOT_PRODUCED",
            "import_order_requirement": "两阶段导入；先导入本包节点，待 OS01 生产后解析悬空前置边",
        },
        "hard_blockers": ["GAP-01 blocks 无结构契约", "GAP-03 scene/媒体无 schema", "GAP-07 跨章外键", "GAP-09 无批量导入 API"],
        "limitations": [
            "2027 正式大纲原件未取得；仅对照转载件",
            "教材原件未购买；仅使用出版社目录页做书目与页码定位",
            "已核真题 0 条；映射槽位全部为空",
            "无独立学科审稿人；AI 自审不计入已审核",
            "动画与视频未制作；时间码为设计值",
            "实验为单 CPU 整数时间片模型，不连接真实内核",
        ],
        "files": files,
    }

    MANIFEST.write_bytes(json.dumps(manifest, ensure_ascii=False, indent=2).encode("utf-8"))
    SUMS.write_bytes(("\n".join(f"{f['sha256']}  {f['path']}" for f in files) + "\n").encode("utf-8"))
    print(f"manifest: {len(files)} files, {manifest['counts']['total_bytes']} bytes")


if __name__ == "__main__":
    main()
