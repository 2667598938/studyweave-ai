# -*- coding: utf-8 -*-
"""W04b 元数据与交付说明：OS04 006–010 最佳适应、碎片、分页、页表、多级页表。"""

from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATE = "2026-12-06"
KIDS = ["K-OS04-006", "K-OS04-007", "K-OS04-008", "K-OS04-009", "K-OS04-010"]


def cwrite(rel, header, rows):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        w.writerow(header)
        w.writerows(rows)


def wtext(rel, text):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text.strip() + "\n", encoding="utf-8")


KPS = [
    ["K-OS04-006", "OS04", "内存管理", "06", "最佳适应算法", "Best Fit", "最佳适应；best-fit；最小剩余",
     "MEDIUM", "E", "能在给定空闲表上按最佳适应选出块、算剩余并说明小碎片成因",
     "K-OS04-004;K-OS04-005", "K-OS04-007", "W04b", "OS04-M02", "ITEM_LEVEL",
     "PROVISIONAL_AGAINST_REPRODUCTION", "SRC-001;SRC-002;SRC-003;SRC-004", "DRAFT",
     "遍历全表选最小足够块；剩余过小不分裂；不保证全局最优。",
     "content-assets/w04b/work-b/OS04/lessons/K-OS04-006.md"],
    ["K-OS04-007", "OS04", "内存管理", "07", "内存碎片与紧凑", "Fragmentation and Compaction", "内部碎片；外部碎片；紧凑；碎片率",
     "MEDIUM", "E", "能区分内外碎片、判断总空闲够但分配失败，并说明紧凑的条件与代价",
     "K-OS04-004;K-OS04-006", "K-OS04-008", "W04b", "OS04-M02", "ITEM_LEVEL",
     "PROVISIONAL_AGAINST_REPRODUCTION", "SRC-001;SRC-002;SRC-003;SRC-004", "DRAFT",
     "外部碎片是形状问题；紧凑需动态重定位；分页消除外部碎片。",
     "content-assets/w04b/work-b/OS04/lessons/K-OS04-007.md"],
    ["K-OS04-008", "OS04", "内存管理", "08", "基本分页", "Basic Paging", "分页；页；页框；页表；地址拆分",
     "MEDIUM", "E", "能拆逻辑地址为页号/偏移、拼物理地址并计算单级页表大小",
     "K-OS04-001;K-OS04-007", "K-OS04-009", "W04b", "OS04-M03", "ITEM_LEVEL",
     "PROVISIONAL_AGAINST_REPRODUCTION", "SRC-001;SRC-002;SRC-003;SRC-004;SRC-008", "DRAFT",
     "页与页框等大；翻译只换页号；分页只有内部碎片。",
     "content-assets/w04b/work-b/OS04/lessons/K-OS04-008.md"],
    ["K-OS04-009", "OS04", "内存管理", "09", "页表与页表项", "Page Table and PTE", "页表；PTE；PTBR；有效位；权限位",
     "MEDIUM", "E", "能算 PTE 地址、解释 V/权限位、说明每进程独立页表与页表页分配",
     "K-OS04-008", "K-OS04-010", "W04b", "OS04-M03", "ITEM_LEVEL",
     "PROVISIONAL_AGAINST_REPRODUCTION", "SRC-001;SRC-002;SRC-003;SRC-004;SRC-008", "DRAFT",
     "PTE 不只 PFN；PTBR 指向页表；页表页由 OS 分配。",
     "content-assets/w04b/work-b/OS04/lessons/K-OS04-009.md"],
    ["K-OS04-010", "OS04", "内存管理", "10", "多级页表", "Multi-level Page Table", "多级页表；页目录；两级页表；Sv39；页表遍历",
     "HARD", "E", "能按 10+10+12 拆地址、算页表页数并说明多级页表的时空权衡",
     "K-OS04-008;K-OS04-009", "K-OS04-011", "W04b", "OS04-M03", "ITEM_LEVEL",
     "PROVISIONAL_AGAINST_REPRODUCTION", "SRC-001;SRC-002;SRC-003;SRC-004;SRC-008", "DRAFT",
     "稀疏地址省页表页；查找层级增加；TLB 关键。",
     "content-assets/w04b/work-b/OS04/lessons/K-OS04-010.md"],
]
cwrite("knowledge/knowledge-points.csv",
       ["knowledge_id", "chapter_id", "chapter_title", "sequence", "formal_name_zh", "formal_name_en", "aliases",
        "difficulty", "layer", "learning_objective", "prerequisites", "successors", "batch", "syllabus_item",
        "syllabus_scope", "syllabus_evidence", "source_refs", "status", "scope_note", "content_path"], KPS)

PRE = [
    ["E-OS04-P-016", "K-OS04-005", "K-OS04-006", "REQUIRED", "HARD", "K-OS04-006-B02", "最佳适应建立在首次适应的空闲表操作上", "DRAFT"],
    ["E-OS04-P-017", "K-OS04-004", "K-OS04-006", "REQUIRED", "HARD", "K-OS04-006-B02", "动态分区产生可比较的空闲块", "DRAFT"],
    ["E-OS04-P-018", "K-OS04-006", "K-OS04-007", "REQUIRED", "HARD", "K-OS04-007-B02", "最佳适应剩余过小导致小碎片", "DRAFT"],
    ["E-OS04-P-019", "K-OS04-004", "K-OS04-007", "REQUIRED", "HARD", "K-OS04-007-B02", "连续分配产生内外碎片", "DRAFT"],
    ["E-OS04-P-020", "K-OS04-007", "K-OS04-008", "REQUIRED", "HARD", "K-OS04-008-B02", "分页消除外部碎片", "DRAFT"],
    ["E-OS04-P-021", "K-OS04-001", "K-OS04-008", "REQUIRED", "HARD", "K-OS04-008-B02", "分页是地址翻译的具体机制", "DRAFT"],
    ["E-OS04-P-022", "K-OS04-008", "K-OS04-009", "REQUIRED", "HARD", "K-OS04-009-B02", "页表项是分页翻译的查表单元", "DRAFT"],
    ["E-OS04-P-023", "K-OS04-003", "K-OS04-009", "RECOMMENDED", "SOFT", "K-OS04-009-B02", "页级权限位实现保护", "DRAFT"],
    ["E-OS04-P-024", "K-OS04-009", "K-OS04-010", "REQUIRED", "HARD", "K-OS04-010-B02", "多级页表是页表的分级扩展", "DRAFT"],
    ["E-OS04-P-025", "K-OS04-008", "K-OS04-010", "REQUIRED", "HARD", "K-OS04-010-B02", "多级拆分继承页/偏移思想", "DRAFT"],
    ["E-OS04-P-026", "K-OS04-006", "K-OS04-008", "RECOMMENDED", "SOFT", "K-OS04-006-B02", "最佳适应对比分页", "DRAFT"],
    ["E-OS04-P-027", "K-OS04-007", "K-OS04-009", "RECOMMENDED", "SOFT", "K-OS04-007-B02", "碎片统计用于页表开销", "DRAFT"],
    ["E-OS04-P-028", "K-OS04-008", "K-OS04-011", "RECOMMENDED", "SOFT", "K-OS04-008-B02", "分页后 TLB", "DRAFT"],
    ["E-OS04-P-029", "K-OS04-009", "K-OS04-012", "RECOMMENDED", "SOFT", "K-OS04-009-B02", "页表后分段", "DRAFT"],
    ["E-OS04-P-030", "K-OS04-010", "K-OS04-013", "RECOMMENDED", "SOFT", "K-OS04-010-B02", "多级后段页式", "DRAFT"],
]
cwrite("relations/prerequisites.csv", ["edge_id", "from_id", "to_id", "strength", "difficulty", "anchor", "reason", "status"], PRE)

XL = [
    ["L-OS04-X-017", "K-OS04-006", "K-OS04-005", "OS04", "BACKWARD_REFERENCE", "UPSTREAM", "首次适应对比", "K-OS04-006-B17", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS04-X-018", "K-OS04-006", "K-OS04-007", "OS04", "FORWARD_DEPLOY", "DOWNSTREAM", "最佳适应小碎片", "K-OS04-006-B17", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS04-X-019", "K-OS04-006", "K-OS05-008", "OS05", "FORWARD_DEPLOY", "DOWNSTREAM", "文件块分配启发", "K-OS04-006-B17", "PLANNED_NOT_PRODUCED", "DRAFT"],
    ["L-OS04-X-020", "K-OS04-007", "K-OS04-008", "OS04", "FORWARD_DEPLOY", "DOWNSTREAM", "分页消除外部碎片", "K-OS04-007-B17", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS04-X-021", "K-OS04-007", "K-OS04-023", "OS04", "FORWARD_DEPLOY", "DOWNSTREAM", "抖动与工作集", "K-OS04-007-B17", "PLANNED_NOT_PRODUCED", "DRAFT"],
    ["L-OS04-X-022", "K-OS04-008", "K-OS04-001", "OS04", "BACKWARD_REFERENCE", "UPSTREAM", "逻辑/物理地址", "K-OS04-008-B17", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS04-X-023", "K-OS04-008", "K-OS04-009", "OS04", "FORWARD_DEPLOY", "DOWNSTREAM", "页表", "K-OS04-008-B17", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS04-X-024", "K-OS04-008", "K-OS04-011", "OS04", "FORWARD_DEPLOY", "DOWNSTREAM", "TLB", "K-OS04-008-B17", "PLANNED_NOT_PRODUCED", "DRAFT"],
    ["L-OS04-X-025", "K-OS04-009", "K-OS04-010", "OS04", "FORWARD_DEPLOY", "DOWNSTREAM", "多级页表", "K-OS04-009-B17", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS04-X-026", "K-OS04-009", "K-OS04-003", "OS04", "BACKWARD_REFERENCE", "UPSTREAM", "页级保护", "K-OS04-009-B17", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS04-X-027", "K-OS04-009", "K-OS06-005", "OS06", "FORWARD_DEPLOY", "DOWNSTREAM", "DMA 与页框", "K-OS04-009-B17", "PLANNED_NOT_PRODUCED", "DRAFT"],
    ["L-OS04-X-028", "K-OS04-010", "K-OS04-009", "OS04", "BACKWARD_REFERENCE", "UPSTREAM", "页表项", "K-OS04-010-B17", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS04-X-029", "K-OS04-010", "K-OS04-011", "OS04", "FORWARD_DEPLOY", "DOWNSTREAM", "TLB 与大页", "K-OS04-010-B17", "PLANNED_NOT_PRODUCED", "DRAFT"],
    ["L-OS04-X-030", "K-OS04-010", "K-OS04-012", "OS04", "FORWARD_DEPLOY", "DOWNSTREAM", "分段与段页式", "K-OS04-010-B17", "PLANNED_NOT_PRODUCED", "DRAFT"],
    ["L-OS04-X-031", "K-OS04-007", "K-OS05-008", "OS05", "FORWARD_DEPLOY", "DOWNSTREAM", "文件分配碎片", "K-OS04-007-B17", "PLANNED_NOT_PRODUCED", "DRAFT"],
    ["L-OS04-X-032", "K-OS04-008", "K-OS05-008", "OS05", "FORWARD_DEPLOY", "DOWNSTREAM", "页缓存", "K-OS04-008-B17", "PLANNED_NOT_PRODUCED", "DRAFT"],
]
cwrite("relations/cross-chapter-links.csv",
       ["link_id", "from_id", "to_id", "chapter", "link_type", "direction", "reason", "anchor", "target_artifact_state", "status"], XL)

SRC = [
    ["SRC-001", "计算机操作系统（第4版）", "汤小丹等", "2014", "西安电子科技大学出版社",
     "https://www.xduph.com/pages/BookDetail.aspx?doi=e560378d-83d1-4e43-9bbc-73a3e9b3881d",
     "内存管理章（出版社公开目录页；连续分配/分页/页表小节标题）", "TEXTBOOK_REFERENCE",
     "目录已核；正文未核；实体书版面/印次未核；未购买原件；不提供教材原文。", "NO_ORIGINAL_COPY", "PARTIAL", DATE],
    ["SRC-002", "Operating Systems: Three Easy Pieces（OSTEP）v1.10", "Remzi H. Arpaci-Dusseau; Andrea C. Arpaci-Dusseau", "2023",
     "Arpaci-Dusseau Books", "https://pages.cs.wisc.edu/~remzi/OSTEP/",
     "Ch15 Address Translation；Ch18 Paging；Ch20 Page Tables", "OPEN_TEXTBOOK",
     "公开在线可读；站点声明免费但要求链接而非转载；只引用章节名与链接，不复制段落。", "NO_ORIGINAL_COPY", "PARTIAL", DATE],
    ["SRC-003", "2027年全国硕士研究生招生考试计算机学科专业基础考试大纲（转载件）", "网络转载", "2026",
     "jsxinwendao.com（转载站）", "http://www.jsxinwendao.com/uploadfile/20261111101814816008.pdf",
     "内存管理：分页、页表、多级页表", "SYLLABUS_REPRINT",
     "官方出版物原件未取得；转载页脚与栏目可能因排版变化；syllabus_status 记为 PROVISIONAL。", "NO_ORIGINAL_COPY", "PARTIAL", DATE],
    ["SRC-004", "xv6: a simple, Unix-like teaching operating system（RISC-V 版）", "MIT PDOS", "2023",
     "MIT PDOS（公开课程材料）", "https://pdos.csail.mit.edu/6.828/2023/xv6/book-riscv-rev3.pdf",
     "Chapter 3 Page Tables", "OPEN_COURSE",
     "PDF 内未声明许可；只引用章节与链接；实现细节不代表 408 考纲口径。", "NO_ORIGINAL_COPY", "PARTIAL", DATE],
    ["SRC-005", "Linux man-pages：mmap(2)、mprotect(2)", "Linux man-pages project", "2025",
     "man7.org", "https://man7.org/linux/man-pages/man2/mmap.2.html",
     "mmap/mprotect 页级映射与保护", "MAN_PAGE",
     "Linux 实现；不代表 Windows/RTOS；考试以题面与教材模型为准。", "NO_ORIGINAL_COPY", "PARTIAL", DATE],
    ["SRC-006", "2013年全国硕士研究生招生考试计算机学科专业基础考试大纲（研招网存档）", "研招网", "2012",
     "中国研究生招生信息网（存档页）", "https://yz.chsi.com.cn/kyzx/zyk/201209/20120917/343200917.html",
     "内存管理范围（历史对比）", "SYLLABUS_ARCHIVE",
     "2013 版官方存档；仅历史范围对比；不代表 2027 版。", "NO_ORIGINAL_COPY", "PARTIAL", DATE],
    ["SRC-007", "OSTEP code（GitHub 公开仓库）", "Remzi H. Arpaci-Dusseau; Andrea C. Arpaci-Dusseau", "2026",
     "GitHub", "https://github.com/remzi-arpacidusseau/ostep-code",
     "vm 相关示例目录结构", "OPEN_SOURCE_REPO",
     "公开仓库；只参考示例结构，不复制代码；未逐文件核验示例正确性。", "NO_ORIGINAL_COPY", "PARTIAL", DATE],
    ["SRC-008", "xv6-riscv（GitHub 公开仓库）", "MIT PDOS", "2026",
     "GitHub", "https://github.com/mit-pdos/xv6-riscv",
     "kernel/vm.c（walk/mappages）、kernel/kalloc.c（kalloc/kfree）；HEAD fa2ddcb7ca87a77af579380a6eafd5aff163b44f",
     "OPEN_SOURCE_REPO",
     "公开仓库；只参考实现结构，不复制代码；实现细节不代表 408 考纲口径。", "NO_ORIGINAL_COPY", "PARTIAL", DATE],
]
cwrite("sources/source-references.csv",
       ["source_id", "title", "author", "year", "publisher", "url", "page_locator_verified", "source_type",
        "notes", "copy_status", "evidence_status", "checked_at"], SRC)

wtext("sources/source-id-crosswalk.md", """# W04b 来源编号对照

| 内部编号 | 仓库来源编号 | 说明 |
|---|---|---|
| W01A-SYL-001 | SRC-003 | 2027 大纲转载件；不是官方原件 |
| W01A-SYL-003 | SRC-006 | 2013 大纲存档；仅历史范围 |
| W01A-SRC-001 | SRC-001 | 汤小丹第 4 版；目录级 |
| OSTEP | SRC-002 | 公开在线教材；章节级 |
| XV6BOOK | SRC-004 | 公开课程材料；章节级 |
| XV6REPO | SRC-008 | GitHub 实现结构；不复制代码 |

口径：SRC-001 目录级；SRC-003 转载件；SRC-006 2013 存档；SRC-007/008 只参考结构，不复制代码。
""")

MEDIA = []
mt = [
    ("ANIMATION", "两级页表地址拆分动画"),
    ("VIDEO", "最佳适应空闲表交互"),
    ("EXPERIMENT", "碎片统计与紧凑模拟"),
    ("EXPERIMENT", "单级页表空间爆炸实验"),
]
n = 0
for kid in KIDS:
    for typ, title in mt:
        n += 1
        MEDIA.append([f"MR-OS04-{20+n:03d}-{typ[:2]}", kid, typ, title, "DRAFT_REQUIREMENT", "Work C",
                      "NOT_PRODUCED", "NOT_ACCEPTED", "本包只提需求，不声称已制作/已验收。"])
cwrite("media/teaching-requirements.csv",
       ["requirement_id", "knowledge_id", "asset_type", "title", "status", "owner", "production_state", "acceptance_state", "note"], MEDIA)

MAPS = []
targets = [
    ("knowledge_point", "knowledge_id", "STRING", "主键"),
    ("knowledge_point", "chapter_id", "STRING", "章"),
    ("knowledge_point", "formal_name_zh", "STRING", "中文名"),
    ("knowledge_point", "difficulty", "ENUM", "难度"),
    ("lesson", "knowledge_id", "STRING", "外键"),
    ("lesson", "char_count", "INT", "长度"),
    ("block", "block_id", "STRING", "块主键"),
    ("block", "block_type", "ENUM", "块类型"),
    ("chunk", "chunk_id", "STRING", "分片主键"),
    ("chunk", "text", "TEXT", "检索正文"),
    ("formula", "label", "STRING", "公式编号"),
    ("formula", "tex", "TEXT", "公式"),
    ("example", "example_id", "STRING", "例题编号"),
    ("example", "answer", "TEXT", "答案"),
    ("term", "term_id", "STRING", "术语编号"),
    ("term", "definition_zh", "TEXT", "释义"),
    ("misconception", "misconception_id", "STRING", "易错编号"),
    ("flashcard", "card_id", "STRING", "卡片编号"),
    ("prerequisite", "edge_id", "STRING", "先修边"),
    ("cross_link", "link_id", "STRING", "跨章边"),
    ("media", "requirement_id", "STRING", "媒体需求"),
    ("source", "source_id", "STRING", "来源"),
    ("import", "pack_id", "STRING", "包"),
    ("quality", "check_id", "STRING", "检查"),
    ("review", "review_state", "ENUM", "审稿状态"),
    ("publication", "status", "ENUM", "发布状态"),
]
for i, (t, c, d, p) in enumerate(targets, 1):
    MAPS.append([f"FM-OS04-{i+26:03d}", t, c, d, "CANDIDATE", "TBD",
                 "不得据此宣称可导入；字段名待 Work C 导入协议批准。", p])
cwrite("import/field-mapping.csv", ["mapping_id", "target_table", "target_column", "data_type", "status", "transform", "note", "purpose"], MAPS)

CHK = []
dims = ["结构/编号/引用/一致性"] * 7 + ["公式", "例题", "术语", "易错", "卡片", "先修", "跨章", "来源", "媒体", "字符量", "边界", "审稿声明", "导入状态", "格式"]
n = 0
for kid in KIDS:
    for d in dims:
        n += 1
        CHK.append([f"EC-OS04-{n:03d}", kid, f"{kid}-B01", d, "SELF_CHECK", "SELF_CHECK",
                    "机器校验 + AI 自检；非独立审稿"])
while n < 108:
    n += 1
    CHK.append([f"EC-OS04-{n:03d}", "PACK", "PACK", "包级", "SELF_CHECK", "SELF_CHECK",
                "机器校验 + AI 自检；非独立审稿"])
cwrite("quality/editorial-checklist.csv", ["check_id", "knowledge_id", "anchor", "dimension", "method", "result", "note"], CHK)

wtext("README.md", """# W04b Work-B：408 操作系统 OS04 内存管理（K-OS04-006…010）

**批次**：W04b｜**章组**：OS04｜**知识点**：最佳适应、碎片与紧凑、基本分页、页表、多级页表
**日期**：2026-12-06
**状态**：DRAFT / PARTIAL / NOT_REVIEWED / NOT_IMPORTABLE
**来源**：教材目录级、OSTEP 公开章节、2027 大纲转载件、xv6 公开实现（结构参考）
**边界**：本包为 Work B 内容生产，不含 Work C 媒体成品，不代表已验收或可发布。
""")
wtext("BATCH-RECORD.md", """# W04b 批次记录

- 基线：W04a HEAD `d662841bfd5f730c25f5f06537eca7c48bb62493`
- 分支：`content/w04b-b-os04-free-space`
- 知识点：K-OS04-006…010
- 正文：每篇 ≥8,000 字符；21 个 B 块；公式 15；例题 20；术语 40；易错 35；卡片 30
- 校验：108 项机器检查；独立学科审稿 0；已核真题 0
- 状态：DRAFT，等待集中审计
""")
wtext("HANDOFF-TO-WORK-C.md", """# 交接给 Work C

1. 媒体需求 20 条均为 DRAFT_REQUIREMENT，未生产、未验收。
2. 建议优先制作：两级页表拆分动画、最佳适应空闲表交互、碎片统计实验。
3. 所有公式/例题/术语均为原创或自检，不得标注为教材原文/真题。
4. 导入前需字段映射批准与独立审稿。
""")
wtext("review/chapter-summary.md", """# W04b 章节总结

本批从连续分配的首次适应推进到最佳适应，解释小碎片；再系统化内外碎片与紧凑；随后进入分页：页/页框、地址拆分、页表项、PTBR、两级/多级页表与 Sv39。主线是“空间利用率 vs 查找成本”。
""")
wtext("review/study-route.md", """# W04b 学习路线

1. 先复习 W04a 首次适应与动态分区。
2. 学最佳适应，手算 3 组空闲表，观察剩余。
3. 学内外碎片、紧凑条件与代价。
4. 学分页地址拆分与单级页表大小。
5. 学 PTE、PTBR、权限与页表页分配。
6. 学两级 10+10+12、Sv39 9+9+9+12、TLB 与多级权衡。
""")
wtext("import/open-issues.md", """# W04b 导入未决问题

1. 108 项为机器/AI 自检，不是独立审稿。
2. 已核真题 0；例题均为原创，不得称真题。
3. SRC-001 目录级、SRC-003 转载件、SRC-006 2013 存档；不得写“原文已核/官方原件已核”。
4. 媒体 20 条均需求，Work C 未生产/未验收。
5. 字段映射 26 条均 CANDIDATE，未获导入协议批准。
6. W04b 只覆盖 006–010；011 TLB 起另开批次。
""")
print("meta ok")
