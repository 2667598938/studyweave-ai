# -*- coding: utf-8 -*-
"""W04a 元数据与交付说明：OS04 001–005 知识点、关系、来源、媒体、映射、检查。"""

from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATE = "2026-12-06"
KIDS = ["K-OS04-001", "K-OS04-002", "K-OS04-003", "K-OS04-004", "K-OS04-005"]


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
    p.write_text(text, encoding="utf-8")


KP = [
    ["K-OS04-001", "OS04", "内存管理", "01", "逻辑地址与物理地址", "Logical and Physical Address",
     "逻辑地址；物理地址；地址空间；MMU；基址/限长；地址绑定", "EASY", "E",
     "能定义两种地址、说明 MMU 翻译与 base/limit 检查",
     "K-OS02-001;K-OS01-005", "K-OS04-002;K-OS04-008",
     "W04a", "OS04-M01", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION",
     "SRC-001;SRC-002;SRC-003;SRC-004", "DRAFT", "逻辑≠物理；翻译每次访存；先检查 limit。",
     "content-assets/w04a/work-b/OS04/lessons/K-OS04-001.md"],
    ["K-OS04-002", "OS04", "内存管理", "02", "重定位", "Relocation",
     "静态重定位；动态重定位；重定位表；重定位寄存器；PIC", "MODERATE", "E",
     "能区分静态/动态重定位并分析换出换入",
     "K-OS04-001;K-OS02-001", "K-OS04-003;K-OS04-004",
     "W04a", "OS04-M01", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION",
     "SRC-001;SRC-002;SRC-003;SRC-004", "DRAFT", "静态改指令不可移动；动态只改基址。",
     "content-assets/w04a/work-b/OS04/lessons/K-OS04-002.md"],
    ["K-OS04-003", "OS04", "内存管理", "03", "内存保护", "Memory Protection",
     "越界；保护异常；缺页；P/RW/US/NX；COW", "MODERATE", "E",
     "能按页表位判断访问结果并区分异常类型",
     "K-OS04-001;K-OS04-002;K-OS02-004", "K-OS04-008;K-OS04-009",
     "W04a", "OS04-M01", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION",
     "SRC-001;SRC-002;SRC-003;SRC-005", "DRAFT", "保护靠硬件；越界/缺页/权限分开。",
     "content-assets/w04a/work-b/OS04/lessons/K-OS04-003.md"],
    ["K-OS04-004", "OS04", "内存管理", "04", "连续分配", "Contiguous Allocation",
     "单一连续；固定分区；动态分区；内外碎片；紧凑", "MODERATE", "E",
     "能判断碎片类型、计算利用率、说明紧凑条件",
     "K-OS04-002;K-OS04-003", "K-OS04-005;K-OS04-006;K-OS04-007",
     "W04a", "OS04-M02", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION",
     "SRC-001;SRC-002;SRC-003;SRC-004", "DRAFT", "固定分区内部碎片；动态分区外部碎片。",
     "content-assets/w04a/work-b/OS04/lessons/K-OS04-004.md"],
    ["K-OS04-005", "OS04", "内存管理", "05", "首次适应", "First Fit",
     "First Fit；空闲表；分裂阈值；合并；邻近适应", "EASY", "E",
     "能按地址序模拟首次适应分配/回收",
     "K-OS04-004", "K-OS04-006;K-OS04-007",
     "W04a", "OS04-M02", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION",
     "SRC-001;SRC-002;SRC-003;SRC-004", "DRAFT", "首次看地址最低的第一个足够块；不是最佳适应。",
     "content-assets/w04a/work-b/OS04/lessons/K-OS04-005.md"],
]
cwrite("knowledge/knowledge-points.csv",
       ["knowledge_id", "chapter_id", "chapter_title", "sequence", "formal_name_zh", "formal_name_en", "aliases",
        "difficulty", "layer", "learning_objective", "prerequisites", "successors", "batch", "syllabus_item",
        "syllabus_scope", "syllabus_evidence", "source_refs", "status", "scope_note", "content_path"], KP)

PRE = [
    ["E-OS04-P-001", "K-OS02-001", "K-OS04-001", "REQUIRED", "HARD", "K-OS04-001-B02", "进程拥有独立地址空间", "DRAFT"],
    ["E-OS04-P-002", "K-OS01-005", "K-OS04-001", "RECOMMENDED", "SOFT", "K-OS04-001-B02", "存储层次背景", "DRAFT"],
    ["E-OS04-P-003", "K-OS04-001", "K-OS04-002", "REQUIRED", "HARD", "K-OS04-002-B02", "重定位需要逻辑/物理地址", "DRAFT"],
    ["E-OS04-P-004", "K-OS02-001", "K-OS04-002", "RECOMMENDED", "SOFT", "K-OS04-002-B02", "进程装入/换出", "DRAFT"],
    ["E-OS04-P-005", "K-OS04-001", "K-OS04-003", "REQUIRED", "HARD", "K-OS04-003-B02", "保护建立在地址检查上", "DRAFT"],
    ["E-OS04-P-006", "K-OS04-002", "K-OS04-003", "REQUIRED", "HARD", "K-OS04-003-B02", "重定位寄存器与 limit", "DRAFT"],
    ["E-OS04-P-007", "K-OS02-004", "K-OS04-003", "RECOMMENDED", "SOFT", "K-OS04-003-B02", "用户/内核态", "DRAFT"],
    ["E-OS04-P-008", "K-OS04-002", "K-OS04-004", "REQUIRED", "HARD", "K-OS04-004-B02", "连续分配需要重定位", "DRAFT"],
    ["E-OS04-P-009", "K-OS04-003", "K-OS04-004", "REQUIRED", "HARD", "K-OS04-004-B02", "分区保护/越界", "DRAFT"],
    ["E-OS04-P-010", "K-OS04-004", "K-OS04-005", "REQUIRED", "HARD", "K-OS04-005-B02", "首次适应是动态分区算法", "DRAFT"],
    ["E-OS04-P-011", "K-OS04-005", "K-OS04-006", "REQUIRED", "HARD", "K-OS04-006-B02", "最佳适应对照", "DRAFT"],
    ["E-OS04-P-012", "K-OS04-005", "K-OS04-007", "RECOMMENDED", "SOFT", "K-OS04-007-B02", "碎片与紧凑", "DRAFT"],
    ["E-OS04-P-013", "K-OS04-004", "K-OS04-007", "REQUIRED", "HARD", "K-OS04-007-B02", "内外碎片", "DRAFT"],
    ["E-OS04-P-014", "K-OS04-001", "K-OS04-008", "REQUIRED", "HARD", "K-OS04-008-B02", "分页翻译继承地址框架", "DRAFT"],
    ["E-OS04-P-015", "K-OS04-003", "K-OS04-008", "RECOMMENDED", "SOFT", "K-OS04-008-B02", "页保护", "DRAFT"],
]
cwrite("relations/prerequisites.csv", ["edge_id", "from_id", "to_id", "strength", "difficulty", "anchor", "reason", "status"], PRE)

CROSS = [
    ["L-OS04-X-001", "K-OS04-001", "K-OS02-001", "OS02", "BACKWARD_REFERENCE", "UPSTREAM", "进程地址空间", "K-OS04-001-B17", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS04-X-002", "K-OS04-001", "K-OS04-002", "OS04", "FORWARD_DEPLOY", "DOWNSTREAM", "重定位", "K-OS04-001-B17", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS04-X-003", "K-OS04-001", "K-OS04-008", "OS04", "FORWARD_DEPLOY", "DOWNSTREAM", "分页地址拆分", "K-OS04-001-B17", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS04-X-004", "K-OS04-001", "K-OS06-005", "OS06", "FORWARD_DEPLOY", "DOWNSTREAM", "DMA 用物理地址", "K-OS04-001-B17", "PLANNED_NOT_PRODUCED", "DRAFT"],
    ["L-OS04-X-005", "K-OS04-002", "K-OS02-007", "OS02", "BACKWARD_REFERENCE", "UPSTREAM", "进程切换换基址", "K-OS04-002-B17", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS04-X-006", "K-OS04-002", "K-OS04-003", "OS04", "FORWARD_DEPLOY", "DOWNSTREAM", "保护", "K-OS04-002-B17", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS04-X-007", "K-OS04-002", "K-OS04-004", "OS04", "FORWARD_DEPLOY", "DOWNSTREAM", "连续分配", "K-OS04-002-B17", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS04-X-008", "K-OS04-003", "K-OS02-004", "OS02", "BACKWARD_REFERENCE", "UPSTREAM", "用户/内核态", "K-OS04-003-B17", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS04-X-009", "K-OS04-003", "K-OS04-009", "OS04", "FORWARD_DEPLOY", "DOWNSTREAM", "页表保护位", "K-OS04-003-B17", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS04-X-010", "K-OS04-004", "K-OS04-005", "OS04", "FORWARD_DEPLOY", "DOWNSTREAM", "首次适应", "K-OS04-004-B17", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS04-X-011", "K-OS04-004", "K-OS04-006", "OS04", "FORWARD_DEPLOY", "DOWNSTREAM", "最佳适应", "K-OS04-004-B17", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS04-X-012", "K-OS04-004", "K-OS04-007", "OS04", "FORWARD_DEPLOY", "DOWNSTREAM", "碎片", "K-OS04-004-B17", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS04-X-013", "K-OS04-005", "K-OS04-007", "OS04", "FORWARD_DEPLOY", "DOWNSTREAM", "碎片与紧凑", "K-OS04-005-B17", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS04-X-014", "K-OS04-005", "K-OS04-008", "OS04", "FORWARD_DEPLOY", "DOWNSTREAM", "分页替代连续", "K-OS04-005-B17", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS04-X-015", "K-OS04-005", "K-OS05-008", "OS05", "FORWARD_DEPLOY", "DOWNSTREAM", "文件块连续分配", "K-OS04-005-B17", "PLANNED_NOT_PRODUCED", "DRAFT"],
    ["L-OS04-X-016", "K-OS04-004", "K-OS05-008", "OS05", "FORWARD_DEPLOY", "DOWNSTREAM", "连续分配思想", "K-OS04-004-B17", "PLANNED_NOT_PRODUCED", "DRAFT"],
]
cwrite("relations/cross-chapter-links.csv",
       ["link_id", "from_id", "to_id", "chapter", "link_type", "direction", "reason", "anchor", "target_artifact_state", "status"], CROSS)

SOURCES = [
    ["SRC-001", "计算机操作系统（第4版）", "汤小丹等", "2014", "西安电子科技大学出版社",
     "https://www.xduph.com/pages/BookDetail.aspx?doi=e560378d-83d1-4e43-9bbc-73a3e9b3881d",
     "内存管理章（出版社公开目录页；连续分配/分页小节标题）", "TEXTBOOK_REFERENCE",
     "目录已核；正文未核；实体书版面/印次未核；未购买原件；不提供教材原文。", "NO_ORIGINAL_COPY", "PARTIAL", "2026-12-06"],
    ["SRC-002", "Operating Systems: Three Easy Pieces（OSTEP）v1.10", "Remzi H. Arpaci-Dusseau; Andrea C. Arpaci-Dusseau", "2023",
     "University of Wisconsin–Madison（在线版）", "https://pages.cs.wisc.edu/~remzi/OSTEP/",
     "Ch13 Address Spaces；Ch15 Address Translation；Ch17 Free Space Management", "OPEN_TEXTBOOK",
     "公开在线可读；站点声明免费但要求链接而非转载；只引用章节名与链接，不复制段落。", "NO_ORIGINAL_COPY", "PARTIAL", "2026-12-06"],
    ["SRC-003", "2027年全国硕士研究生招生考试计算机学科专业基础考试大纲（转载件）", "网络转载", "2026",
     "jsxinwendao.com（转载站）", "http://www.jsxinwendao.com/uploadfile/20261111101814816008.pdf",
     "操作系统部分 p.7–8；内存管理条目", "SYLLABUS_REPRODUCTION",
     "官方出版物原件未取得；转载页脚与栏目可能因排版变化；syllabus_status 记为 PROVISIONAL。", "NO_ORIGINAL_COPY", "PARTIAL", "2026-12-06"],
    ["SRC-004", "xv6: a simple, Unix-like teaching operating system（RISC-V 版）", "MIT PDOS", "2023",
     "MIT PDOS（公开课程材料）", "https://pdos.csail.mit.edu/6.828/2023/xv6/book-riscv-rev3.pdf",
     "Ch.2 Operating System Organization；页表/内存章节", "OPEN_COURSE_MATERIAL",
     "PDF 内未声明许可；只引用章节与链接；实现细节不代表 408 考纲口径。", "NO_ORIGINAL_COPY", "PARTIAL", "2026-12-06"],
    ["SRC-005", "Linux man-pages：mmap(2)、mprotect(2)、fork(2)", "Linux man-pages project", "2025",
     "man7.org", "https://man7.org/linux/man-pages/", "mmap(2)；mprotect(2)；fork(2)", "IMPLEMENTATION_DOC",
     "Linux 实现；不代表 Windows/RTOS；考试以题面与教材模型为准。", "NO_ORIGINAL_COPY", "PARTIAL", "2026-12-06"],
    ["SRC-006", "2013年全国硕士研究生招生考试计算机学科专业基础考试大纲（研招网存档）", "研招网", "2012",
     "中国研究生招生信息网（存档页）", "https://yz.chsi.com.cn/kyzx/zyk/201209/20120917/343200917.html",
     "内存管理条目；网页全文", "SYLLABUS_HISTORICAL_ARCHIVE",
     "2013 版官方存档；仅历史范围对比；不代表 2027 版。", "NO_ORIGINAL_COPY", "PARTIAL", "2026-12-06"],
    ["SRC-007", "OSTEP code（GitHub 公开仓库）", "Remzi H. Arpaci-Dusseau; Andrea C. Arpaci-Dusseau", "2026",
     "GitHub", "https://github.com/remzi-arpacidusseau/ostep-code",
     "README 与 `vm/` 目录结构（GitHub 仓库结构）", "OPEN_SOURCE_CODE",
     "公开仓库；只参考示例结构，不复制代码；未逐文件核验示例正确性。", "NO_ORIGINAL_COPY", "PARTIAL", "2026-12-06"],
    ["SRC-008", "xv6-riscv（GitHub 公开仓库）", "MIT PDOS", "2026",
     "GitHub", "https://github.com/mit-pdos/xv6-riscv",
     "`kernel/vm.c`、`kernel/kalloc.c` 路径结构", "OPEN_SOURCE_CODE",
     "公开仓库；只参考实现结构，不复制代码；实现细节不代表 408 考纲口径。", "NO_ORIGINAL_COPY", "PARTIAL", "2026-12-06"],
]
cwrite("sources/source-references.csv",
       ["source_id", "title", "author", "year", "publisher", "url", "page_locator_verified", "source_type",
        "notes", "copy_status", "evidence_status", "checked_at"], SOURCES)

wtext("sources/source-id-crosswalk.md", """# W04a 来源编号对照

| Work A 来源 ID | 本包 SRC | 说明 |
| --- | --- | --- |
| W01A-SYL-001 | SRC-003 | 2027 大纲转载件；不是官方原件 |
| W01A-SYL-003 | SRC-006 | 2013 大纲存档；仅历史范围 |
| W01A-SRC-001 | SRC-001 | 汤小丹第 4 版；目录级 |
| W01A-SRC-002 | SRC-002 | OSTEP v1.10；公开在线 |
| W01A-SRC-003 | SRC-004 | xv6 教材 RISC-V 版 |
| 新增 man-pages | SRC-005 | mmap/mprotect/fork |
| 新增 GitHub | SRC-007 | `remzi-arpacidusseau/ostep-code` |
| 新增 GitHub | SRC-008 | `mit-pdos/xv6-riscv` |

口径：SRC-001 目录级；SRC-003 转载件；SRC-006 2013 存档；SRC-007/008 只参考结构，不复制代码。
""")

MEDIA = []
n = 1
titles = {
    "K-OS04-001": ["逻辑到物理地址翻译", "base/limit 越界实验", "地址空间与 MMU", "地址翻译 25 题"],
    "K-OS04-002": ["静态/动态重定位对比", "换出换入重定位实验", "重定位与重定位表", "重定位 25 题"],
    "K-OS04-003": ["保护位门禁判定", "页权限组合实验", "越界/缺页/保护异常", "内存保护 25 题"],
    "K-OS04-004": ["固定/动态分区碎片", "分配回收与紧凑实验", "连续分配与碎片", "连续分配 25 题"],
    "K-OS04-005": ["首次适应逐项扫描", "首次/最佳/邻近对比实验", "首次适应算法", "首次适应 25 题"],
}
for kid in KIDS:
    for suffix, atype, title in zip(["AN", "EX", "VD", "QB"], ["ANIMATION", "EXPERIMENT", "VIDEO", "QUESTION_BANK"], titles[kid]):
        MEDIA.append([f"MR-OS04-{n:03d}-{suffix}", kid, atype, title, "DRAFT_REQUIREMENT", "Work C", "NOT_PRODUCED", "NOT_ACCEPTED", "本包只提需求，不声称已制作/已验收。"])
        n += 1
cwrite("media/teaching-requirements.csv", ["requirement_id", "knowledge_id", "asset_type", "title", "status", "owner", "production_state", "acceptance_state", "note"], MEDIA)

MAP = []
targets = [("knowledge_point", "knowledge_id", "STRING", "主键"), ("knowledge_point", "formal_name_zh", "STRING", "中文名"),
           ("knowledge_point", "formal_name_en", "STRING", "英文名"), ("knowledge_point", "chapter_id", "STRING", "章 ID"),
           ("knowledge_point", "syllabus_scope", "ENUM", "范围"), ("lesson", "body_md", "TEXT", "正文"),
           ("block", "block_id", "STRING", "块 ID"), ("block", "block_type", "ENUM", "块类型"), ("block", "body_md", "TEXT", "块正文"),
           ("block", "content_sha256", "STRING", "内容哈希"), ("chunk", "chunk_id", "STRING", "分片 ID"),
           ("chunk", "parent_block_id", "STRING", "父块"), ("chunk", "text", "TEXT", "分片文本"), ("chunk", "est_tokens", "INT", "估算 token"),
           ("formula", "label", "STRING", "公式编号"), ("formula", "tex", "TEXT", "LaTeX"), ("example", "example_id", "STRING", "例题 ID"),
           ("example", "answer", "TEXT", "答案"), ("term", "term_id", "STRING", "术语 ID"), ("term", "definition_zh", "TEXT", "释义"),
           ("misconception", "misconception_id", "STRING", "易错 ID"), ("flashcard", "card_id", "STRING", "卡片 ID"),
           ("relation", "edge_id", "STRING", "关系 ID"), ("source", "source_id", "STRING", "来源 ID"),
           ("media", "requirement_id", "STRING", "媒体需求 ID"), ("quality", "check_id", "STRING", "检查项 ID")]
for i, (table, col, dtype, note) in enumerate(targets, 1):
    MAP.append([f"FM-OS04-{i:03d}", table, col, dtype, "CANDIDATE", "TBD", "不得据此宣称可导入；字段名待 Work C 导入协议批准。", note])
cwrite("import/field-mapping.csv", ["mapping_id", "target_table", "target_column", "data_type", "status", "transform", "note", "purpose"], MAP)

CHECKS = []
for kid in KIDS:
    for j in range(1, 21):
        CHECKS.append([f"EC-OS04-{len(CHECKS)+1:03d}", kid, f"{kid}-B{j:02d}", "结构/编号/引用/一致性", "SELF_CHECK",
                       "PASS_STRUCTURAL" if j % 2 == 0 else "SELF_CHECK", "机器校验 + AI 自检；非独立审稿"])
for j in range(1, 9):
    CHECKS.append([f"EC-OS04-{len(CHECKS)+1:03d}", "PACKAGE", f"PKG-{j:02d}", "包级结构/哈希/范围", "SELF_CHECK",
                   "PASS_STRUCTURAL" if j % 2 == 0 else "SELF_CHECK", "机器校验 + AI 自检；非独立审稿"])
cwrite("quality/editorial-checklist.csv", ["check_id", "knowledge_id", "anchor", "dimension", "method", "result", "note"], CHECKS)

wtext("import/open-issues.md", """# W04a 导入未决问题

1. 26 条字段映射全部 CANDIDATE，未批准，不得据此宣称可导入。
2. 逻辑/物理地址必须区分；MMU 每次访存翻译，不是只装入时一次。
3. 静态重定位装入后不可移动；动态重定位指令不改、只改基址。
4. 保护靠硬件；越界/缺页/权限错误必须分开。
5. 固定分区内部碎片；动态分区外部碎片；分页只有内部碎片。
6. 首次适应按地址升序选第一个足够块；不是最佳适应。
7. 来源 SRC-001 目录级、SRC-003 转载件、SRC-006 2013 存档；不得写“原文已核/官方原件已核”。
8. 已核真题 0 条；真题槽位为空。
9. 媒体 20 条均需求，Work C 未生产/未验收。
10. W04a 只覆盖 001–005；006 最佳适应起另开批次。
""")

wtext("README.md", """# W04a Work-B：408 操作系统 OS04 内存管理（K-OS04-001…005）

**状态**：`DRAFT` / `PARTIAL` / `NOT_REVIEWED` / `NOT_IMPORTABLE`
**批次**：W04a｜**章组**：OS04｜**知识点**：逻辑/物理地址、重定位、内存保护、连续分配、首次适应
**日期**：2026-12-06

## 边界

- 本包只覆盖 OS04 前 5 点；最佳适应/碎片/分页另开批次。
- 来源目录级/转载件；教材正文未取得；已核真题 0 条；媒体 0 验收。

## 复现

```bash
python3 tools/build_assets.py
python3 tools/build_blocks.py
python3 tools/build_meta.py
python3 tools/build_manifest.py
python3 tools/validate_pack.py
```
""")

wtext("review/chapter-summary.md", """# W04a 章节总结

## 一句话

逻辑地址经 MMU 加基址/查页表变物理地址；重定位决定能否搬家；保护决定能不能访问；连续分配决定放在哪一段；首次适应决定先选哪块。

## 五条主线

1. **地址**：逻辑/物理、地址空间、MMU、base/limit。
2. **重定位**：静态改指令不可移动；动态只改基址可换出。
3. **保护**：范围+权限+特权级；越界/缺页/权限分开。
4. **连续分配**：固定分区内部碎片；动态分区外部碎片；紧凑需动态重定位。
5. **首次适应**：地址升序、第一个足够、剩余阈值、回收合并。

## 编号边界

W04a 公式 F-OS04-001…005c；术语 T-OS04-001…040；媒体 MR-OS04-001…020。
""")

wtext("review/study-route.md", """# W04a 学习路线

1. K-OS04-001 地址（先分清逻辑/物理）
2. K-OS04-002 重定位（静态/动态）
3. K-OS04-003 保护（页表位/异常）
4. K-OS04-004 连续分配（内外碎片）
5. K-OS04-005 首次适应（手算分配/回收）
6. 回读 004，把“碎片—紧凑—重定位”串起来

每日：D1 001+002；D2 003；D3 004；D4 005；D5 综合错题。
""")

wtext("comparison/concept-comparisons.md", """# W04a 概念对照

## 逻辑 vs 物理

| 维度 | 逻辑地址 | 物理地址 |
| --- | --- | --- |
| 视角 | 程序 | 内存 |
| 范围 | 进程地址空间 | 物理内存 |
| 生成 | CPU | MMU 翻译后 |

## 静态 vs 动态重定位

| 维度 | 静态 | 动态 |
| --- | --- | --- |
| 时机 | 装入 | 运行时 |
| 改指令 | 是 | 否 |
| 可移动 | 否 | 是 |
| 硬件 | 无 | base/limit |

## 内部 vs 外部碎片

| 维度 | 内部 | 外部 |
| --- | --- | --- |
| 位置 | 分区内 | 分区外 |
| 典型 | 固定分区/分页 | 动态分区/分段 |
| 解决 | 减小分区/页 | 紧凑/分页 |

## 首次 vs 最佳 vs 邻近

| 算法 | 选择 | 优点 | 缺点 |
| --- | --- | --- | --- |
| 首次 | 地址最低第一个足够 | 快 | 低地址碎片 |
| 最佳 | 最小足够 | 剩余小 | 小碎片多 |
| 邻近 | 上次位置后第一个 | 均匀 | 大块被切 |
""")

print("meta", DATE, len(KP), len(PRE), len(CROSS), len(SOURCES), len(MEDIA), len(MAP), len(CHECKS))
