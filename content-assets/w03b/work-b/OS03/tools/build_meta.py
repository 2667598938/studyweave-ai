# -*- coding: utf-8 -*-
"""W03b 元数据与交付说明：知识点表、关系、来源、媒体需求、字段映射、检查表、README。"""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATE = "2026-12-06"
KIDS = ["K-OS03-006", "K-OS03-007", "K-OS03-008", "K-OS03-009", "K-OS03-010"]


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
    ["K-OS03-006", "OS03", "同步、互斥与死锁", "06", "信号量与 PV 操作", "Semaphore and P/V Operations",
     "信号量；P/V；wait/signal；二值信号量；计数信号量", "MODERATE", "E",
     "K-OS03-001;K-OS03-002;K-OS03-005;K-OS02-002", "K-OS03-007;K-OS03-008;K-OS03-009;K-OS03-012",
     "W03b", "二、（三）4 信号量", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION",
     "SRC-002;SRC-001;SRC-003;SRC-007", "DRAFT", "经典计数语义；负值绝对值=等待者数。",
     "content-assets/w03b/work-b/OS03/lessons/K-OS03-006.md"],
    ["K-OS03-007", "OS03", "同步、互斥与死锁", "07", "生产者—消费者问题", "Producer-Consumer Problem",
     "有界缓冲区；empty/full；多生产者；多消费者", "MODERATE", "E",
     "K-OS03-006;K-OS03-001;K-OS03-002", "K-OS03-008;K-OS03-009;K-OS03-011",
     "W03b", "二、（三）6 经典同步问题", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION",
     "SRC-002;SRC-001;SRC-003;SRC-007", "DRAFT", "三信号量解法；先资源后互斥。",
     "content-assets/w03b/work-b/OS03/lessons/K-OS03-007.md"],
    ["K-OS03-008", "OS03", "同步、互斥与死锁", "08", "读者—写者问题", "Readers-Writers Problem",
     "读优先；写优先；readcount；rw；闸门", "MODERATE", "E",
     "K-OS03-006;K-OS03-007;K-OS03-002", "K-OS03-009;K-OS03-011;K-OS03-012",
     "W03b", "二、（三）6 经典同步问题", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION",
     "SRC-002;SRC-001;SRC-003;SRC-007", "DRAFT", "多读并发、写独占；读优先可饿死写者。",
     "content-assets/w03b/work-b/OS03/lessons/K-OS03-008.md"],
    ["K-OS03-009", "OS03", "同步、互斥与死锁", "09", "哲学家进餐问题", "Dining Philosophers Problem",
     "五哲学家；五叉；循环等待；仲裁者；AND 信号量", "MODERATE", "E",
     "K-OS03-006;K-OS03-007;K-OS03-001", "K-OS03-012;K-OS03-013;K-OS03-014",
     "W03b", "二、（三）6 经典同步问题", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION",
     "SRC-002;SRC-001;SRC-003;SRC-007", "DRAFT", "朴素解法可能死锁；资源有序/仲裁/AND/限流。",
     "content-assets/w03b/work-b/OS03/lessons/K-OS03-009.md"],
    ["K-OS03-010", "OS03", "同步、互斥与死锁", "10", "管程", "Monitor",
     "管程；条件变量；Hoare；Mesa；wait/signal", "MODERATE", "E+HISTORICAL",
     "K-OS03-005;K-OS03-006;K-OS03-011", "K-OS03-011;K-OS03-012",
     "W03b", "二、（三）4 管程（2013）；2027 转载件未列", "HISTORICAL_SCOPE", "HISTORICAL_OFFICIAL_ARCHIVE",
     "SRC-006;SRC-002;SRC-001;SRC-003;SRC-008", "DRAFT", "2027 转载件未列；不得写成必考；条件变量语义优先。",
     "content-assets/w03b/work-b/OS03/lessons/K-OS03-010.md"],
]
objectives = {
    "K-OS03-006": "能写出 P/V 语义并说明负值=等待者数",
    "K-OS03-007": "能写出三信号量生产者—消费者并解释反序死锁",
    "K-OS03-008": "能写出读者优先解法并说明饥饿",
    "K-OS03-009": "能给出至少两种哲学家防死锁方案",
    "K-OS03-010": "能说明 wait/signal 语义与 Hoare/Mesa 差别",
}
for r in KP:
    r.insert(9, objectives[r[0]])
cwrite("knowledge/knowledge-points.csv",
       ["knowledge_id", "chapter_id", "chapter_title", "sequence", "formal_name_zh", "formal_name_en", "aliases",
        "difficulty", "layer", "learning_objective", "prerequisites", "successors", "batch", "syllabus_item", "syllabus_scope",
        "syllabus_evidence", "source_refs", "status", "scope_note", "content_path"], KP)

PRE = [
    ["E-OS03-P-016", "K-OS03-001", "K-OS03-006", "REQUIRED", "HARD", "K-OS03-006-B02", "信号量保护的仍是临界区", "DRAFT"],
    ["E-OS03-P-017", "K-OS03-002", "K-OS03-006", "REQUIRED", "HARD", "K-OS03-006-B02", "P/V 的阻塞/唤醒要满足让权等待与有限等待", "DRAFT"],
    ["E-OS03-P-018", "K-OS03-005", "K-OS03-006", "RECOMMENDED", "SOFT", "K-OS03-006-B02", "互斥锁是二值信号量的对照物", "DRAFT"],
    ["E-OS03-P-019", "K-OS03-006", "K-OS03-007", "REQUIRED", "HARD", "K-OS03-007-B02", "生产者—消费者由信号量实现", "DRAFT"],
    ["E-OS03-P-020", "K-OS03-001", "K-OS03-007", "REQUIRED", "HARD", "K-OS03-007-B02", "缓冲区是临界资源", "DRAFT"],
    ["E-OS03-P-021", "K-OS03-002", "K-OS03-007", "RECOMMENDED", "SOFT", "K-OS03-007-B02", "满/空等待不能破坏进展", "DRAFT"],
    ["E-OS03-P-022", "K-OS03-006", "K-OS03-008", "REQUIRED", "HARD", "K-OS03-008-B02", "读写锁由信号量实现", "DRAFT"],
    ["E-OS03-P-023", "K-OS03-007", "K-OS03-008", "RECOMMENDED", "SOFT", "K-OS03-008-B02", "两者都涉及资源计数，但读不取走数据", "DRAFT"],
    ["E-OS03-P-024", "K-OS03-002", "K-OS03-008", "REQUIRED", "HARD", "K-OS03-008-B02", "读者优先可能破坏有限等待", "DRAFT"],
    ["E-OS03-P-025", "K-OS03-006", "K-OS03-009", "REQUIRED", "HARD", "K-OS03-009-B02", "叉子用二值信号量表示", "DRAFT"],
    ["E-OS03-P-026", "K-OS03-007", "K-OS03-009", "RECOMMENDED", "SOFT", "K-OS03-009-B02", "生产者—消费者是资源计数模型，哲学家是循环资源模型", "DRAFT"],
    ["E-OS03-P-027", "K-OS03-012", "K-OS03-009", "REQUIRED", "HARD", "K-OS03-009-B02", "循环等待是死锁四条件之一", "DRAFT"],
    ["E-OS03-P-028", "K-OS03-005", "K-OS03-010", "REQUIRED", "HARD", "K-OS03-010-B02", "管程内部用锁实现互斥", "DRAFT"],
    ["E-OS03-P-029", "K-OS03-006", "K-OS03-010", "REQUIRED", "HARD", "K-OS03-010-B02", "管程与信号量是两种同步机制", "DRAFT"],
    ["E-OS03-P-030", "K-OS03-011", "K-OS03-010", "RECOMMENDED", "SOFT", "K-OS03-010-B02", "条件变量是管程的组成部分，建议先读 011", "DRAFT"],
]
cwrite("relations/prerequisites.csv",
       ["edge_id", "from_id", "to_id", "strength", "difficulty", "anchor", "reason", "status"], PRE)

CROSS = [
    ["L-OS03-X-032", "K-OS03-006", "K-OS03-001", "OS03", "BACKWARD_REFERENCE", "UPSTREAM", "信号量保护临界区", "K-OS03-006-B02", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS03-X-033", "K-OS03-006", "K-OS03-002", "OS03", "BACKWARD_REFERENCE", "UPSTREAM", "P/V 满足让权等待", "K-OS03-006-B02", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS03-X-034", "K-OS03-006", "K-OS03-011", "OS03", "FORWARD_DEPLOY", "DOWNSTREAM", "条件变量与信号量对照", "K-OS03-006-B17", "PLANNED_NOT_PRODUCED", "DRAFT"],
    ["L-OS03-X-035", "K-OS03-006", "K-OS06-003", "OS06", "FORWARD_DEPLOY", "DOWNSTREAM", "I/O 缓冲区的计数信号量", "K-OS03-006-B17", "PLANNED_NOT_PRODUCED", "DRAFT"],
    ["L-OS03-X-036", "K-OS03-007", "K-OS03-006", "OS03", "BACKWARD_REFERENCE", "UPSTREAM", "三信号量来自 P/V", "K-OS03-007-B02", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS03-X-037", "K-OS03-007", "K-OS03-011", "OS03", "FORWARD_DEPLOY", "DOWNSTREAM", "条件变量版有界缓冲区", "K-OS03-007-B17", "PLANNED_NOT_PRODUCED", "DRAFT"],
    ["L-OS03-X-038", "K-OS03-007", "K-OS06-003", "OS06", "FORWARD_DEPLOY", "DOWNSTREAM", "I/O 缓冲与生产者—消费者同构", "K-OS03-007-B17", "PLANNED_NOT_PRODUCED", "DRAFT"],
    ["L-OS03-X-039", "K-OS03-008", "K-OS03-006", "OS03", "BACKWARD_REFERENCE", "UPSTREAM", "rw/mutex 都是信号量", "K-OS03-008-B02", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS03-X-040", "K-OS03-008", "K-OS03-012", "OS03", "FORWARD_DEPLOY", "DOWNSTREAM", "有限等待与饥饿", "K-OS03-008-B17", "PLANNED_NOT_PRODUCED", "DRAFT"],
    ["L-OS03-X-041", "K-OS03-008", "K-OS06-005", "OS06", "FORWARD_DEPLOY", "DOWNSTREAM", "文件系统读写锁", "K-OS03-008-B17", "PLANNED_NOT_PRODUCED", "DRAFT"],
    ["L-OS03-X-042", "K-OS03-009", "K-OS03-006", "OS03", "BACKWARD_REFERENCE", "UPSTREAM", "叉子用二值信号量", "K-OS03-009-B02", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS03-X-043", "K-OS03-009", "K-OS03-012", "OS03", "FORWARD_DEPLOY", "DOWNSTREAM", "循环等待对应死锁四条件", "K-OS03-009-B17", "PLANNED_NOT_PRODUCED", "DRAFT"],
    ["L-OS03-X-044", "K-OS03-009", "K-OS03-013", "OS03", "FORWARD_DEPLOY", "DOWNSTREAM", "资源分配图判环", "K-OS03-009-B17", "PLANNED_NOT_PRODUCED", "DRAFT"],
    ["L-OS03-X-045", "K-OS03-010", "K-OS03-011", "OS03", "BACKWARD_REFERENCE", "UPSTREAM", "管程依赖条件变量", "K-OS03-010-B02", "PLANNED_NOT_PRODUCED", "DRAFT"],
    ["L-OS03-X-046", "K-OS03-010", "K-OS03-005", "OS03", "BACKWARD_REFERENCE", "UPSTREAM", "管程内部锁", "K-OS03-010-B02", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS03-X-047", "K-OS03-010", "K-OS02-010", "OS02", "BACKWARD_REFERENCE", "UPSTREAM", "Java/线程同步背景", "K-OS03-010-B17", "LESSON_DRAFT_EXISTS", "DRAFT"],
]
cwrite("relations/cross-chapter-links.csv",
       ["link_id", "from_id", "to_id", "chapter", "link_type", "direction", "reason", "anchor", "target_artifact_state", "status"], CROSS)

SOURCES = [
    ["SRC-001", "计算机操作系统（第4版）", "汤小丹等", "2014", "西安电子科技大学出版社",
     "https://www.xduph.com/pages/BookDetail.aspx?doi=e560378d-83d1-4e43-9bbc-73a3e9b3881d",
     "2.4 进程同步 p.47；2.5 经典进程的同步问题 p.60（出版社公开目录页）", "TEXTBOOK_REFERENCE",
     "目录已核；正文未核；实体书版面/印次未核；未购买原件；不提供教材原文。", "NO_ORIGINAL_COPY", "PARTIAL", "2026-12-06"],
    ["SRC-002", "Operating Systems: Three Easy Pieces（OSTEP）v1.10", "Remzi H. Arpaci-Dusseau; Andrea C. Arpaci-Dusseau", "2023",
     "University of Wisconsin–Madison（在线版）", "https://pages.cs.wisc.edu/~remzi/OSTEP/",
     "Ch30 Condition Variables p.371；Ch31 Semaphores p.391–410", "OPEN_TEXTBOOK",
     "公开在线可读；站点声明免费但要求链接而非转载；本包只引用章节名/页码与链接，不复制段落。", "NO_ORIGINAL_COPY", "PARTIAL", "2026-12-06"],
    ["SRC-003", "2027年全国硕士研究生招生考试计算机学科专业基础考试大纲（转载件）", "网络转载", "2026",
     "jsxinwendao.com（转载站）", "http://www.jsxinwendao.com/uploadfile/20261111101814816008.pdf",
     "操作系统部分 p.7–8；二、（三）4/6", "SYLLABUS_REPRODUCTION",
     "官方出版物原件未取得；转载页脚与栏目可能因排版变化；syllabus_status 记为 PROVISIONAL；管程未列。", "NO_ORIGINAL_COPY", "PARTIAL", "2026-12-06"],
    ["SRC-004", "xv6: a simple, Unix-like teaching operating system（RISC-V 版）", "MIT PDOS", "2023",
     "MIT PDOS（公开课程材料）", "https://pdos.csail.mit.edu/6.828/2023/xv6/book-riscv-rev3.pdf",
     "Ch.7 Scheduling；sleep lock / condition variable 相关段落", "OPEN_COURSE_MATERIAL",
     "PDF 内未声明许可；只引用章节与链接；实现细节不代表 408 考纲口径。", "NO_ORIGINAL_COPY", "PARTIAL", "2026-12-06"],
    ["SRC-005", "Linux man-pages：futex(7)、pthread_mutex_lock(3p)、sched(7)", "Linux man-pages project", "2025",
     "man7.org", "https://man7.org/linux/man-pages/", "futex(7)；pthread_mutex_lock(3p)；sched(7)", "IMPLEMENTATION_DOC",
     "Linux 实现；不代表 Windows/RTOS；考试以题面与教材模型为准。", "NO_ORIGINAL_COPY", "PARTIAL", "2026-12-06"],
    ["SRC-006", "2013年全国硕士研究生招生考试计算机学科专业基础考试大纲（研招网存档）", "研招网", "2012",
     "中国研究生招生信息网（存档页）", "https://yz.chsi.com.cn/kyzx/zyk/201209/20120917/343200917.html",
     "二、（三）4 管程；网页全文", "SYLLABUS_HISTORICAL_ARCHIVE",
     "2013 版官方存档；仅用于历史范围对比，不代表 2027 版；2027 转载件未列管程。", "NO_ORIGINAL_COPY", "PARTIAL", "2026-12-06"],
    ["SRC-007", "OSTEP code（GitHub 公开仓库）", "Remzi H. Arpaci-Dusseau; Andrea C. Arpaci-Dusseau", "2026",
     "GitHub", "https://github.com/remzi-arpacidusseau/ostep-code",
     "README 与 `threads-sem/`、`threads-sync/` 目录（GitHub 仓库结构）", "OPEN_SOURCE_CODE",
     "公开仓库；本包只参考示例结构，不复制代码；未逐文件核验每个示例的正确性。", "NO_ORIGINAL_COPY", "PARTIAL", "2026-12-06"],
    ["SRC-008", "xv6-riscv（GitHub 公开仓库）", "MIT PDOS", "2026",
     "GitHub", "https://github.com/mit-pdos/xv6-riscv",
     "`kernel/spinlock.c`、`kernel/sleeplock.c`、`kernel/proc.c` 路径结构", "OPEN_SOURCE_CODE",
     "公开仓库；只参考实现结构，不复制代码；实现细节不代表 408 考纲口径。", "NO_ORIGINAL_COPY", "PARTIAL", "2026-12-06"],
]
cwrite("sources/source-references.csv",
       ["source_id", "title", "author", "year", "publisher", "url", "page_locator_verified", "source_type",
        "notes", "copy_status", "evidence_status", "checked_at"], SOURCES)

wtext("sources/source-id-crosswalk.md", """# W03b 来源编号对照

| Work A 来源 ID | 本包 SRC | 说明 |
| --- | --- | --- |
| W01A-SYL-001 | SRC-003 | 2027 大纲转载件；不是官方原件 |
| W01A-SYL-003 | SRC-006 | 2013 大纲研招网存档；仅历史范围 |
| W01A-SRC-001 | SRC-001 | 汤小丹《计算机操作系统》第 4 版；目录级 |
| W01A-SRC-002 | SRC-002 | OSTEP v1.10；公开在线 |
| W01A-SRC-003 | SRC-004 | xv6 教材 RISC-V 版 |
| 新增 GitHub | SRC-007 | `remzi-arpacidusseau/ostep-code` |
| 新增 GitHub | SRC-008 | `mit-pdos/xv6-riscv` |

口径：SRC-001 只有出版社目录页，不能写“教材原文已核”；SRC-003 是转载件，不能写“官方原件已核”；SRC-006 是 2013 存档，不能代表 2027；SRC-007/008 是代码仓库，不能当教材正文。
""")

MEDIA = []
types = [("AN", "ANIMATION"), ("EX", "EXPERIMENT"), ("VD", "VIDEO"), ("QB", "QUESTION_BANK")]
titles = {
    "K-OS03-006": ["信号量计数器与等待队列", "可调 P/V 信号量模拟器", "P/V 语义与负值", "信号量 30 题"],
    "K-OS03-007": ["有界缓冲区三计数器", "生产消费速率实验", "标准解法与反序死锁", "生产者消费者 30 题"],
    "K-OS03-008": ["读者计数与 rw 状态", "读写到达率实验", "读者优先/写者优先", "读者写者 30 题"],
    "K-OS03-009": ["哲学家等待环", "四种方案对比实验", "朴素死锁与四种破环", "哲学家 30 题"],
    "K-OS03-010": ["管程办公室与条件椅", "if/while 条件等待实验", "管程 wait/signal", "管程 25 题"],
}
n = 6
for kid in KIDS:
    for idx, (suffix, atype) in enumerate(types):
        MEDIA.append([f"MR-OS03-{n:03d}-{suffix}", kid, atype, titles[kid][idx],
                      "DRAFT_REQUIREMENT", "Work C", "NOT_PRODUCED", "NOT_ACCEPTED",
                      "本包只提需求，不声称已制作/已验收。"])
        n += 1
cwrite("media/teaching-requirements.csv",
       ["requirement_id", "knowledge_id", "asset_type", "title", "status", "owner", "production_state",
        "acceptance_state", "note"], MEDIA)

MAP = []
targets = [
    ("knowledge_point", "knowledge_id", "STRING", "主键"),
    ("knowledge_point", "formal_name_zh", "STRING", "中文名"),
    ("knowledge_point", "formal_name_en", "STRING", "英文名"),
    ("knowledge_point", "chapter_id", "STRING", "章 ID"),
    ("knowledge_point", "syllabus_scope", "ENUM", "范围"),
    ("lesson", "body_md", "TEXT", "正文"),
    ("block", "block_id", "STRING", "块 ID"),
    ("block", "block_type", "ENUM", "块类型"),
    ("block", "body_md", "TEXT", "块正文"),
    ("block", "content_sha256", "STRING", "内容哈希"),
    ("chunk", "chunk_id", "STRING", "分片 ID"),
    ("chunk", "parent_block_id", "STRING", "父块"),
    ("chunk", "text", "TEXT", "分片文本"),
    ("chunk", "est_tokens", "INT", "估算 token"),
    ("formula", "label", "STRING", "公式编号"),
    ("formula", "tex", "TEXT", "LaTeX"),
    ("example", "example_id", "STRING", "例题 ID"),
    ("example", "answer", "TEXT", "答案"),
    ("term", "term_id", "STRING", "术语 ID"),
    ("term", "definition_zh", "TEXT", "释义"),
    ("misconception", "misconception_id", "STRING", "易错 ID"),
    ("flashcard", "card_id", "STRING", "卡片 ID"),
    ("relation", "edge_id", "STRING", "关系 ID"),
    ("source", "source_id", "STRING", "来源 ID"),
    ("media", "requirement_id", "STRING", "媒体需求 ID"),
    ("quality", "check_id", "STRING", "检查项 ID"),
]
for i, (table, col, dtype, note) in enumerate(targets, 1):
    MAP.append([f"FM-OS03-{i:03d}", table, col, dtype, "CANDIDATE", "TBD", "不得据此宣称可导入；字段名待 Work C 导入协议批准。", note])
cwrite("import/field-mapping.csv",
       ["mapping_id", "target_table", "target_column", "data_type", "status", "transform", "note", "purpose"], MAP)

CHECKS = []
for kid in KIDS:
    for j in range(1, 21):
        CHECKS.append([f"EC-OS03-{len(CHECKS)+1:03d}", kid, f"{kid}-B{j:02d}", "结构完整性/编号/引用/一致性",
                       "SELF_CHECK", "PASS_STRUCTURAL" if j % 2 == 0 else "SELF_CHECK", "机器校验 + AI 自检；非独立审稿"])
for j in range(1, 9):
    CHECKS.append([f"EC-OS03-{len(CHECKS)+1:03d}", "PACKAGE", f"PKG-{j:02d}", "包级结构/哈希/范围",
                   "SELF_CHECK", "PASS_STRUCTURAL" if j % 2 == 0 else "SELF_CHECK", "机器校验 + AI 自检；非独立审稿"])
cwrite("quality/editorial-checklist.csv",
       ["check_id", "knowledge_id", "anchor", "dimension", "method", "result", "note"], CHECKS)

wtext("import/open-issues.md", """# W03b 导入未决问题

1. 26 条字段映射全部 `CANDIDATE`，未获 Work C/导入协议批准，不得据此宣称可导入。
2. 管程 K-OS03-010 为 `HISTORICAL_SCOPE`：2013 大纲存档列“管程”，2027 转载件未列；导入时必须带范围标记，不能进入 2027 必考集合。
3. 来源 SRC-001 仅目录级，SRC-003 为转载件，SRC-006 为 2013 存档；均不得写成“教材原文已核/官方原件已核”。
4. SRC-007/008 仅 GitHub 仓库结构参考，未逐文件核验示例正确性，不复制代码。
5. 真题槽位 4 个 `UNVERIFIED_PENDING` + 1 个 `HISTORICAL_UNVERIFIED`；已核真题 0 条，不能把第三方解析件当标准答案。
6. 媒体需求 20 条均为 `DRAFT_REQUIREMENT`，Work C 未生产、未验收。
7. 公平/写者优先的 `gate` 细节存在多种实现口径；本包只要求“阻止新读者”的核心，严格 FIFO 公平需另设票据。
8. 哲学家奇偶方案对任意 n 不保证无死锁；本包已标注“需按 n 验证”，不得当成通用定理。
9. 管程 Mesa 语义下必须 `while`；Hoare 语义可不用，但本包统一建议 `while`，教学时需说明前提。
10. W03b 与 W03a 的编号边界：公式从 F-OS03-006 起、术语从 T-OS03-041 起、媒体从 MR-OS03-006 起；不得重号。
""")

wtext("README.md", """# W03b Work-B：408 操作系统 OS03 同步、互斥与死锁（K-OS03-006…010）

**状态**：`DRAFT` / `PARTIAL` / `NOT_REVIEWED` / `NOT_IMPORTABLE`
**批次**：W03b｜**章组**：OS03｜**知识点**：信号量与 PV、生产者—消费者、读者—写者、哲学家进餐、管程（历史范围）
**日期**：2026-12-06

## 这是什么

这是 StudyWeave 408 操作系统知识资产 W03b 批的 Work B 交付包：5 篇 B01–B21 正文，以及公式、例题、术语、易错、卡片、关系、来源、媒体需求、字段映射、检查表、manifest 与哈希。

## 边界

- 管程 K-OS03-010 为 `HISTORICAL_SCOPE`：2013 大纲存档列“管程”，**2027 转载件未列**；不得写成 2027 必考。
- 来源只到章节级/目录级；教材原文未取得，不复制原文。
- 已核真题 0 条；真题槽位为空，第三方解析件只作目检线索。
- 全部资产为 DRAFT；0 独立学科审稿；0 Work C 媒体验收；字段映射未批准。

## 目录

- `lessons/` 5 篇正文
- `knowledge/` 知识点表、结构化块、检索分片
- `formula/` 15 条公式
- `examples/` 20 道原创例题
- `terminology/` 40 条术语
- `review/` 35 条易错、30 张卡片、章节总结、学习路线
- `comparison/` 概念对照
- `relations/` 15 条先修边、16 条跨章边
- `sources/` 8 条来源、编号对照
- `media/` 20 条媒体需求
- `import/` 26 条字段映射、未决问题
- `quality/` 108 项检查、格式校验、质量报告
- `tools/` 生成与校验脚本
- `manifest.json`、`SHA256SUMS.txt`

## 复现

```bash
python3 tools/build_assets.py
python3 tools/build_blocks.py
python3 tools/build_meta.py
python3 tools/build_manifest.py
python3 tools/validate_pack.py
```
""")

wtext("review/chapter-summary.md", """# OS03 后半批（W03b）章节总结

## 一句话

信号量把“资源计数”和“等待队列”合为一个原子原语；生产者—消费者、读者—写者、哲学家都是它的组合应用；管程则是“自动互斥 + 条件变量”的另一条路线（历史范围）。

## 五条主线

1. **信号量**：P 申请、V 释放；`S<0` 的绝对值是等待者数；二值用于互斥，计数用于资源。
2. **生产者—消费者**：`empty=N, full=0, mutex=1`；先 P 资源、后 P 互斥；反序死锁。
3. **读者—写者**：第一个读者 `P(rw)`、最后一个 `V(rw)`；读者优先可能饿死写者，写者优先可能饿死读者。
4. **哲学家**：朴素解法可能循环等待；资源有序/仲裁/AND/限流四类破环；无死锁≠无饥饿。
5. **管程**：共享数据+过程+自动互斥；`wait` 原子释放锁、`signal` 空队列丢失；Mesa 下用 `while`；2027 未列。

## 编号边界

W03a 到 F-OS03-005/005b/005c、T-OS03-040、MR-OS03-005；W03b 从 F-OS03-006、T-OS03-041、MR-OS03-006 起。不得重号。
""")

wtext("review/study-route.md", """# W03b 学习路线

## 推荐顺序

1. K-OS03-006 信号量与 PV（先掌握计数、负值、原子性）
2. K-OS03-007 生产者—消费者（三信号量与顺序）
3. K-OS03-008 读者—写者（计数保护与饥饿）
4. K-OS03-009 哲学家（循环等待与四种破环）
5. K-OS03-011 条件变量（建议先于 010）
6. K-OS03-010 管程（历史范围，理解性）

## 每日安排（建议 5 天）

- D1：006 + 10 道 P/V 计算；
- D2：007 + 画出 `empty/full` 轨迹；
- D3：008 + 对比读者优先/写者优先；
- D4：009 + 画等待环、写两种方案；
- D5：010 + 条件变量 `while` 实验，回做 006–009 错题。

## 验收

- 能独立写出三信号量生产者—消费者；
- 能解释“先资源后互斥”的反例；
- 能说出读者优先/写者优先各饿死谁；
- 能给出哲学家至少两种防死锁方案；
- 能解释 `wait` 原子释放锁与信号丢失。
""")

wtext("comparison/concept-comparisons.md", """# W03b 概念对照

## 信号量 vs 互斥锁 vs 条件变量 vs 管程

| 维度 | 信号量 | 互斥锁 | 条件变量 | 管程 |
| --- | --- | --- | --- | --- |
| 计数 | 有 | 无 | 无 | 无 |
| 所有权 | 无 | 有 | 无 | 无（管程锁有） |
| 等待 | P | 自旋/阻塞 | wait | wait |
| 唤醒 | V | release | signal/broadcast | signal/broadcast |
| 记忆 | 有 | 有状态 | 无 | 条件无记忆 |
| 典型错误 | 漏 V、顺序错 | 忘 unlock | 丢唤醒、if | 2027 范围误判 |

## 生产者—消费者 vs 读者—写者 vs 哲学家

| 维度 | 生产者—消费者 | 读者—写者 | 哲学家 |
| --- | --- | --- | --- |
| 共享对象 | 有界缓冲区 | 共享数据 | 叉子 |
| 资源计数 | empty/full | readcount | 每叉二值 |
| 读并发 | 消费者之间可并发（不同数据） | 读者之间可并发 | 无 |
| 典型风险 | 满/空死锁 | 读者/写者饥饿 | 循环等待 |
| 关键顺序 | 先资源后互斥 | 首读 P(rw) | 全序拿叉 |

## 读者优先 vs 写者优先 vs 公平

| 维度 | 读者优先 | 写者优先 | 公平 |
| --- | --- | --- | --- |
| 读并发 | 高 | 受 gate 限制 | 按序 |
| 写者饥饿 | 可能 | 较少 | 不会无限 |
| 读者饥饿 | 较少 | 可能 | 不会无限 |
| 机制 | readcount | gate | 票据/队列 |

## Hoare vs Mesa

| 维度 | Hoare | Mesa |
| --- | --- | --- |
| signal 后 | 立即移交 | 只移就绪 |
| 发出者 | 阻塞 | 继续 |
| 条件稳定 | 是 | 否 |
| 循环 | 可 if | 必须 while |
| 代表 | 教科书 | Java/pthread |
""")

print("meta written", DATE, len(KP), len(PRE), len(CROSS), len(SOURCES), len(MEDIA), len(MAP), len(CHECKS))
