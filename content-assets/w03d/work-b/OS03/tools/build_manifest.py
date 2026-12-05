# -*- coding: utf-8 -*-
"""生成 W03d 的 manifest.json 与 SHA256SUMS.txt。

排除自引用文件：manifest.json、SHA256SUMS.txt、quality/format-validation.json。
导出型报告（format-validation）不计入哈希，避免“先有校验结果还是先有哈希”的抖动。
"""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXCLUDED = {"manifest.json", "SHA256SUMS.txt", "quality/format-validation.json"}


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def count_lines(rel: str) -> int:
    p = ROOT / rel
    return sum(1 for line in p.read_text(encoding="utf-8").splitlines() if line.strip())


def count_csv(rel: str) -> int:
    with (ROOT / rel).open(encoding="utf-8", newline="") as f:
        return sum(1 for _ in csv.DictReader(f))


def main() -> None:
    lessons = sorted((ROOT / "lessons").glob("K-OS03-*.md"))
    lesson_chars = sum(len(p.read_text(encoding="utf-8")) for p in lessons)
    formula = json.loads((ROOT / "formula/formulas.json").read_text(encoding="utf-8"))
    examples = json.loads((ROOT / "examples/examples.json").read_text(encoding="utf-8"))
    files = []
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file():
            continue
        rel = str(p.relative_to(ROOT)).replace("\\", "/")
        if rel in EXCLUDED:
            continue
        files.append({"path": rel, "bytes": p.stat().st_size, "sha256": sha(p)})

    manifest = {
        "schema": "sw.offline.manifest.v1",
        "pack_id": "W03d-408-OS03",
        "title": "StudyWeave W03d Work-B：408 操作系统 OS03 同步、互斥与死锁（K-OS03-015…017）",
        "produced_at": "2026-12-06",
        "baseline": {
            "repository": "2667598938/studyweave-ai",
            "branch": "content/w03d-b-os03-deadlock-algorithms",
            "verified_commit": "3c8233a93da11d98ddd4171173ddfc0235754c0a",
            "base_content_branch": "content/w03c-b-os03-deadlock-basics",
            "read_mode": "WORKTREE_WRITE_SCOPED_TO_THIS_PACK",
            "main_modified": False,
            "original_os02_package_modified": False,
            "w01_package_modified": False,
            "w02a_package_modified": False,
            "w02b_package_modified": False,
            "w02c_package_modified": False,
        },
        "producer": {
            "role": "AI_CONTENT_PRODUCTION_AGENT",
            "work": "Work B",
            "batch": "W03d",
            "parent_batch": "W03",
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
        "route_note": "W01–W55 路线表未在仓库中找到；W03=OS03、W03c=011…014 系依据 Work A 推荐顺序与每批 4 点推断，待最终审计核对。",
        "sub_batch_split": {
            "W03a": "K-OS03-001…005（前包，已完成）",
            "W03b": "K-OS03-006…010（前包，已完成）",
            "W03c": "K-OS03-011…014（前包，已完成）",
            "W03d": "K-OS03-015…017（本包，已生产待提交）",
        },
        "counts": {
            "knowledge_points": count_csv("knowledge/knowledge-points.csv"),
            "lesson_files": len(lessons),
            "lesson_characters": lesson_chars,
            "structured_blocks": count_lines("knowledge/structured-blocks.jsonl"),
            "retrieval_chunks": count_lines("knowledge/retrieval-chunks.jsonl"),
            "formulas": len(formula["formulas"]),
            "examples": len(examples["items"]),
            "terms": count_csv("terminology/terms.csv"),
            "misconceptions": count_csv("review/misconceptions.csv"),
            "flashcards": count_lines("review/flashcards.jsonl"),
            "prerequisite_edges": count_csv("relations/prerequisites.csv"),
            "cross_chapter_links": count_csv("relations/cross-chapter-links.csv"),
            "media_requirements": count_csv("media/teaching-requirements.csv"),
            "sources": count_csv("sources/source-references.csv"),
            "field_mappings": count_csv("import/field-mapping.csv"),
            "editorial_checks": count_csv("quality/editorial-checklist.csv"),
            "exam_mapping_slots": 3,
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
                "G5_QUESTIONS": "NOT_RUN_NO_OFFICIAL_PAPER",
                "G6_EXPERT_REVIEW": "NOT_ASSIGNED",
            },
        },
        "blockers": [
            "GAP-01 blocks 无结构契约（OPEN）",
            "GAP-02 chunks 无分片契约（OPEN）",
            "GAP-03 公式 schema 未批准（OPEN）",
            "GAP-04 例题 schema 未批准（OPEN）",
            "GAP-06 2027 官方大纲原件未取得（OPEN）",
            "GAP-09 knowledge_edges 外键文档与实表不一致（OPEN）",
            "GAP-11 无官方原卷与答案（OPEN）",
            "GAP-13 教材正文未取得（OPEN）",
            "GAP-14 W03 17 点拆批无路线表确认（OPEN）",
        ],
        "generated_reports_excluded_from_hash": ["quality/format-validation.json"],
        "contract_note": "structured-blocks.jsonl / retrieval-chunks.jsonl / 公式 / 例题字段为候选（CANDIDATE_UNPUBLISHED），不是获批导入协议。",
        "files": files,
    }
    (ROOT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with (ROOT / "SHA256SUMS.txt").open("w", encoding="utf-8", newline="\n") as f:
        for item in files:
            f.write(f"{item['sha256']}  {item['path']}\n")
    print(f"files={len(files)} bytes={manifest['counts']['total_bytes']}")


if __name__ == "__main__":
    main()
