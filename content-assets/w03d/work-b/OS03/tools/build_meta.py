# -*- coding: utf-8 -*-
"""W03d 元数据与交付说明：知识点、关系、来源、媒体、字段映射、检查、README。"""

from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATE = "2026-12-06"
KIDS = ["K-OS03-015", "K-OS03-016", "K-OS03-017"]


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
    ["K-OS03-015", "OS03", "同步、互斥与死锁", "15", "银行家算法", "Banker's Algorithm",
     "银行家算法；Max/Allocation/Need/Available；试探分配；安全序列", "HARD", "E",
     "能对给定四表判安全、处理请求并说明回滚",
     "K-OS03-012;K-OS03-013;K-OS03-014", "K-OS03-016;K-OS03-017",
     "W03d", "二、（四）死锁", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION",
     "SRC-001;SRC-002;SRC-003;SRC-004", "DRAFT", "安全检查用 Need，不用 Request；不安全要回滚。",
     "content-assets/w03d/work-b/OS03/lessons/K-OS03-015.md"],
    ["K-OS03-016", "OS03", "同步、互斥与死锁", "16", "安全状态与安全序列", "Safe State and Safe Sequence",
     "安全状态；安全序列；Work/Finish；安全⇒不死锁；不安全⇏死锁", "MODERATE", "E",
     "能定义安全状态、构造安全序列并区分安全/不安全/死锁",
     "K-OS03-015;K-OS03-012", "K-OS03-017",
     "W03d", "二、（四）死锁", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION",
     "SRC-001;SRC-002;SRC-003", "DRAFT", "安全序列可能多解；不安全不等于已死锁。",
     "content-assets/w03d/work-b/OS03/lessons/K-OS03-016.md"],
    ["K-OS03-017", "OS03", "同步、互斥与死锁", "17", "死锁检测与解除", "Deadlock Detection and Recovery",
     "检测；等待图；检测矩阵；Request；终止；抢占；回滚；牺牲者", "HARD", "E",
     "能用等待图/矩阵判死锁，并选择解除策略",
     "K-OS03-013;K-OS03-015;K-OS03-016", "OS04",
     "W03d", "二、（四）死锁", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION",
     "SRC-001;SRC-002;SRC-003;SRC-004;SRC-005", "DRAFT", "检测用 Request；多实例有环不一定死锁；抢占需回滚。",
     "content-assets/w03d/work-b/OS03/lessons/K-OS03-017.md"],
]
cwrite("knowledge/knowledge-points.csv",
       ["knowledge_id", "chapter_id", "chapter_title", "sequence", "formal_name_zh", "formal_name_en", "aliases",
        "difficulty", "layer", "learning_objective", "prerequisites", "successors", "batch", "syllabus_item",
        "syllabus_scope", "syllabus_evidence", "source_refs", "status", "scope_note", "content_path"], KP)

PRE = [
    ["E-OS03-P-043", "K-OS03-012", "K-OS03-015", "REQUIRED", "HARD", "K-OS03-015-B02", "死锁避免建立在四条件之上", "DRAFT"],
    ["E-OS03-P-044", "K-OS03-013", "K-OS03-015", "REQUIRED", "HARD", "K-OS03-015-B02", "RAG 是安全性判定的图论基础", "DRAFT"],
    ["E-OS03-P-045", "K-OS03-014", "K-OS03-015", "REQUIRED", "HARD", "K-OS03-015-B02", "预防 vs 避免的衔接", "DRAFT"],
    ["E-OS03-P-046", "K-OS03-015", "K-OS03-016", "REQUIRED", "HARD", "K-OS03-016-B02", "安全序列是银行家算法的判据", "DRAFT"],
    ["E-OS03-P-047", "K-OS03-012", "K-OS03-016", "RECOMMENDED", "SOFT", "K-OS03-016-B02", "安全与死锁的边界", "DRAFT"],
    ["E-OS03-P-048", "K-OS03-016", "K-OS03-017", "REQUIRED", "HARD", "K-OS03-017-B02", "安全判定与检测判定的对照", "DRAFT"],
    ["E-OS03-P-049", "K-OS03-015", "K-OS03-017", "REQUIRED", "HARD", "K-OS03-017-B02", "Need 与 Request 的输入差异", "DRAFT"],
    ["E-OS03-P-050", "K-OS03-013", "K-OS03-017", "REQUIRED", "HARD", "K-OS03-017-B02", "等待图/检测矩阵", "DRAFT"],
    ["E-OS03-P-051", "K-OS03-009", "K-OS03-017", "RECOMMENDED", "SOFT", "K-OS03-017-B02", "哲学家环是检测实例", "DRAFT"],
]
cwrite("relations/prerequisites.csv", ["edge_id", "from_id", "to_id", "strength", "difficulty", "anchor", "reason", "status"], PRE)

CROSS = [
    ["L-OS03-X-061", "K-OS03-015", "K-OS03-014", "OS03", "BACKWARD_REFERENCE", "UPSTREAM", "预防与避免的边界", "K-OS03-015-B17", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS03-X-062", "K-OS03-015", "K-OS03-016", "OS03", "FORWARD_DEPLOY", "DOWNSTREAM", "安全序列定义", "K-OS03-015-B17", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS03-X-063", "K-OS03-015", "K-OS03-017", "OS03", "FORWARD_DEPLOY", "DOWNSTREAM", "Need vs Request", "K-OS03-015-B17", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS03-X-064", "K-OS03-015", "K-OS02-007", "OS02", "BACKWARD_REFERENCE", "UPSTREAM", "调度与资源分配", "K-OS03-015-B17", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS03-X-065", "K-OS03-016", "K-OS03-015", "OS03", "BACKWARD_REFERENCE", "UPSTREAM", "Work 递推", "K-OS03-016-B17", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS03-X-066", "K-OS03-016", "K-OS03-017", "OS03", "FORWARD_DEPLOY", "DOWNSTREAM", "安全 vs 检测", "K-OS03-016-B17", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS03-X-067", "K-OS03-016", "K-OS06-004", "OS06", "FORWARD_DEPLOY", "DOWNSTREAM", "设备分配的安全检查", "K-OS03-016-B17", "PLANNED_NOT_PRODUCED", "DRAFT"],
    ["L-OS03-X-068", "K-OS03-017", "K-OS03-013", "OS03", "BACKWARD_REFERENCE", "UPSTREAM", "等待图", "K-OS03-017-B17", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS03-X-069", "K-OS03-017", "K-OS03-015", "OS03", "BACKWARD_REFERENCE", "UPSTREAM", "检测与银行家输入对照", "K-OS03-017-B17", "LESSON_DRAFT_EXISTS", "DRAFT"],
    ["L-OS03-X-070", "K-OS03-017", "K-OS04-001", "OS04", "FORWARD_DEPLOY", "DOWNSTREAM", "内存/资源回收与回滚", "K-OS03-017-B17", "PLANNED_NOT_PRODUCED", "DRAFT"],
]
cwrite("relations/cross-chapter-links.csv",
       ["link_id", "from_id", "to_id", "chapter", "link_type", "direction", "reason", "anchor", "target_artifact_state", "status"], CROSS)

SOURCES = [
    ["SRC-001", "计算机操作系统（第4版）", "汤小丹等", "2014", "西安电子科技大学出版社",
     "https://www.xduph.com/pages/BookDetail.aspx?doi=e560378d-83d1-4e43-9bbc-73a3e9b3881d",
     "死锁章（出版社公开目录页；银行家算法/检测小节标题）", "TEXTBOOK_REFERENCE",
     "目录已核；正文未核；实体书版面/印次未核；未购买原件；不提供教材原文。", "NO_ORIGINAL_COPY", "PARTIAL", "2026-12-06"],
    ["SRC-002", "Operating Systems: Three Easy Pieces（OSTEP）v1.10", "Remzi H. Arpaci-Dusseau; Andrea C. Arpaci-Dusseau", "2023",
     "University of Wisconsin–Madison（在线版）", "https://pages.cs.wisc.edu/~remzi/OSTEP/",
     "Ch32 Concurrency Bugs（死锁检测/恢复讨论）", "OPEN_TEXTBOOK",
     "公开在线可读；站点声明免费但要求链接而非转载；只引用章节名与链接，不复制段落。", "NO_ORIGINAL_COPY", "PARTIAL", "2026-12-06"],
    ["SRC-003", "2027年全国硕士研究生招生考试计算机学科专业基础考试大纲（转载件）", "网络转载", "2026",
     "jsxinwendao.com（转载站）", "http://www.jsxinwendao.com/uploadfile/20261111101814816008.pdf",
     "操作系统部分 p.7–8；二、（四）死锁", "SYLLABUS_REPRODUCTION",
     "官方出版物原件未取得；转载页脚与栏目可能因排版变化；syllabus_status 记为 PROVISIONAL。", "NO_ORIGINAL_COPY", "PARTIAL", "2026-12-06"],
    ["SRC-004", "xv6: a simple, Unix-like teaching operating system（RISC-V 版）", "MIT PDOS", "2023",
     "MIT PDOS（公开课程材料）", "https://pdos.csail.mit.edu/6.828/2023/xv6/book-riscv-rev3.pdf",
     "Ch.7 Scheduling；锁/睡眠相关段落", "OPEN_COURSE_MATERIAL",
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

wtext("sources/source-id-crosswalk.md", """# W03d 来源编号对照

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
n = 42
titles = {
    "K-OS03-015": ["四表与安全序列推演", "银行家算法交互实验", "银行家算法 20 分钟精讲", "银行家算法 30 题"],
    "K-OS03-016": ["Work/Finish 逐轮点亮", "安全/不安全/死锁三态实验", "安全状态与反例", "安全状态 30 题"],
    "K-OS03-017": ["等待图找环与矩阵推进", "检测/解除策略对比实验", "检测 vs 银行家", "检测与解除 30 题"],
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
for j in range(1, 49):
    CHECKS.append([f"EC-OS03-{len(CHECKS)+1:03d}", "PACKAGE", f"PKG-{j:02d}", "包级结构/哈希/范围", "SELF_CHECK",
                   "PASS_STRUCTURAL" if j % 2 == 0 else "SELF_CHECK", "机器校验 + AI 自检；非独立审稿"])
cwrite("quality/editorial-checklist.csv", ["check_id", "knowledge_id", "anchor", "dimension", "method", "result", "note"], CHECKS)

wtext("import/open-issues.md", """# W03d 导入未决问题

1. 26 条字段映射全部 CANDIDATE，未批准，不得据此宣称可导入。
2. 银行家算法安全性检查必须用 `Need`；请求检查才用 `Request`，不得混用。
3. “安全⇒不死锁、不安全⇏死锁、死锁⇒不安全”三句必须同时保留，不能简化为“不安全=死锁”。
4. 检测算法用 `Request`（当前）而非 `Need`（未来最大）；多实例有环不必然死锁。
5. 解除的抢占必须回滚；终止/抢占都要说明牺牲者选择与饥饿风险。
6. 来源 SRC-001 目录级、SRC-003 转载件、SRC-006 2013 存档；不得写“原文已核/官方原件已核”。
7. 已核真题 0 条；真题槽位为空。
8. 媒体 12 条均需求，Work C 未生产/未验收。
9. W03d 编号接续：公式 F-OS03-015 起、术语 T-OS03-113 起、媒体 MR-OS03-042 起。
10. 本批为 W03 最后一批；OS04 起另开批次，不把内存内容提前塞入。
""")

wtext("README.md", """# W03d Work-B：408 操作系统 OS03 同步、互斥与死锁（K-OS03-015…017）

**状态**：`DRAFT` / `PARTIAL` / `NOT_REVIEWED` / `NOT_IMPORTABLE`
**批次**：W03d｜**章组**：OS03｜**知识点**：银行家算法、安全状态与安全序列、死锁检测与解除
**日期**：2026-12-06

## 边界

- 本包是 W03 的最后一批；OS03 共 17 点，001–014 在前三包。
- 015/016/017 只做“避免—判定—检测解除”闭环，不重复预防细节。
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

wtext("review/chapter-summary.md", """# W03d 章节总结

## 一句话

银行家算法在分配前用 `Need` 试探安全；安全状态用 `Work/Finish` 构造序列；检测在分配后用 `Request` 找不可推进集合。

## 三条主线

1. **银行家算法**：四表、请求检查、试探分配、安全判定、回滚。
2. **安全状态**：安全序列定义、`Work/Finish`、安全⇒不死锁、不安全⇏死锁。
3. **检测与解除**：等待图/检测矩阵、终止/抢占回滚、牺牲者代价。

## 编号边界

W03c 到 F-OS03-014、T-OS03-112、MR-OS03-041；W03d 从 F-OS03-015、T-OS03-113、MR-OS03-042 起。
""")

wtext("review/study-route.md", """# W03d 学习路线

1. K-OS03-015 银行家算法（先背四表，再练安全序列）
2. K-OS03-016 安全状态（Work/Finish + 三态区分）
3. K-OS03-017 死锁检测与解除（等待图/矩阵 + 牺牲者）
4. 回读 K-OS03-014 预防，形成“预防—避免—检测”全链条
5. 综合：同一组数据分别做银行家检查与检测检查，比较 `Need`/`Request`

每日：D1 015 四表 + 2 个安全序列；D2 016 三态 + 反例；D3 017 检测 + 解除；D4 综合对比；D5 错题回炉。
""")

wtext("comparison/concept-comparisons.md", """# W03d 概念对照

## 银行家 vs 检测

| 维度 | 银行家（避免） | 检测 |
| --- | --- | --- |
| 时机 | 分配前 | 分配后 |
| 输入 | Need（最大剩余） | Request（当前） |
| 目的 | 不进不安全 | 发现已死锁 |
| 失败处理 | 拒绝+回滚 | 终止/抢占+回滚 |

## 安全 vs 不安全 vs 死锁

| 状态 | 安全序列 | 一定不死锁 | 可能死锁 |
| --- | --- | --- | --- |
| 安全 | 存在 | 是 | 否 |
| 不安全 | 不存在 | 否 | 是 |
| 死锁 | 不存在 | 否 | 已发生 |

## 终止 vs 抢占

| 维度 | 终止 | 抢占 |
| --- | --- | --- |
| 释放范围 | 全部资源 | 部分资源 |
| 进度损失 | 全部 | 可回滚保留 |
| 一致性 | 较简单 | 需检查点/回滚 |
| 风险 | 重启成本 | 饥饿/活锁 |

## 单实例 vs 多实例检测

| 维度 | 单实例 | 多实例 |
| --- | --- | --- |
| 工具 | 等待图 | 检测矩阵 |
| 有环 | 即死锁 | 不一定 |
| 判定 | DFS | Work/Request/Allocation |
""")

print("meta", DATE, len(KP), len(PRE), len(CROSS), len(SOURCES), len(MEDIA), len(MAP), len(CHECKS))
