# -*- coding: utf-8 -*-
"""重建 manifest.json 与 SHA256SUMS.txt。

顺序：扫描并统计 → 写 manifest.json → 对全部文件（含 manifest）生成 SHA256SUMS.txt。
不写时间戳以外的动态内容；produced_at 固定为包日期，保证重建可复现。
"""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRODUCED_AT = "2026-12-05"
BASELINE_COMMIT = "8e2c287b5f8030af5877b30715879ce5009125f7"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def count_lines(rel: str) -> int:
    p = ROOT / rel
    if not p.exists():
        return 0
    return sum(1 for l in p.read_text(encoding="utf-8").splitlines() if l.strip())


def main() -> None:
    lessons = sorted((ROOT / "lessons").glob("K-OS01-*.md"))
    lesson_chars = sum(len(p.read_text(encoding="utf-8")) for p in lessons)
    kp_rows = count_lines("knowledge/knowledge-points.csv") - 1

    formulas = json.loads((ROOT / "formula/formulas.json").read_text(encoding="utf-8"))["formulas"]

    files = []
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file():
            continue
        rel = str(p.relative_to(ROOT))
        if rel in {"manifest.json", "SHA256SUMS.txt", "quality/format-validation.json"}:
            continue
        files.append({"path": rel, "bytes": p.stat().st_size, "sha256": sha(p)})

    manifest = {
        "schema": "sw.offline.manifest.v1",
        "pack_id": "W01-408-OS01",
        "title": "StudyWeave W01 Work-B：408 操作系统 OS01 操作系统概述 知识正文包",
        "produced_at": PRODUCED_AT,
        "baseline": {
            "repository": "2667598938/studyweave-ai",
            "branch": "content/w01-b-os01-editorial",
            "verified_commit": BASELINE_COMMIT,
            "base_content_branch": "content/b01-408-os02-20261205",
            "read_mode": "WORKTREE_WRITE_SCOPED_TO_THIS_PACK",
            "main_modified": False,
            "os02_package_modified": False,
        },
        "producer": {
            "role": "AI_CONTENT_PRODUCTION_AGENT",
            "work": "Work B",
            "batch": "W01",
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
            "knowledge_points": kp_rows,
            "lesson_files": len(lessons),
            "lesson_characters": lesson_chars,
            "structured_blocks": count_lines("knowledge/structured-blocks.jsonl"),
            "retrieval_chunks": count_lines("knowledge/retrieval-chunks.jsonl"),
            "formulas": len(formulas),
            "formulas_not_applicable": 1,
            "examples": count_lines("examples/examples.json") and len(
                json.loads((ROOT / "examples/examples.json").read_text(encoding="utf-8"))["items"]
            ),
            "terms": count_lines("terminology/terms.csv") - 1,
            "misconceptions": count_lines("review/misconceptions.csv") - 1,
            "flashcards": count_lines("review/flashcards.jsonl"),
            "prerequisite_edges": count_lines("relations/prerequisites.csv") - 1,
            "cross_chapter_links": count_lines("relations/cross-chapter-links.csv") - 1,
            "media_requirements": count_lines("media/teaching-requirements.csv") - 1,
            "sources": count_lines("sources/source-references.csv") - 1,
            "field_mappings": count_lines("import/field-mapping.csv") - 1,
            "editorial_checks": count_lines("quality/editorial-checklist.csv") - 1,
            "exam_mapping_slots": kp_rows,
            "verified_exam_questions": 0,
            "files": len(files),
            "total_bytes": sum(f["bytes"] for f in files),
        },
        "quality": {
            "format_validation": "quality/format-validation.json",
            "format_status": "SEE_QUALITY_REPORT",
            "gates": {
                "G0_SOURCE": "PARTIAL_BIBLIO_ONLY",
                "G1_GRANULARITY": "SELF_CHECKED",
                "G2_CORE_FACTS": "SELF_CHECKED",
                "G3_COMPUTATION": "SELF_CHECKED",
                "G4_FORMAT_MEDIA": "PARTIAL_MACHINE",
                "G5_QUESTIONS": "NOT_APPLICABLE_WORK_C",
                "G6_PACK_COMPLETENESS": "PASS_MACHINE",
                "G7_RIGHTS_INDEPENDENT_REVIEW": "NOT_RUN",
                "G8_IMPORT_ROUNDTRIP": "NOT_RUN_BLOCKED",
            },
        },
        "blockers": [
            "GAP-01 blocks 无结构契约（OPEN）",
            "GAP-03 scene/媒体无 schema（PARTIAL，对导入仍 OPEN）",
            "GAP-07 跨章外键（PARTIAL）",
            "GAP-09 无批量导入 API（OPEN）",
        ],
        "generated_reports_excluded_from_hash": ["quality/format-validation.json"],
        "contract_note": "structured-blocks.jsonl / retrieval-chunks.jsonl 的字段为候选（CANDIDATE_UNPUBLISHED），不是获批导入协议。",
        "files": files,
    }
    (ROOT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    sums = []
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file() or p.name == "SHA256SUMS.txt" or str(p.relative_to(ROOT)) == "quality/format-validation.json":
            continue
        sums.append(f"{sha(p)}  {p.relative_to(ROOT)}")
    (ROOT / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n", encoding="utf-8")
    print(f"manifest: {len(files)} files; {sum(f['bytes'] for f in files)} bytes; sums {len(sums)} lines")


if __name__ == "__main__":
    main()
