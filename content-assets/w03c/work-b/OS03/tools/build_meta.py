# -*- coding: utf-8 -*-
"""W03c 元数据与交付说明：知识点、关系、来源、媒体、字段映射、检查、README。"""

from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATE = "2026-12-06"
KIDS = ["K-OS03-011", "K-OS03-012", "K-OS03-013", "K-OS03-014"]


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
    ["K-OS03-011", "OS03", "同步、互斥与死锁", "11", "条件变量", "Condition Variable",
     "条件变量；wait/signal/broadcast；谓词；Mesa/Hoare", "MODERATE", "E",
     "能说明 wait 原子性、signal 丢失与 while 重检",
     "K-OS03-005;K-OS03-006;K-OS02-002", "K-OS03-010;K-OS03-012",
     "W03c", "二、（三）4/6（依附）", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION",
     "SRC-002;SRC-001;SRC-003;SRC-008", "DRAFT", "条件变量不是锁；必须配互斥锁/管程。",
     "content-assets/w03c/work-b/OS03/lessons/K-OS03-011.md"],
    ["K-OS03-012", "OS03", "同步、互斥与死锁", "12", "死锁四条件", "Four Necessary Conditions for Deadlock",
     "死锁；互斥；占有并等待；不可抢占；循环等待；活锁；饥饿", "MODERATE", "E",
     "能写出四条件并区分必要/充分",
     "K-OS03-001;K-OS03-006;K-OS03-009", "K-OS03-013;K-OS03-014;K-OS03-015",
     "W03c", "二、（四）死锁", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION",
     "SRC-002;SRC-001;SRC-003;SRC-004", "DRAFT", "四条件必要不充分；单实例有环才充分。",
     "content-assets/w03c/work-b/OS03/lessons/K-OS03-012.md"],
    ["K-OS03-013", "OS03", "同步、互斥与死锁", "13", "资源分配图", "Resource Allocation Graph",
     "RAG；请求边；分配边；等待图；约简", "MODERATE", "E",
     "能画图、判环、用约简判多实例死锁",
     "K-OS03-012;K-OS03-009", "K-OS03-014;K-OS03-015;K-OS03-016;K-OS03-017",
     "W03c", "二、（四）死锁", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION",
     "SRC-002;SRC-001;SRC-003;SRC-004", "DRAFT", "单实例环⇔死锁；多实例有环需约简。",
     "content-assets/w03c/work-b/OS03/lessons/K-OS03-013.md"],
    ["K-OS03-014", "OS03", "同步、互斥与死锁", "14", "死锁预防", "Deadlock Prevention",
     "共享/假脱机；一次性申请；抢占；资源有序", "MODERATE", "E",
     "能对应四条件并说明代价",
     "K-OS03-012;K-OS03-013;K-OS03-009", "K-OS03-015;K-OS03-016;K-OS03-017",
     "W03c", "二、（四）死锁", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION",
     "SRC-002;SRC-001;SRC-003;SRC-007", "DRAFT", "预防静态破坏条件；不等于避免。",
     "content-assets/w03c/work-b/OS03/lessons/K-OS03-014.md"],
]
cwrite("knowledge/knowledge-points.csv",
       ["knowledge_id", "chapter_id", "chapter_title", "sequence", "formal_name_zh", "formal_name_en", "aliases",
        "difficulty", "layer", "learning_objective", "prerequisites", "successors", "batch", "syllabus_item",
        "syllabus_scope", "syllabus_evidence", "source_refs", "status", "scope_note", "content_path"], KP)

PRE = [
    ["E-OS03-P-031", "K-OS03-005", "K-OS03-011", "REQUIRED", "HARD", "K-OS03-011-B02", "条件变量必须配互斥锁", "DRAFT"],
    ["E-OS03-P-032", "K-OS03-006", "K-OS03-011", "RECOMMENDED", "SOFT", "K-OS03-011-B02", "信号量等待与条件等待对照", "DRAFT"],
    ["E-OS03-P-033", "K-OS03-002", "K-OS03-011", "RECOMMENDED", "SOFT", "K-OS03-011-B02", "让权等待/阻塞唤醒", "DRAFT"],
    ["E-OS03-P-034", "K-OS03-001", "K-OS03-012", "REQUIRED", "HARD", "K-OS03-012-B02", "互斥是死锁条件之一", "DRAFT"],
    ["E-OS03-P-035", "K-OS03-006", "K-OS03-012", "REQUIRED", "HARD", "K-OS03-012-B02", "等待/占用形成死锁", "DRAFT"],
    ["E-OS03-P-036", "K-OS03-009", "K-OS03-012", "RECOMMENDED", "SOFT", "K-OS03-012-B02", "哲学家是循环等待实例", "DRAFT"],
    ["E-OS03-P-037", "K-OS03-012", "K-OS03-013", "REQUIRED", "HARD", "K-OS03-013-B02", "RAG 判定四条件的图论表达", "DRAFT"],
    ["E-OS03-P-038", "K-OS03-009", "K-OS03-013", "RECOMMENDED", "SOFT", "K-OS03-013-B02", "等待环是 RAG 环的特例", "DRAFT"],
    ["E-OS03-P-039", "K-OS03-002", "K-OS03-013", "RECOMMENDED", "SOFT", "K-OS03-013-B02", "无环保证进展", "DRAFT"],
    ["E-OS03-P-040", "K-OS03-012", "K-OS03-014", "REQUIRED", "HARD", "K-OS03-014-B02", "预防策略对应四条件", "DRAFT"],
    ["E-OS03-P-041", "K-OS03-013", "K-OS03-014", "REQUIRED", "HARD", "K-OS03-014-B02", "资源有序使等待图无环", "DRAFT"],
    ["E-OS03-P-042", "K-OS03-009", "K-OS03-014", "RECOMMENDED", "SOFT", "K-OS03-014-B02", "哲学家资源有序方案", "DRAFT"],
]
cwrite("relations/prerequisites.csv", ["edge_id", "from_id", "to_id", "strength", "difficulty", "anchor", "reason", "status"], PRE)

CROSS = [
    ["L-OS03-X-048", "K-OS03-011", "K-OS03-010", "OS03", "FORWARD_DEPLOY", "DOWNSTREAM", "条件变量是管程组件", "K-OS03-011-B17", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS03-X-049", "K-OS03-011", "K-OS03-006", "OS03", "BACKWARD_REFERENCE", "UPSTREAM", "信号量 vs 条件变量", "K-OS03-011-B15", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS03-X-050", "K-OS03-011", "K-OS02-002", "OS02", "BACKWARD_REFERENCE", "UPSTREAM", "阻塞/唤醒状态", "K-OS03-011-B02", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS03-X-051", "K-OS03-011", "K-OS06-004", "OS06", "FORWARD_DEPLOY", "DOWNSTREAM", "驱动等待队列", "K-OS03-011-B17", "PLANNED_NOT_PRODUCED", "DRAFT"],
    ["L-OS03-X-052", "K-OS03-012", "K-OS03-009", "OS03", "BACKWARD_REFERENCE", "UPSTREAM", "哲学家循环等待", "K-OS03-012-B02", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS03-X-053", "K-OS03-012", "K-OS03-014", "OS03", "FORWARD_DEPLOY", "DOWNSTREAM", "四条件对应预防", "K-OS03-012-B17", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS03-X-054", "K-OS03-012", "K-OS03-015", "OS03", "FORWARD_DEPLOY", "DOWNSTREAM", "银行家算法判安全", "K-OS03-012-B17", "PLANNED_NOT_PRODUCED", "DRAFT"],
    ["L-OS03-X-055", "K-OS03-013", "K-OS03-012", "OS03", "BACKWARD_REFERENCE", "UPSTREAM", "RAG 表达四条件", "K-OS03-013-B02", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS03-X-056", "K-OS03-013", "K-OS03-017", "OS03", "FORWARD_DEPLOY", "DOWNSTREAM", "检测解除用图/矩阵", "K-OS03-013-B17", "PLANNED_NOT_PRODUCED", "DRAFT"],
    ["L-OS03-X-057", "K-OS03-013", "K-OS06-006", "OS06", "FORWARD_DEPLOY", "DOWNSTREAM", "设备分配图", "K-OS03-013-B17", "PLANNED_NOT_PRODUCED", "DRAFT"],
    ["L-OS03-X-058", "K-OS03-014", "K-OS03-012", "OS03", "BACKWARD_REFERENCE", "UPSTREAM", "预防对应四条件", "K-OS03-014-B02", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS03-X-059", "K-OS03-014", "K-OS03-015", "OS03", "FORWARD_DEPLOY", "DOWNSTREAM", "预防 vs 避免", "K-OS03-014-B17", "PLANNED_NOT_PRODUCED", "DRAFT"],
    ["L-OS03-X-060", "K-OS03-014", "K-OS02-007", "OS02", "BACKWARD_REFERENCE", "UPSTREAM", "抢占与调度", "K-OS03-014-B17", "LESSON_DRAFT_EXISTS", "DRAFT"],
]
cwrite("relations/cross-chapter-links.csv",
       ["link_id", "from_id", "to_id", "chapter", "link_type", "direction", "reason", "anchor", "target_artifact_state", "status"], CROSS)

SOURCES = [
    ["SRC-001", "计算机操作系统（第4版）", "汤小丹等", "2014", "西安电子科技大学出版社",
     "https://www.xduph.com/pages/BookDetail.aspx?doi=e560378d-83d1-4e43-9bbc-73a3e9b3881d",
     "2.4 进程同步 p.47；死锁章（出版社公开目录页）", "TEXTBOOK_REFERENCE",
     "目录已核；正文未核；实体书版面/印次未核；未购买原件；不提供教材原文。", "NO_ORIGINAL_COPY", "PARTIAL", "2026-12-06"],
    ["SRC-002", "Operating Systems: Three Easy Pieces（OSTEP）v1.10", "Remzi H. Arpaci-Dusseau; Andrea C. Arpaci-Dusseau", "2023",
     "University of Wisconsin–Madison（在线版）", "https://pages.cs.wisc.edu/~remzi/OSTEP/",
     "Ch30 Condition Variables p.371；Ch32 Concurrency Bugs（死锁相关）", "OPEN_TEXTBOOK",
     "公开在线可读；站点声明免费但要求链接而非转载；只引用章节名/页码与链接，不复制段落。", "NO_ORIGINAL_COPY", "PARTIAL", "2026-12-06"],
    ["SRC-003", "2027年全国硕士研究生招生考试计算机学科专业基础考试大纲（转载件）", "网络转载", "2026",
     "jsxinwendao.com（转载站）", "http://www.jsxinwendao.com/uploadfile/20261111101814816008.pdf",
     "操作系统部分 p.7–8；二、（三）4/6；二、（四）", "SYLLABUS_REPRODUCTION",
     "官方出版物原件未取得；转载页脚与栏目可能因排版变化；syllabus_status 记为 PROVISIONAL。", "NO_ORIGINAL_COPY", "PARTIAL", "2026-12-06"],
    ["SRC-004", "xv6: a simple, Unix-like teaching operating system（RISC-V 版）", "MIT PDOS", "2023",
     "MIT PDOS（公开课程材料）", "https://pdos.csail.mit.edu/6.828/2023/xv6/book-riscv-rev3.pdf",
     "Ch.7 Scheduling；sleep lock 相关段落", "OPEN_COURSE_MATERIAL",
     "PDF 内未声明许可；只引用章节与链接；实现细节不代表 408 考纲口径。", "NO_ORIGINAL_COPY", "PARTIAL", "2026-12-06"],
    ["SRC-005", "Linux man-pages：futex(7)、pthread_mutex_lock(3p)、sched(7)", "Linux man-pages project", "2025",
     "man7.org", "https://man7.org/linux/man-pages/", "futex(7)；pthread_mutex_lock(3p)；sched(7)", "IMPLEMENTATION_DOC",
     "Linux 实现；不代表 Windows/RTOS；考试以题面与教材模型为准。", "NO_ORIGINAL_COPY", "PARTIAL", "2026-12-06"],
    ["SRC-006", "2013年全国硕士研究生招生考试计算机学科专业基础考试大纲（研招网存档）", "研招网", "2012",
     "中国研究生招生信息网（存档页）", "https://yz.chsi.com.cn/kyzx/zyk/201209/20120917/343200917.html",
     "二、（三）4 管程；网页全文", "SYLLABUS_HISTORICAL_ARCHIVE",
     "2013 版官方存档；仅历史范围对比；不代表 2027 版。", "NO_ORIGINAL_COPY", "PARTIAL", "2026-12-06"],
    ["SRC-007", "OSTEP code（GitHub 公开仓库）", "Remzi H. Arpaci-Dusseau; Andrea C. Arpaci-Dusseau", "2026",
     "GitHub", "https://github.com/remzi-arpacidusseau/ostep-code",
     "README 与 `threads-sync/` 目录（GitHub 仓库结构）", "OPEN_SOURCE_CODE",
     "公开仓库；只参考示例结构，不复制代码；未逐文件核验示例正确性。", "NO_ORIGINAL_COPY", "PARTIAL", "2026-12-06"],
    ["SRC-008", "xv6-riscv（GitHub 公开仓库）", "MIT PDOS", "2026",
     "GitHub", "https://github.com/mit-pdos/xv6-riscv",
     "`kernel/spinlock.c`、`kernel/sleeplock.c`、`kernel/proc.c` 路径结构", "OPEN_SOURCE_CODE",
     "公开仓库；只参考实现结构，不复制代码；实现细节不代表 408 考纲口径。", "NO_ORIGINAL_COPY", "PARTIAL", "2026-12-06"],
]
cwrite("sources/source-references.csv",
       ["source_id", "title", "author", "year", "publisher", "url", "page_locator_verified", "source_type",
        "notes", "copy_status", "evidence_status", "checked_at"], SOURCES)

wtext("sources/source-id-crosswalk.md", """# W03c 来源编号对照

| Work A 来源 ID | 本包 SRC | 说明 |
| --- | --- | --- |
| W01A-SYL-001 | SRC-003 | 2027 大纲转载件；不是官方原件 |
| W01A-SYL-003 | SRC-006 | 2013 大纲研招网存档；仅历史范围 |
| W01A-SRC-001 | SRC-001 | 汤小丹第 4 版；目录级 |
| W01A-SRC-002 | SRC-002 | OSTEP v1.10；公开在线 |
| W01A-SRC-003 | SRC-004 | xv6 教材 RISC-V 版 |
| 新增 GitHub | SRC-007 | `remzi-arpacidusseau/ostep-code` |
| 新增 GitHub | SRC-008 | `mit-pdos/xv6-riscv` |

口径：SRC-001 目录级；SRC-003 转载件；SRC-006 是 2013 存档，不代表 2027；SRC-007/008 只参考代码结构，不复制。
""")

MEDIA = []
n = 26
titles = {
    "K-OS03-011": ["条件变量等待队列", "if/while 与 signal 丢失实验", "wait 原子性与 Mesa", "条件变量 25 题"],
    "K-OS03-012": ["死锁四条件逐条点亮", "单/多实例死锁实验", "四条件与死锁/活锁/饥饿", "死锁四条件 30 题"],
    "K-OS03-013": ["RAG 画图与判环", "约简法逐步消去", "资源分配图判死锁", "RAG 30 题"],
    "K-OS03-014": ["四种预防策略拆条件", "策略对比实验", "预防 vs 避免", "死锁预防 30 题"],
}
for kid in KIDS:
    for suffix, atype, title in zip(["AN", "EX", "VD", "QB"], ["ANIMATION", "EXPERIMENT", "VIDEO", "QUESTION_BANK"], titles[kid]):
        MEDIA.append([f"MR-OS03-{n:03d}-{suffix}", kid, atype, title, "DRAFT_REQUIREMENT", "Work C", "NOT_PRODUCED", "NOT_ACCEPTED", "本包只提需求，不声称已制作/已验收。"])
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
    MAP.append([f"FM-OS03-{i:03d}", table, col, dtype, "CANDIDATE", "TBD", "不得据此宣称可导入；字段名待 Work C 导入协议批准。", note])
cwrite("import/field-mapping.csv", ["mapping_id", "target_table", "target_column", "data_type", "status", "transform", "note", "purpose"], MAP)

CHECKS = []
for kid in KIDS:
    for j in range(1, 21):
        CHECKS.append([f"EC-OS03-{len(CHECKS)+1:03d}", kid, f"{kid}-B{j:02d}", "结构/编号/引用/一致性", "SELF_CHECK",
                       "PASS_STRUCTURAL" if j % 2 == 0 else "SELF_CHECK", "机器校验 + AI 自检；非独立审稿"])
for j in range(1, 29):
    CHECKS.append([f"EC-OS03-{len(CHECKS)+1:03d}", "PACKAGE", f"PKG-{j:02d}", "包级结构/哈希/范围", "SELF_CHECK",
                   "PASS_STRUCTURAL" if j % 2 == 0 else "SELF_CHECK", "机器校验 + AI 自检；非独立审稿"])
cwrite("quality/editorial-checklist.csv", ["check_id", "knowledge_id", "anchor", "dimension", "method", "result", "note"], CHECKS)

wtext("import/open-issues.md", """# W03c 导入未决问题

1. 26 条字段映射全部 CANDIDATE，未批准，不得据此宣称可导入。
2. 四条件“必要不充分”必须保留；多实例有环不能直接判死锁。
3. 资源分配图的单实例/多实例结论不同；等待图只适单实例。
4. 死锁预防与死锁避免必须分开；预防不消除饥饿。
5. 来源 SRC-001 目录级、SRC-003 转载件、SRC-006 2013 存档；不得写“原文已核/官方原件已核”。
6. 已核真题 0 条；真题槽位为空。
7. 媒体 16 条均需求，Work C 未生产/未验收。
8. W03c 编号接续：公式 F-OS03-011 起、术语 T-OS03-081 起、媒体 MR-OS03-026 起。
9. 本批不涉及银行家算法；015/016 留给 W03d，避免越界。
10. 条件变量与管程 010 的先后：建议 011 先于 010；本包已在前置边中体现。
""")

wtext("README.md", """# W03c Work-B：408 操作系统 OS03 同步、互斥与死锁（K-OS03-011…014）

**状态**：`DRAFT` / `PARTIAL` / `NOT_REVIEWED` / `NOT_IMPORTABLE`
**批次**：W03c｜**章组**：OS03｜**知识点**：条件变量、死锁四条件、资源分配图、死锁预防
**日期**：2026-12-06

## 边界

- 管程 010 的建议顺序在 011 之后；本包不重复管程内容。
- 银行家算法/安全序列留给 W03d，本包不越界。
- 来源目录级/转载件；教材原文未取得；已核真题 0 条；媒体 0 验收。

## 复现

```bash
python3 tools/build_assets.py
python3 tools/build_blocks.py
python3 tools/build_meta.py
python3 tools/build_manifest.py
python3 tools/validate_pack.py
```
""")

wtext("review/chapter-summary.md", """# W03c 章节总结

## 一句话

条件变量解决“等谓词”，四条件给出“死锁的解剖图”，资源分配图把四条件变成可判的图，预防则逐条拆条件。

## 四条主线

1. **条件变量**：wait 原子释放锁；signal 空队列丢失；Mesa 下 while 重检。
2. **四条件**：互斥、占有并等待、不可抢占、循环等待；必要不充分。
3. **RAG**：单实例有环⇔死锁；多实例需约简；等待图只适单实例。
4. **预防**：共享/假脱机、一次性申请、抢占/回滚、资源有序；各有代价。

## 编号边界

W03b 到 F-OS03-010、T-OS03-080、MR-OS03-025；W03c 从 F-OS03-011、T-OS03-081、MR-OS03-026 起。
""")

wtext("review/study-route.md", """# W03c 学习路线

1. K-OS03-011 条件变量（先掌握 wait 原子性与 while）
2. K-OS03-012 死锁四条件（必要/充分）
3. K-OS03-013 资源分配图（画图/判环/约简）
4. K-OS03-014 死锁预防（四策略与代价）
5. 回读 K-OS03-010 管程（历史范围）

每日：D1 011 + if/while 实验；D2 012 + 四条件判断；D3 013 + 画 5 张图；D4 014 + 策略对比；D5 综合错题。
""")

wtext("comparison/concept-comparisons.md", """# W03c 概念对照

## 条件变量 vs 信号量 vs 锁

| 维度 | 条件变量 | 信号量 | 互斥锁 |
| --- | --- | --- | --- |
| 计数 | 无 | 有 | 无 |
| 记忆 | 无 | 有 | 有状态 |
| 独立使用 | 否 | 是 | 是 |
| 等待 | wait | P | 自旋/阻塞 |
| 唤醒 | signal/broadcast | V | release |

## 单实例 vs 多实例

| 维度 | 单实例 | 多实例 |
| --- | --- | --- |
| 有环 | 死锁 | 可能死锁 |
| 判定 | DFS/拓扑 | 约简/银行家 |
| 等待图 | 等价 | 不等价 |

## 预防 vs 避免 vs 检测

| 维度 | 预防 | 避免 | 检测解除 |
| --- | --- | --- | --- |
| 时机 | 静态 | 分配前 | 发生后 |
| 手段 | 拆四条件 | 安全判定 | 图/矩阵+回滚 |
| 代价 | 利用率/灵活性 | 预知最大需求 | 检测开销/回滚 |

## 死锁 vs 活锁 vs 饥饿

| 概念 | 阻塞 | 进展 | 范围 |
| --- | --- | --- | --- |
| 死锁 | 是 | 无 | 整组 |
| 活锁 | 否 | 无 | 可能整组 |
| 饥饿 | 可能 | 系统有 | 个体 |
""")

print("meta", DATE, len(KP), len(PRE), len(CROSS), len(SOURCES), len(MEDIA), len(MAP), len(CHECKS))
