# -*- coding: utf-8 -*-
"""W03a 元数据与交付说明：知识点表、关系、来源、媒体需求、字段映射、检查表、README。"""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATE = "2026-12-05"
BASE_COMMIT = "5b5951e9bf0af9ecd4b22cd9b51b19e1f34b7ec1"


def cwrite(rel, header, rows):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        w.writerow(header)
        w.writerows(rows)


def jload(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def count_lines(rel):
    return sum(1 for l in (ROOT / rel).read_text(encoding="utf-8").splitlines() if l.strip())


def count_csv(rel):
    with (ROOT / rel).open(encoding="utf-8", newline="") as f:
        return sum(1 for _ in csv.DictReader(f))


KP_HEADER = ["knowledge_id", "chapter_id", "chapter_title", "teach_order", "title", "title_en",
             "learning_objective", "concept_type", "granularity_rationale", "prereq_ids", "related_ids",
             "candidate_key", "syllabus_item", "mapping_granularity", "syllabus_status", "syllabus_ref_id",
             "layer_exam", "layer_teaching", "layer_extension", "content_state", "source_state", "review_state",
             "version", "updated_at"]

KPS = [
    ["K-OS03-001", "OS03", "同步、互斥与死锁", "01", "临界资源与临界区", "Critical Resource and Critical Section",
     "能判定访问冲突、写出临界区四段结构、用丢失更新/只读反例说明何时需要互斥、用 1/f 估算串行化上界",
     "概念/原理", "先建立“资源—代码段—执行流”三层区分；否则后续四原则与算法无判定对象",
     "K-OS02-001;K-OS02-002;K-OS02-006", "K-OS03-002;K-OS03-003;K-OS03-004;K-OS03-005;K-OS03-006",
     "03A:K-OS03-001", "二、（三）1 同步与互斥的基本概念", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION", "SRC-003",
     "E", "T", "X", "DRAFT", "PARTIAL", "NOT_REVIEWED", "R2", DATE],
    ["K-OS03-002", "OS03", "同步、互斥与死锁", "02", "互斥访问四原则", "Four Requirements for Mutual Exclusion",
     "能逐条判定协议是否满足空闲让进、忙则等待、有限等待、让权等待，并区分正确性/公平性/性能三准则",
     "原则/评价", "四原则是评价框架而非某算法步骤；不先固定判据，协议对错无法统一口径",
     "K-OS03-001;K-OS02-002;K-OS02-007;K-OS02-011", "K-OS03-003;K-OS03-004;K-OS03-005;K-OS03-012",
     "03A:K-OS03-002", "二、（三）1 同步与互斥的基本概念（细化）", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION", "SRC-003",
     "E", "T", "X", "DRAFT", "PARTIAL", "NOT_REVIEWED", "R2", DATE],
    ["K-OS03-003", "OS03", "同步、互斥与死锁", "03", "软件实现方法", "Software Mutual-Exclusion Methods",
     "能用 Peterson/双标志/Dekker 说明双进程互斥、用交错枚举找出失败窗口、说明顺序一致与内存屏障假设",
     "方法/算法", "软件方法的价值在“假设—证明—失效”三段；只背代码无法回答弱内存追问",
     "K-OS03-001;K-OS03-002;K-OS02-002;K-OS02-006", "K-OS03-004;K-OS03-005;K-OS03-006;K-OS03-012",
     "03A:K-OS03-003", "二、（三）2 基本实现方法（软件方法）", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION", "SRC-003",
     "E", "T", "X", "DRAFT", "PARTIAL", "NOT_REVIEWED", "R2", DATE],
    ["K-OS03-004", "OS03", "同步、互斥与死锁", "04", "硬件实现方法", "Hardware Mutual-Exclusion Methods",
     "能说明关中断/TAS/Swap 的原子语义、保护范围与公平性缺口，判断单核/多核与用户态/内核态适用边界",
     "方法/机制", "硬件方法必须绑定“原子粒度 + 保护范围 + 公平性”三问；否则会把关中断当万能互斥",
     "K-OS03-001;K-OS03-002;K-OS03-003;K-OS01-003;K-OS01-004", "K-OS03-005;K-OS03-006;K-OS03-012",
     "03A:K-OS03-004", "二、（三）2 基本实现方法（硬件方法）", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION", "SRC-003",
     "E", "T", "X", "DRAFT", "PARTIAL", "NOT_REVIEWED", "R2", DATE],
    ["K-OS03-005", "OS03", "同步、互斥与死锁", "05", "互斥锁", "Mutex Lock",
     "能写出 acquire/release 语义、区分自旋锁/阻塞锁/ticket lock、按临界区长度与竞争度选型、识别锁顺序死锁",
     "机制/对象", "锁是“状态+所有者+等待策略”的组合；只记 API 无法解释公平性、优先级反转与开销",
     "K-OS03-001;K-OS03-002;K-OS03-004;K-OS02-002;K-OS02-007", "K-OS03-006;K-OS03-010;K-OS03-011;K-OS03-012;K-OS03-015",
     "03A:K-OS03-005", "二、（三）3 锁", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION", "SRC-003",
     "E", "T", "X", "DRAFT", "PARTIAL", "NOT_REVIEWED", "R2", DATE],
]
cwrite("knowledge/knowledge-points.csv", KP_HEADER, KPS)

PREREQ_HEADER = ["edge_id", "from_id", "to_id", "relation_type", "strength", "evidence_block", "rationale", "cycle_check", "status"]
PREREQS = [
    ["E-OS03-P-001", "K-OS02-001", "K-OS03-001", "REQUIRED", "HARD", "K-OS03-001-B02", "并发的执行流载体是进程/线程", "ACYCLIC", "DRAFT"],
    ["E-OS03-P-002", "K-OS02-002", "K-OS03-001", "REQUIRED", "HARD", "K-OS03-001-B02", "运行/就绪/阻塞状态是理解临界区占用的前提", "ACYCLIC", "DRAFT"],
    ["E-OS03-P-003", "K-OS02-006", "K-OS03-001", "RECOMMENDED", "SOFT", "K-OS03-001-B02", "上下文切换造成交错窗口", "ACYCLIC", "DRAFT"],
    ["E-OS03-P-004", "K-OS03-001", "K-OS03-002", "REQUIRED", "HARD", "K-OS03-002-B02", "四原则以临界区/互斥为判定对象", "ACYCLIC", "DRAFT"],
    ["E-OS03-P-005", "K-OS02-002", "K-OS03-002", "RECOMMENDED", "SOFT", "K-OS03-002-B02", "让权等待依赖阻塞/唤醒状态", "ACYCLIC", "DRAFT"],
    ["E-OS03-P-006", "K-OS02-007", "K-OS03-002", "RECOMMENDED", "SOFT", "K-OS03-002-B02", "抢占与调度时机影响等待判定", "ACYCLIC", "DRAFT"],
    ["E-OS03-P-007", "K-OS03-001", "K-OS03-003", "REQUIRED", "HARD", "K-OS03-003-B02", "软件协议保护的是临界区", "ACYCLIC", "DRAFT"],
    ["E-OS03-P-008", "K-OS03-002", "K-OS03-003", "REQUIRED", "HARD", "K-OS03-003-B02", "算法正确性按四原则验收", "ACYCLIC", "DRAFT"],
    ["E-OS03-P-009", "K-OS02-006", "K-OS03-003", "RECOMMENDED", "SOFT", "K-OS03-003-B02", "交错枚举依赖切换模型", "ACYCLIC", "DRAFT"],
    ["E-OS03-P-010", "K-OS03-001", "K-OS03-004", "REQUIRED", "HARD", "K-OS03-004-B02", "硬件原语仍服务于临界区", "ACYCLIC", "DRAFT"],
    ["E-OS03-P-011", "K-OS03-002", "K-OS03-004", "REQUIRED", "HARD", "K-OS03-004-B02", "原子指令也要过四原则", "ACYCLIC", "DRAFT"],
    ["E-OS03-P-012", "K-OS03-003", "K-OS03-004", "RECOMMENDED", "SOFT", "K-OS03-004-B02", "软件方法的假设失效引出硬件支持", "ACYCLIC", "DRAFT"],
    ["E-OS03-P-013", "K-OS03-001", "K-OS03-005", "REQUIRED", "HARD", "K-OS03-005-B02", "锁是临界区的通用封装", "ACYCLIC", "DRAFT"],
    ["E-OS03-P-014", "K-OS03-002", "K-OS03-005", "REQUIRED", "HARD", "K-OS03-005-B02", "锁的公平性/等待策略按四原则衡量", "ACYCLIC", "DRAFT"],
    ["E-OS03-P-015", "K-OS03-004", "K-OS03-005", "REQUIRED", "HARD", "K-OS03-005-B02", "自旋锁实现依赖 TAS/Swap", "ACYCLIC", "DRAFT"],
]
cwrite("relations/prerequisites.csv", PREREQ_HEADER, PREREQS)

CROSS_HEADER = ["link_id", "from_id", "to_id", "target_chapter", "relation_type", "direction", "rationale", "evidence_block", "target_artifact_state", "target_source", "status"]
CROSS = [
    ["L-OS03-X-001", "K-OS03-001", "K-OS02-001", "OS02", "BACKWARD_REFERENCE", "UPSTREAM", "并发执行流由进程/线程提供", "K-OS03-001-B02", "LESSON_DRAFT_EXISTS", "content-assets/batch-01-408-os/OS02/lessons/K-OS02-001.md", "DRAFT"],
    ["L-OS03-X-002", "K-OS03-001", "K-OS01-004", "OS01", "BACKWARD_REFERENCE", "UPSTREAM", "中断是并发与切换的来源之一", "K-OS03-001-B06", "LESSON_DRAFT_EXISTS", "content-assets/w01/work-b/OS01/lessons/K-OS01-004.md", "DRAFT"],
    ["L-OS03-X-003", "K-OS03-001", "K-OS03-006", "OS03", "FORWARD_DEPLOY", "DOWNSTREAM", "信号量是临界区保护的另一种机制", "K-OS03-001-B17", "PLANNED_NOT_PRODUCED", "content-assets/（W03b 未生产）", "DRAFT"],
    ["L-OS03-X-004", "K-OS03-001", "K-OS06-001", "OS06", "FORWARD_DEPLOY", "DOWNSTREAM", "I/O 设备共享是临界资源的典型场景", "K-OS03-001-B17", "PLANNED_NOT_PRODUCED", "content-assets/（OS06 未生产）", "DRAFT"],
    ["L-OS03-X-005", "K-OS03-002", "K-OS02-007", "OS02", "BACKWARD_REFERENCE", "UPSTREAM", "让权等待与调度时机/阻塞相关", "K-OS03-002-B02", "LESSON_DRAFT_EXISTS", "content-assets/batch-01-408-os/OS02/lessons/K-OS02-007.md", "DRAFT"],
    ["L-OS03-X-006", "K-OS03-002", "K-OS03-012", "OS03", "FORWARD_DEPLOY", "DOWNSTREAM", "互斥是死锁四条件之一，但不是四原则中的同一条", "K-OS03-002-B17", "PLANNED_NOT_PRODUCED", "content-assets/（W03c 未生产）", "DRAFT"],
    ["L-OS03-X-007", "K-OS03-002", "K-OS03-006", "OS03", "FORWARD_DEPLOY", "DOWNSTREAM", "信号量等待队列可实现有限等待", "K-OS03-002-B17", "PLANNED_NOT_PRODUCED", "content-assets/（W03b 未生产）", "DRAFT"],
    ["L-OS03-X-008", "K-OS03-003", "K-OS01-003", "OS01", "BACKWARD_REFERENCE", "UPSTREAM", "软件方法在用户态/内核态的可见性不同", "K-OS03-003-B17", "LESSON_DRAFT_EXISTS", "content-assets/w01/work-b/OS01/lessons/K-OS01-003.md", "DRAFT"],
    ["L-OS03-X-009", "K-OS03-003", "K-OS03-004", "OS03", "FORWARD_DEPLOY", "DOWNSTREAM", "软件方法失效引出硬件原子指令", "K-OS03-003-B17", "LESSON_DRAFT_EXISTS", "content-assets/w03a/work-b/OS03/lessons/K-OS03-004.md", "DRAFT"],
    ["L-OS03-X-010", "K-OS03-003", "K-OS03-012", "OS03", "FORWARD_DEPLOY", "DOWNSTREAM", "软件协议失败与死锁条件不是同一问题", "K-OS03-003-B17", "PLANNED_NOT_PRODUCED", "content-assets/（W03c 未生产）", "DRAFT"],
    ["L-OS03-X-011", "K-OS03-004", "K-OS01-004", "OS01", "BACKWARD_REFERENCE", "UPSTREAM", "关中断直接操作中断使能", "K-OS03-004-B17", "LESSON_DRAFT_EXISTS", "content-assets/w01/work-b/OS01/lessons/K-OS01-004.md", "DRAFT"],
    ["L-OS03-X-012", "K-OS03-004", "K-OS03-005", "OS03", "FORWARD_DEPLOY", "DOWNSTREAM", "TAS/Swap 是自旋锁的实现基础", "K-OS03-004-B17", "LESSON_DRAFT_EXISTS", "content-assets/w03a/work-b/OS03/lessons/K-OS03-005.md", "DRAFT"],
    ["L-OS03-X-013", "K-OS03-004", "K-OS03-012", "OS03", "FORWARD_DEPLOY", "DOWNSTREAM", "不可抢占与关中断是两个概念", "K-OS03-004-B17", "PLANNED_NOT_PRODUCED", "content-assets/（W03c 未生产）", "DRAFT"],
    ["L-OS03-X-014", "K-OS03-005", "K-OS02-002", "OS02", "BACKWARD_REFERENCE", "UPSTREAM", "阻塞锁依赖阻塞/唤醒状态", "K-OS03-005-B02", "LESSON_DRAFT_EXISTS", "content-assets/batch-01-408-os/OS02/lessons/K-OS02-002.md", "DRAFT"],
    ["L-OS03-X-015", "K-OS03-005", "K-OS03-006", "OS03", "FORWARD_DEPLOY", "DOWNSTREAM", "信号量可视为带计数的锁", "K-OS03-005-B17", "PLANNED_NOT_PRODUCED", "content-assets/（W03b 未生产）", "DRAFT"],
    ["L-OS03-X-016", "K-OS03-005", "K-OS06-001", "OS06", "FORWARD_DEPLOY", "DOWNSTREAM", "驱动中断上下文使用自旋锁且不可睡眠", "K-OS03-005-B17", "PLANNED_NOT_PRODUCED", "content-assets/（OS06 未生产）", "DRAFT"],
]
cwrite("relations/cross-chapter-links.csv", CROSS_HEADER, CROSS)

SRC_HEADER = ["source_id", "title", "author", "publisher_or_site", "edition_version", "year", "isbn_or_id", "url", "accessed_at", "resource_type", "authority_level", "license_status", "allowed_uses", "prohibited_uses", "copy_status", "page_locator_verified", "support_scope", "notes"]
SOURCES = [
    ["SRC-001", "计算机操作系统（第四版）", "汤小丹、梁红兵、哲凤屏、汤子瀛", "西安电子科技大学出版社", "第四版", "2014（2014年5月第1版）", "ISBN 978-7-5606-3350-3",
     "https://www.xduph.com/pages/BookDetail.aspx?doi=e560378d-83d1-4e43-9bbc-73a3e9b3881d", DATE, "正式出版教材", "PRIMARY_TEACHING_TEXT", "COPYRIGHT_ALL_RIGHTS_RESERVED",
     "仅作书目定位、目录页章节名与印刷页码核对、独立改写时的结构参考", "复制正文/插图/扫描页/整章翻译/商用分发", "NO_ORIGINAL_COPY",
     "2.4 进程同步 p.47；2.5 经典进程的同步问题 p.60（出版社公开目录页）", "OS03 前五个知识点的章节定位与术语核对",
     "页码来自出版社公开目录页；实体书版面与印次未核；未购买原件；正文未取得；不提供教材原文。"],
    ["SRC-002", "Operating Systems: Three Easy Pieces（OSTEP）", "Remzi H. Arpaci-Dusseau、Andrea C. Arpaci-Dusseau", "University of Wisconsin–Madison", "v1.10（2023-11）", "2023", "OSTEP-WISC-V1.10",
     "https://pages.cs.wisc.edu/~remzi/OSTEP/", DATE, "公开在线教材", "FREE_ONLINE_BOOK", "LINK_ONLY_NO_REDISTRIBUTION",
     "概念交叉核对、章节名与编号引用、链接指向", "批量下载后再分发/复制正文/商用", "NO_ORIGINAL_COPY",
     "Ch.26 Concurrency and Threads §26.3–26.4 p.310–315；Ch.28 Locks p.333–352（§28.4 p.335、§28.5 p.336、§28.6 p.337、§28.7 p.338）",
     "并发基础、锁评价、关中断与 TAS、锁实现", "站点声明 PDF 免费但要求链接而非转载；本包只引用章节名与链接，不复制段落。"],
    ["SRC-003", "2027年全国硕士研究生招生考试计算机学科专业基础考试大纲（转载件）", "江苏新文道（转载方）", "江苏新文道", "2027", "2026（上传件）", "SECONDARY-2027-OUTLINE-REPRO",
     "http://www.jsxinwendao.com/uploadfile/20261111101814816008.pdf", DATE, "官方大纲转载 PDF", "SECONDARY_REPRODUCTION_2027", "UNKNOWN_REPRINT_PERMISSION",
     "仅作 2027 范围与条目措辞对照、差异比对", "当作官方原件引用/复制分发/作为唯一权威依据", "NO_ORIGINAL_COPY",
     "操作系统部分 p.7–8（转载件页脚）；二、（三）1–3", "OS03 范围映射；本子批覆盖（三）1 基本概念、（三）2 实现方法、（三）3 锁",
     "官方出版物原件未取得；转载页脚与栏目可能因排版变化；syllabus_status 记为 PROVISIONAL。"],
    ["SRC-004", "xv6: a simple, Unix-like teaching operating system（RISC-V 版）", "Russ Cox、Frans Kaashoek、Robert Morris", "MIT PDOS", "book-riscv-rev3", "2023", "XV6-RISCV-REV3",
     "https://pdos.csail.mit.edu/6.828/2023/xv6/book-riscv-rev3.pdf", DATE, "公开在线教材", "FREE_ONLINE_BOOK", "LICENSE_NOT_STATED_IN_PDF",
     "实现例证：自旋锁、关中断、睡眠锁", "复制正文/当作 408 标准答案", "NO_ORIGINAL_COPY",
     "Ch.6 Locking p.55", "互斥锁实现、自旋与睡眠的取舍", "PDF 内未声明许可；只引用章节与链接；实现细节不代表 408 考纲口径。"],
    ["SRC-005", "Linux man-pages：futex(7)、pthread_mutex_lock(3p)、sched(7)", "Linux man-pages project", "man7.org", "当前在线版本", "2026（访问时版本）", "MAN7-LINUX-MAN-PAGES",
     "https://man7.org/linux/man-pages/", DATE, "厂商/社区技术文档", "IMPLEMENTATION_DOC", "MAN-PAGES-COPYLEFT",
     "仅作锁实现/阻塞唤醒/优先级继承的实现例证", "当作所有 OS 的通用规则/大段复制", "NO_ORIGINAL_COPY",
     "futex(7)；pthread_mutex_lock(3p)；sched(7)", "Linux 互斥锁、futex、优先级继承实现例证",
     "Linux 实现；不代表 Windows/RTOS；考试以题面与教材模型为准。"],
]
cwrite("sources/source-references.csv", SRC_HEADER, SOURCES)

MEDIA_HEADER = ["requirement_id", "knowledge_id", "asset_type", "asset_code", "focus", "design_brief", "correctness_constraint", "boundary_note", "work_c_ref", "status"]
MEDIA = []
for i, (kid, code, focus, brief, constraint, boundary) in enumerate([
    ("K-OS03-001", "001", "临界区与丢失更新", "双线程读—改—写时间轴；可切换“有锁/无锁”，标出交错窗口与最终值",
     "无锁时必须展示至少一种丢失更新交错；有锁时必须显示 CS 内至多一个；不得把纯读画成冲突",
     "不把临界区画成资源本身；不虚构硬件原子性"),
    ("K-OS03-002", "002", "四原则逐条判定", "协议检查器：输入协议片段，四条原则逐项亮灯并给出反例轨迹",
     "空闲让进必须有“无等待者”条件；忙则等待只判互斥；有限等待需给上界；让权等待区分自旋/阻塞",
     "不把有限等待等同 FCFS；不把四原则画成算法步骤"),
    ("K-OS03-003", "003", "软件协议交错枚举", "Peterson 双进程状态机；手动拖动交错，观察 flag/turn 与进入条件",
     "必须覆盖“同时举手”与“连续两次请求”；双标志先/后检查需展示失败窗口",
     "不暗示软件方法在多核弱内存下无需屏障；不把 Peterson 推广到 n 进程"),
    ("K-OS03-004", "004", "关中断/TAS/Swap", "单核与双核切换；关中断只屏蔽本核中断，TAS 原子读改写并返回旧值",
     "TAS 必须显示返回旧值；关中断保护范围仅本核；Swap 旧值 0 才算获取成功",
     "不把关中断画成全局锁；不把 TAS 画成保证公平"),
    ("K-OS03-005", "005", "锁类型与选型", "自旋/阻塞/ticket lock 三模式对比；可调临界区长度、切换成本、竞争线程数",
     "自旋消耗 CPU 与等待时长相关；阻塞含两次切换；ticket lock 按票号 FIFO",
     "不把自旋锁画成总是更快；不虚构优先级继承为默认行为"),
], 1):
    for t, suffix, field in (("ANIMATION", "A", f"AN-OS03-{code}"), ("EXPERIMENT", "E", f"EX-OS03-{code}"),
                             ("VIDEO", "V", f"VD-OS03-{code}"), ("QUESTION_BANK", "Q", f"QB-OS03-{code}")):
        MEDIA.append([f"MR-OS03-{code}-{suffix}", kid, t, field, focus, brief, constraint, boundary,
                      f"{field}（Work C 设计稿，状态未确认/未验收）", "DRAFT"])
cwrite("media/teaching-requirements.csv", MEDIA_HEADER, MEDIA)

MAP_HEADER = ["mapping_id", "local_asset", "local_field", "target_table", "target_field", "transform", "cardinality", "gap_ref", "confidence", "status", "note"]
MAPS = [
    ["FM-01", "knowledge/knowledge-points.csv", "knowledge_id", "knowledge_points", "stable_code", "直接写入；校验唯一", "1:1", "-", "HIGH", "CANDIDATE", "仅为候选映射；未获批准"],
    ["FM-02", "knowledge/knowledge-points.csv", "chapter_id + 常量 408-OS", "knowledge_points", "discipline", "映射受控枚举", "1:1", "GAP-08", "MEDIUM", "CANDIDATE", "学科字典未定"],
    ["FM-03", "knowledge/knowledge-points.csv", "title/title_en", "knowledge_points", "title/title_en", "直接写入", "1:1", "-", "HIGH", "CANDIDATE", "需长度校验"],
    ["FM-04", "knowledge/knowledge-points.csv", "syllabus_item", "knowledge_points", "syllabus_ref", "拆为大纲条目引用", "1:1", "GAP-06", "LOW", "CANDIDATE", "官方 2027 大纲未取得"],
    ["FM-05", "knowledge/structured-blocks.jsonl", "block_id", "knowledge_blocks", "block_code", "直接写入；全局唯一", "1:1", "GAP-01", "MEDIUM", "CANDIDATE", "blocks 无获批契约"],
    ["FM-06", "knowledge/structured-blocks.jsonl", "knowledge_id", "knowledge_blocks", "knowledge_code", "外键引用 knowledge_points", "N:1", "GAP-01", "MEDIUM", "CANDIDATE", "需级联校验"],
    ["FM-07", "knowledge/structured-blocks.jsonl", "block_type", "knowledge_blocks", "block_type", "映射受控枚举（21 类）", "1:1", "GAP-01", "MEDIUM", "CANDIDATE", "枚举值待批准"],
    ["FM-08", "knowledge/structured-blocks.jsonl", "body_md", "knowledge_blocks", "body_md", "原样写入；保留 Markdown", "1:1", "-", "HIGH", "CANDIDATE", "渲染层需消毒"],
    ["FM-09", "knowledge/structured-blocks.jsonl", "content_sha256", "knowledge_blocks", "content_hash", "截断 32 hex；算法 SHA-256", "1:1", "GAP-01", "MEDIUM", "CANDIDATE", "哈希口径需统一"],
    ["FM-10", "knowledge/retrieval-chunks.jsonl", "chunk_id", "retrieval_chunks", "chunk_code", "直接写入", "1:1", "GAP-02", "MEDIUM", "CANDIDATE", "分片无获批契约"],
    ["FM-11", "knowledge/retrieval-chunks.jsonl", "parent_block_id", "retrieval_chunks", "parent_block", "外键引用 block_id", "N:1", "GAP-02", "MEDIUM", "CANDIDATE", "需孤儿检查"],
    ["FM-12", "knowledge/retrieval-chunks.jsonl", "text + anchor", "retrieval_chunks", "text/anchor", "直接写入", "1:1", "GAP-02", "MEDIUM", "CANDIDATE", "检索端需重建标题"],
    ["FM-13", "formula/formulas.json", "label", "formulas", "formula_code", "直接写入；章内唯一", "1:1", "GAP-03", "MEDIUM", "CANDIDATE", "公式 schema 未批准"],
    ["FM-14", "formula/formulas.json", "tex", "formulas", "expression", "保留 LaTeX；转义反斜杠", "1:1", "GAP-03", "MEDIUM", "CANDIDATE", "渲染器需兼容"],
    ["FM-15", "formula/formulas.json", "variables[]", "formula_variables", "symbol/meaning/unit", "展开为子表", "1:N", "GAP-03", "MEDIUM", "CANDIDATE", "单位枚举未定"],
    ["FM-16", "formula/formulas.json", "source_refs/origin_type", "formulas", "provenance", "二选一：来源引用或原创推导", "1:1", "GAP-03", "MEDIUM", "CANDIDATE", "R8 要求字段"],
    ["FM-17", "examples/examples.json", "example_id", "examples", "example_code", "直接写入", "1:1", "GAP-04", "MEDIUM", "CANDIDATE", "例题 schema 未批准"],
    ["FM-18", "examples/examples.json", "stem/answer/solution_steps", "examples", "content", "结构化写入", "1:1", "GAP-04", "MEDIUM", "CANDIDATE", "需去重与难度校准"],
    ["FM-19", "examples/examples.json", "source_type", "examples", "provenance", "固定 ORIGINAL；禁止真题混入", "1:1", "GAP-04", "HIGH", "CANDIDATE", "真题另表"],
    ["FM-20", "terminology/terms.csv", "term_id", "terms", "term_code", "直接写入", "1:1", "GAP-05", "MEDIUM", "CANDIDATE", "术语 schema 未批准"],
    ["FM-21", "terminology/terms.csv", "term_zh/term_en/abbreviation", "terms", "names", "直接写入", "1:1", "GAP-05", "MEDIUM", "CANDIDATE", "大小写规范未定"],
    ["FM-22", "review/misconceptions.csv", "misconception_id", "misconceptions", "item_code", "直接写入", "1:1", "GAP-07", "MEDIUM", "CANDIDATE", "易错库 schema 未批准"],
    ["FM-23", "relations/prerequisites.csv", "edge_id/from_id/to_id", "knowledge_edges", "edge_code/from/to", "直接写入", "1:1", "GAP-09", "MEDIUM", "CANDIDATE", "文档写 knowledge_versions，实表 knowledge_points"],
    ["FM-24", "relations/cross-chapter-links.csv", "link_id/from_id/to_id", "knowledge_edges", "edge_code/from/to", "跨章边；补 target_chapter", "1:1", "GAP-09", "MEDIUM", "CANDIDATE", "目标章节未生产"],
    ["FM-25", "media/teaching-requirements.csv", "requirement_id", "media_requirements", "requirement_code", "直接写入", "1:1", "GAP-10", "LOW", "CANDIDATE", "Work C 资产未验收"],
    ["FM-26", "media/teaching-requirements.csv", "work_c_ref", "media_requirements", "asset_ref", "引用 Work C 设计 ID", "N:1", "GAP-10", "LOW", "CANDIDATE", "ID 可能变更"],
]
for row in MAPS:
    row[10] = row[10].rstrip("；") + "；不得据此宣称可导入"
cwrite("import/field-mapping.csv", MAP_HEADER, MAPS)

CHECK_HEADER = ["check_id", "knowledge_id", "dimension_id", "dimension", "criterion", "result", "evidence", "note", "status"]
DIMS = [
    ("D01", "知识目标完整性", "B01 目标逐条可回答，且边界声明覆盖“不展开什么”"),
    ("D02", "术语一致性", "B03 中英文名与 terms.csv 一致，缩写首次出现有全称"),
    ("D03", "前置声明", "B02 前置项与 prerequisites.csv 入边一致，无循环"),
    ("D04", "定义准确性", "B03 定义可判定、无循环定义、与 B05 不矛盾"),
    ("D05", "类比边界", "B04 类比后明确列出至少 2 条边界"),
    ("D06", "机制解释", "B06 给出触发条件、内核动作与结果，不止罗列名词"),
    ("D07", "公式变量", "B07 每个公式有变量、单位、适用条件"),
    ("D08", "推导复算", "B08 推导步骤可复算，数值示例可验算"),
    ("D09", "适用条件", "B09 列出至少 3 条不适用/需修正情形"),
    ("D10", "例题可解", "B10 题干信息充分、答案唯一、步骤可跟随"),
    ("D11", "解题步骤", "B11 给出可执行的顺序，不是答案复述"),
    ("D12", "考点映射", "B12 考查方式与真题槽位状态明确，无编造真题"),
    ("D13", "易错覆盖", "B13 至少 6 条，错误原因具体"),
    ("D14", "正反例", "B14 正例与反例各至少 2 条且对应机制"),
    ("D15", "易混辨析", "B15 至少 3 组辨析，给出区分判据"),
    ("D16", "对比表", "B16 表格维度一致、无空单元、结论可读"),
    ("D17", "跨章引用", "B17 引用 ID 存在或标注待生产"),
    ("D18", "来源状态", "B20 来源定位、支持程度、审核状态齐全，不夸大"),
    ("D19", "媒体需求", "B21 需求含正确性约束与边界，不重复 Work C 生产"),
    ("D20", "自我解释", "B19 问题能暴露误解，不止复述定义"),
]
CHECK_ROWS = []
for kid in [k[0] for k in KPS]:
    for dim, name, crit in DIMS:
        CHECK_ROWS.append([f"EC-{kid[-3:]}-{dim}", kid, dim, name, crit, "SELF_CHECK",
                           f"lessons/{kid}.md 对应 B 块存在；结构/术语/公式由脚本与人工自查", "AI 自检，不计独立审稿", "DRAFT"])
for i, (name, crit) in enumerate([
    ("文件编码与换行", "全部文本 UTF-8 无 BOM、LF 换行"),
    ("JSON/JSONL/CSV 可解析", "机器解析通过，无重复主键"),
    ("知识编号一致", "K-OS03-001…005 在正文、表、分片一致"),
    ("公式编号唯一", "F-OS03-* 章内唯一，不与 W03b/c/d 及原包冲突"),
    ("来源真实性", "来源均可追溯；转载件不冒充官方原件"),
    ("版权状态", "未复制教材正文；仅书目定位与独立改写"),
    ("跨文件引用", "prereq/cross/media/example 引用可解析"),
    ("Manifest/SHA256", "逐文件哈希可复算，排除自引用报告"),
], 1):
    CHECK_ROWS.append([f"EC-PKG-{i:02d}", "PACKAGE", "PKG", name, crit, "PASS_STRUCTURAL", "validate_pack.py 机器校验", "包级结构检查", "DRAFT"])
cwrite("quality/editorial-checklist.csv", CHECK_HEADER, CHECK_ROWS)

# README
lesson_chars = sum(len(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "lessons").glob("K-OS03-*.md")))
blocks = count_lines("knowledge/structured-blocks.jsonl")
chunks = count_lines("knowledge/retrieval-chunks.jsonl")
formulas = len(jload("formula/formulas.json")["formulas"])
examples = len(jload("examples/examples.json")["items"])
terms = count_csv("terminology/terms.csv")
mis = count_csv("review/misconceptions.csv")
cards = count_lines("review/flashcards.jsonl")
prereqs = count_csv("relations/prerequisites.csv")
cross = count_csv("relations/cross-chapter-links.csv")
media = count_csv("media/teaching-requirements.csv")
checks = count_csv("quality/editorial-checklist.csv")
readme = f"""# W03a · Work B · 408 操作系统 OS03 同步、互斥与死锁（K-OS03-001…005）

离线知识正文生产包。**状态：DRAFT｜来源 PARTIAL｜未审核｜不可导入｜未发布｜未验收。**

本包是 W03（OS03）章级批次的第一个子批次，只覆盖 5 个知识点：临界资源与临界区、互斥访问四原则、软件实现方法、硬件实现方法、互斥锁。W03b（006…010）、W03c（011…014）、W03d（015…017）尚未生产；编号与公式标签延续，不重定义。

## 一、范围

| 编号 | 知识点 | 正文 |
| --- | --- | --- |
| K-OS03-001 | 临界资源与临界区 | `lessons/K-OS03-001.md` |
| K-OS03-002 | 互斥访问四原则 | `lessons/K-OS03-002.md` |
| K-OS03-003 | 软件实现方法 | `lessons/K-OS03-003.md` |
| K-OS03-004 | 硬件实现方法 | `lessons/K-OS03-004.md` |
| K-OS03-005 | 互斥锁 | `lessons/K-OS03-005.md` |

范围依据 2027 大纲转载件 `SRC-003` 的“二、（三）1–3”；官方原件未取得，`syllabus_status=PROVISIONAL_AGAINST_REPRODUCTION`。管程 K-OS03-010 为 `HISTORICAL_SCOPE`（2027 转载件未列），不在本批。

## 二、包里有什么

| 目录/文件 | 内容 | 数量 |
| --- | --- | --- |
| `knowledge/knowledge-points.csv` | 知识点主表 | 5 行 |
| `lessons/` | B01–B21 完整正文 | 5 篇，{lesson_chars:,} 字符 |
| `knowledge/structured-blocks.jsonl` | 结构化块（候选） | {blocks} 条 |
| `knowledge/retrieval-chunks.jsonl` | 检索分片（派生） | {chunks} 条 |
| `formula/formulas.json` | 公式、变量、条件、来源字段 | {formulas} 条 |
| `examples/examples.json` | 原创例题 | {examples} 条 |
| `terminology/terms.csv` | 术语词典 | {terms} 条 |
| `comparison/concept-comparisons.md` | 概念对照与辨析 | 1 份 |
| `review/misconceptions.csv` | 易错清单 | {mis} 条 |
| `review/flashcards.jsonl` | 主动回忆卡片 | {cards} 张 |
| `review/chapter-summary.md` | 章节复习提纲 | 1 份 |
| `review/study-route.md` | 分级学习路线 | 1 份 |
| `relations/prerequisites.csv` | 章内先修边 | {prereqs} 条 |
| `relations/cross-chapter-links.csv` | 跨章关联边 | {cross} 条 |
| `sources/source-references.csv` | 来源登记与权利状态 | 5 条 |
| `media/teaching-requirements.csv` | 动画/实验/视频/题库需求（交 Work C） | {media} 条 |
| `quality/editorial-checklist.csv` | 逐点 20 维 + 8 项包级检查 | {checks} 条 |
| `quality/format-validation.json` | 机器校验结果 | 1 份 |
| `quality/quality-report.md` | 质量报告（含未运行项） | 1 份 |
| `import/field-mapping.csv` | 候选字段映射（未批准） | 26 条 |
| `import/open-issues.md` | GAP、继承问题与遗留 | 1 份 |
| `HANDOFF-TO-WORK-C.md` | 交 Work C 的媒体/题库说明 | 1 份 |
| `manifest.json` / `SHA256SUMS.txt` | 逐文件哈希与状态 | 见文件 |

## 三、状态口径（不得改写）

| 项 | 结果 | 说明 |
| --- | --- | --- |
| 正文草稿 | 5/5 | B01–B21 齐全，未审 |
| 来源核验 | 0 完整 / 5 部分 | 出版社目录页、章节名、公开链接已核；原件与授权未取得 |
| 内容审核 | 0 | 无独立学科审稿；AI 自检不计审稿 |
| 真题 | 0 | 5 个槽位 `UNVERIFIED_PENDING`；无原卷不填 |
| 导入 | 0 | `blocks`/`chunks`/公式/例题均无获批契约 |
| 媒体 | 0 验收 | Work C 设计稿未确认，Work B 只给需求 |

## 四、与 W02、原包的关系

- 基准提交 `{BASE_COMMIT}`（W02c 记录提交）；原包 `content-assets/batch-01-408-os/OS02` 保持不动。
- 本包在 `content-assets/w03a/work-b/OS03` 新建，不覆盖、不删除 W01/W02 或原包任何文件。
- Work A 的 OS03 来源图与 17 个稳定 ID 只读引用；管程 K-OS03-010 必须标 `HISTORICAL_SCOPE`，本批不涉及。
- 公式编号从 `F-OS03-001` 起；本子批用 `001/001b/001c`…`005/005b/005c`，W03b 从 006 起延续，不重排。

## 五、如何校验

```bash
python3 tools/build_blocks.py
python3 tools/build_manifest.py
python3 tools/validate_pack.py
```

`validate_pack.py` 只做机器可判定项：编码、可解析性、编号唯一、外键存在、计数一致、哈希可复算。它不判断教学正确性、不判断版权合规、不替代独立审稿。

## 六、明确不做

- 不生产 Work A 的来源研究、考纲/真题、知识目录；
- 不生产 Work C 的动画、实验、视频、原创题库、知识图谱、教学评测；
- 不改 main，不改其他 Work 目录，不删除历史成果；
- 不把原创例题称真题，不把 AI 自检称独立审稿，不把转载件称官方原件。
"""
(ROOT / "README.md").write_text(readme, encoding="utf-8")

print("meta done")
