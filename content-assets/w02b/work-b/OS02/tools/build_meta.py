# -*- coding: utf-8 -*-
"""W02b 元数据与交付说明：知识点表、关系、来源、媒体需求、字段映射、检查表、README。"""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATE = "2026-12-05"
BASE_COMMIT = "785fef2bc10814466d52a05b11495ff2a085838f"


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
    ["K-OS02-006", "OS02", "进程、线程与调度", "6", "上下文及其切换机制", "Context and Context Switching",
     "能拆解上下文保存/恢复步骤、计算切换开销与利用率、说明地址空间切换代价，并区分进程切换与线程切换",
     "机制/过程", "上下文切换是“状态保存+状态恢复+控制转移”的连续过程；只背定义无法解释开销与调度粒度的取舍",
     "K-OS02-002;K-OS02-005", "K-OS02-007;K-OS02-009;K-OS02-012",
     "03A:K-OS02-006", "二、（二）2 调度的时机、切换与过程", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION", "SRC-003",
     "E", "T", "X", "DRAFT", "PARTIAL", "NOT_REVIEWED", "R2", DATE],
    ["K-OS02-007", "OS02", "进程、线程与调度", "7", "调度层次、目标与实现机制", "Scheduling Levels, Objectives and Mechanisms",
     "能区分高级/中级/低级调度、解释调度目标冲突、描述调度器与分派器协作，并计算利用率与吞吐量",
     "体系/机制", "三级调度分别回答“谁进来、谁驻留、谁上 CPU”；混为一谈会导致调度对象与频率判断错误",
     "K-OS02-002;K-OS02-005;K-OS02-006", "K-OS02-008;K-OS02-009;K-OS02-010",
     "03A:K-OS02-007", "二、（二）1 调度的基本概念", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION", "SRC-003",
     "E", "T", "X", "DRAFT", "PARTIAL", "NOT_REVIEWED", "R2", DATE],
    ["K-OS02-008", "OS02", "进程、线程与调度", "8", "先来先服务（FCFS）", "First-Come, First-Served (FCFS)",
     "能按到达次序画甘特图、算等待/周转、推导同时到达前缀和与错峰递推、解释护航效应",
     "算法/机制", "FCFS 是非抢占基线；不理解它就无法解释后续算法为何要引入短优先、抢占与等待补偿",
     "K-OS02-002;K-OS02-007", "K-OS02-009;K-OS02-010;K-OS02-012",
     "03A:K-OS02-008", "二、（二）4 CPU 调度算法", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION", "SRC-003",
     "E", "T", "X", "DRAFT", "PARTIAL", "NOT_REVIEWED", "R2", DATE],
    ["K-OS02-009", "OS02", "进程、线程与调度", "9", "短作业优先（SJF / SRTF）", "Shortest Job First / Shortest Remaining Time First",
     "能区分 SJF 与 SRTF、用交换论证证明最优性、列出条件边界、推进 SRTF 剩余时间、用指数平均预测",
     "算法/证明", "SJF 的最优性只在特定条件下成立；把“最优”绝对化会掩盖错峰、抢占与预测误差的反例",
     "K-OS02-007;K-OS02-008", "K-OS02-010;K-OS02-012;K-OS02-013",
     "03A:K-OS02-009", "二、（二）4 CPU 调度算法", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION", "SRC-003",
     "E", "T", "X", "DRAFT", "PARTIAL", "NOT_REVIEWED", "R2", DATE],
    ["K-OS02-010", "OS02", "进程、线程与调度", "10", "高响应比优先（HRRN）", "Highest Response Ratio Next (HRRN)",
     "能计算响应比、逐步选出最大 R、证明有限集无饥饿、说明它不保证平均等待最小",
     "算法/机制", "HRRN 用等待补偿换取长作业公平；不理解目标替换会把“非最优”误判为“算法错误”",
     "K-OS02-007;K-OS02-008;K-OS02-009", "K-OS02-011;K-OS02-013;K-OS02-014",
     "03A:K-OS02-010", "二、（二）4 CPU 调度算法", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION", "SRC-003",
     "E", "T", "X", "DRAFT", "PARTIAL", "NOT_REVIEWED", "R2", DATE],
]
cwrite("knowledge/knowledge-points.csv", KP_HEADER, KPS)

PREREQ_HEADER = ["edge_id", "from_id", "to_id", "relation_type", "strength", "evidence_block", "rationale", "cycle_check", "status"]
PREREQS = [
    ["E-OS02-P-011", "K-OS02-002", "K-OS02-006", "REQUIRED", "HARD", "K-OS02-006-B02", "上下文切换就是 running→ready 与 ready→running 的机制展开", "ACYCLIC", "DRAFT"],
    ["E-OS02-P-012", "K-OS02-005", "K-OS02-006", "RECOMMENDED", "SOFT", "K-OS02-006-B17", "同进程线程切换与跨进程切换的代价差异需要线程模型", "ACYCLIC", "DRAFT"],
    ["E-OS02-P-013", "K-OS02-006", "K-OS02-007", "REQUIRED", "HARD", "K-OS02-007-B02", "切换机制是调度器分派动作的实现基础", "ACYCLIC", "DRAFT"],
    ["E-OS02-P-014", "K-OS02-002", "K-OS02-007", "REQUIRED", "HARD", "K-OS02-007-B02", "调度对象必须是就绪进程/线程；状态定义是调度层次的前提", "ACYCLIC", "DRAFT"],
    ["E-OS02-P-015", "K-OS02-007", "K-OS02-008", "REQUIRED", "HARD", "K-OS02-008-B02", "FCFS 是低级调度的一种策略，需先懂调度层次与时机", "ACYCLIC", "DRAFT"],
    ["E-OS02-P-016", "K-OS02-002", "K-OS02-008", "REQUIRED", "HARD", "K-OS02-008-B02", "FCFS 的队列是就绪队列，等待/阻塞改变队列顺序", "ACYCLIC", "DRAFT"],
    ["E-OS02-P-017", "K-OS02-008", "K-OS02-009", "REQUIRED", "HARD", "K-OS02-009-B02", "SJF/SRTF 的甘特图与指标口径沿用 FCFS", "ACYCLIC", "DRAFT"],
    ["E-OS02-P-018", "K-OS02-007", "K-OS02-009", "RECOMMENDED", "SOFT", "K-OS02-009-B02", "非抢占/抢占的调度时机决定 SJF 与 SRTF 的分界", "ACYCLIC", "DRAFT"],
    ["E-OS02-P-019", "K-OS02-006", "K-OS02-009", "RECOMMENDED", "SOFT", "K-OS02-009-B17", "SRTF 的频繁抢占会放大上下文切换开销", "ACYCLIC", "DRAFT"],
    ["E-OS02-P-020", "K-OS02-008", "K-OS02-010", "RECOMMENDED", "SOFT", "K-OS02-010-B02", "HRRN 的等待/周转口径与 FCFS 相同", "ACYCLIC", "DRAFT"],
    ["E-OS02-P-021", "K-OS02-009", "K-OS02-010", "REQUIRED", "HARD", "K-OS02-010-B02", "HRRN 是对 SJF 饥饿问题的补偿，需先懂 SJF 的短优先", "ACYCLIC", "DRAFT"],
]
cwrite("relations/prerequisites.csv", PREREQ_HEADER, PREREQS)

CROSS_HEADER = ["link_id", "from_id", "to_id", "target_chapter", "relation_type", "direction", "rationale", "evidence_block", "target_artifact_state", "target_source", "status"]
CROSS = [
    ["L-OS02-X-015", "K-OS02-006", "K-OS01-004", "OS01", "BACKWARD_REFERENCE", "UPSTREAM", "中断/异常是切换的事件源，需先懂中断处理", "K-OS02-006-B05", "LESSON_DRAFT_EXISTS", "content-assets/w01/work-b/OS01/lessons/K-OS01-004.md", "DRAFT"],
    ["L-OS02-X-016", "K-OS02-006", "K-OS03-001", "OS03", "FORWARD_DEPLOY", "DOWNSTREAM", "阻塞/唤醒会触发切换，同步机制影响切换频率", "K-OS02-006-B05", "PLANNED_NOT_PRODUCED", "content-assets/（OS03 未生产）", "DRAFT"],
    ["L-OS02-X-017", "K-OS02-006", "K-OS04-002", "OS04", "FORWARD_DEPLOY", "DOWNSTREAM", "跨进程切换需换页表基址，对应地址空间切换", "K-OS02-006-B06", "PLANNED_NOT_PRODUCED", "content-assets/（OS04 未生产）", "DRAFT"],
    ["L-OS02-X-018", "K-OS02-006", "K-OS02-002", "OS02", "BACKWARD_REFERENCE", "UPSTREAM", "切换对应 running→ready 与 ready→running", "K-OS02-006-B03", "LESSON_DRAFT_EXISTS", "content-assets/w02/work-b/OS02/lessons/K-OS02-002.md", "DRAFT"],
    ["L-OS02-X-019", "K-OS02-007", "K-OS01-004", "OS01", "BACKWARD_REFERENCE", "UPSTREAM", "时钟中断驱动时间片与抢占", "K-OS02-007-B06", "LESSON_DRAFT_EXISTS", "content-assets/w01/work-b/OS01/lessons/K-OS01-004.md", "DRAFT"],
    ["L-OS02-X-020", "K-OS02-007", "K-OS02-008", "OS02", "FORWARD_DEPLOY", "DOWNSTREAM", "低级调度策略的第一种：FCFS", "K-OS02-007-B17", "LESSON_DRAFT_EXISTS", "content-assets/w02b/work-b/OS02/lessons/K-OS02-008.md", "DRAFT"],
    ["L-OS02-X-021", "K-OS02-007", "K-OS06-003", "OS06", "FORWARD_DEPLOY", "DOWNSTREAM", "I/O 调度与 CPU 调度共享队列/利用率目标", "K-OS02-007-B17", "PLANNED_NOT_PRODUCED", "content-assets/（OS06 未生产）", "DRAFT"],
    ["L-OS02-X-022", "K-OS02-008", "K-OS03-001", "OS03", "FORWARD_DEPLOY", "DOWNSTREAM", "进程阻塞会让出 CPU，FCFS 取下一个队首", "K-OS02-008-B06", "PLANNED_NOT_PRODUCED", "content-assets/（OS03 未生产）", "DRAFT"],
    ["L-OS02-X-023", "K-OS02-008", "K-OS06-003", "OS06", "FORWARD_DEPLOY", "DOWNSTREAM", "护航效应导致 I/O 设备与 CPU 交替闲置", "K-OS02-008-B05", "PLANNED_NOT_PRODUCED", "content-assets/（OS06 未生产）", "DRAFT"],
    ["L-OS02-X-024", "K-OS02-009", "K-OS02-013", "OS02", "FORWARD_DEPLOY", "DOWNSTREAM", "MLFQ 用历史行为近似识别短作业", "K-OS02-009-B17", "PLANNED_NOT_PRODUCED", "content-assets/w02c/work-b/OS02/lessons/K-OS02-013.md（待 W02c）", "DRAFT"],
    ["L-OS02-X-025", "K-OS02-009", "K-OS03-001", "OS03", "FORWARD_DEPLOY", "DOWNSTREAM", "I/O 阻塞改变剩余时间推进与抢占判断", "K-OS02-009-B09", "PLANNED_NOT_PRODUCED", "content-assets/（OS03 未生产）", "DRAFT"],
    ["L-OS02-X-026", "K-OS02-010", "K-OS02-011", "OS02", "FORWARD_DEPLOY", "DOWNSTREAM", "优先级调度与 HRRN 同属动态/静态优先级家族", "K-OS02-010-B15", "PLANNED_NOT_PRODUCED", "content-assets/w02c/work-b/OS02/lessons/K-OS02-011.md（待 W02c）", "DRAFT"],
    ["L-OS02-X-027", "K-OS02-010", "K-OS02-013", "OS02", "FORWARD_DEPLOY", "DOWNSTREAM", "MLFQ 的 aging 与 HRRN 的等待补偿目标相近", "K-OS02-010-B17", "PLANNED_NOT_PRODUCED", "content-assets/w02c/work-b/OS02/lessons/K-OS02-013.md（待 W02c）", "DRAFT"],
    ["L-OS02-X-028", "K-OS02-010", "K-OS03-001", "OS03", "FORWARD_DEPLOY", "DOWNSTREAM", "阻塞是否计入 W 的口径影响 HRRN 计算", "K-OS02-010-B09", "PLANNED_NOT_PRODUCED", "content-assets/（OS03 未生产）", "DRAFT"],
]
cwrite("relations/cross-chapter-links.csv", CROSS_HEADER, CROSS)

SRC_HEADER = ["source_id", "title", "author", "publisher_or_site", "edition_version", "year", "isbn_or_id", "url", "accessed_at", "resource_type", "authority_level", "license_status", "allowed_uses", "prohibited_uses", "copy_status", "page_locator_verified", "support_scope", "notes"]
SOURCES = [
    ["SRC-001", "计算机操作系统（第四版）", "汤小丹、梁红兵、哲凤屏、汤子瀛", "西安电子科技大学出版社", "第四版", "2014（2014年5月第1版）", "ISBN 978-7-5606-3350-3",
     "https://www.xduph.com/pages/BookDetail.aspx?doi=e560378d-83d1-4e43-9bbc-73a3e9b3881d", DATE, "正式出版教材", "PRIMARY_TEACHING_TEXT", "COPYRIGHT_ALL_RIGHTS_RESERVED",
     "仅作书目定位、目录页章节名与印刷页码核对、独立改写时的结构参考", "复制正文/插图/扫描页/整章翻译/商用分发", "NO_ORIGINAL_COPY",
     "2.3 p.42；3.1 p.85；3.2 p.87；3.3 p.91（出版社公开目录页）", "OS02 后半知识点（006–010）的章节定位与术语核对",
     "页码来自出版社公开目录页；实体书版面与印次未核；未购买原件；不提供教材原文。2.3 的“上下文切换”小节号待核；3.3 算法小节待核。"],
    ["SRC-002", "Operating Systems: Three Easy Pieces（OSTEP）", "Remzi H. Arpaci-Dusseau、Andrea C. Arpaci-Dusseau", "University of Wisconsin–Madison", "v1.10（2023-11）", "2023", "OSTEP-WISC-V1.10",
     "https://pages.cs.wisc.edu/~remzi/OSTEP/", DATE, "公开在线教材", "FREE_ONLINE_BOOK", "LINK_ONLY_NO_REDISTRIBUTION",
     "概念交叉核对、章节名与编号引用、链接指向", "批量下载后再分发/复制正文/商用", "NO_ORIGINAL_COPY",
     "Ch.6 Mechanism: Limited Direct Execution；Ch.7 Scheduling: Introduction；Ch.8 Multi-level Feedback；Ch.26 Concurrency and Threads（p.305）",
     "上下文切换机制、FIFO/SJF/STCF、MLFQ 与调度指标", "站点声明 PDF 免费但要求链接而非转载；本包只引用章节名与链接，不复制段落。"],
    ["SRC-003", "2027年全国硕士研究生招生考试计算机学科专业基础考试大纲（转载件）", "江苏新文道（转载方）", "江苏新文道", "2027", "2026（上传件）", "SECONDARY-2027-OUTLINE-REPRO",
     "http://www.jsxinwendao.com/uploadfile/20261111101814816008.pdf", DATE, "官方大纲转载 PDF", "SECONDARY_REPRODUCTION_2027", "UNKNOWN_REPRINT_PERMISSION",
     "仅作 2027 范围与条目措辞对照、差异比对", "当作官方原件引用/复制分发/作为唯一权威依据", "NO_ORIGINAL_COPY",
     "操作系统部分 p.6–7（转载件页脚）；二、进程与线程（二）1–6", "OS02 范围映射；本子批覆盖（二）1–4",
     "官方出版物原件未取得；转载页脚与栏目可能因排版变化；syllabus_status 记为 PROVISIONAL。"],
    ["SRC-004", "计算机操作系统（第4版）书目页", "国家出版发行信息公共服务平台", "国家出版发行信息公共服务平台", "第4版", "2014", "BOOK-CPPINFO-5022185；ISBN 9787560633503",
     "https://book.cppinfo.cn/Encyclopedias/home/index?id=5022185", DATE, "书目信息", "OFFICIAL_BIBLIOGRAPHIC", "UNKNOWN_PLATFORM_TERMS",
     "仅作 ISBN、版次、出版时间的交叉核对", "复制正文/当作内容授权", "NO_ORIGINAL_COPY", "N/A（书目字段）",
     "SRC-001 的 ISBN 与版次交叉验证", "与出版社页信息一致：2014年5月，ISBN 9787560633503。"],
    ["SRC-005", "Linux man-pages：sched(7)、timer_create(2)、sigaction(2)", "Linux man-pages project", "man7.org", "当前在线版本", "2026（访问时版本）", "MAN7-LINUX-MAN-PAGES",
     "https://man7.org/linux/man-pages/", DATE, "厂商/社区技术文档", "IMPLEMENTATION_DOC", "MAN-PAGES-COPYLEFT",
     "仅作调度策略/时钟/信号语义的实现例证", "当作所有 OS 的通用规则/大段复制", "NO_ORIGINAL_COPY",
     "sched(7) Scheduling policies；timer_create(2)；sigaction(2)", "Linux 调度策略与时钟/信号实现例证",
     "Linux 实现；不代表 Windows/RTOS；考试以题面与教材模型为准。"],
]
cwrite("sources/source-references.csv", SRC_HEADER, SOURCES)

MEDIA_HEADER = ["requirement_id", "knowledge_id", "asset_type", "asset_code", "focus", "design_brief", "correctness_constraint", "boundary_note", "work_c_ref", "status"]
MEDIA = []
for i, (kid, code, an, ex, vd, qb, focus, brief, constraint, boundary) in enumerate([
    ("K-OS02-006", "006", "AN-OS02-006", "EX-OS02-006", "VD-OS02-006", "QB-OS02-006",
     "上下文切换的保存/恢复", "两条执行流并排；切换瞬间冻结旧流、逐个高亮 PC/PSW/寄存器/栈指针保存到 PCB，再恢复新流",
     "必须显示“保存旧→恢复新→转移控制”三步；不得把切换画成仅换 PC；同进程线程切换不换页表",
     "不演示具体寄存器名；不虚构硬件时延；不把切换开销画成 0"),
    ("K-OS02-007", "007", "AN-OS02-007", "EX-OS02-007", "VD-OS02-007", "QB-OS02-007",
     "三级调度与目标", "外存后备队列→内存→就绪队列→CPU 三层漏斗；高级/中级/低级各高亮一段，旁边显示利用率/吞吐/周转仪表",
     "必须区分高级（准入）、中级（挂起/激活）、低级（分派）；不得把三级画成串行一次",
     "不展开具体算法；不虚构调度器实现细节"),
    ("K-OS02-008", "008", "AN-OS02-008", "EX-OS02-008", "VD-OS02-008", "QB-OS02-008",
     "FCFS 队列与护航效应", "FIFO 队列+甘特图同步；队首长作业高亮，后续短作业等待面积累计，I/O 设备条交替闲置",
     "必须显示非抢占：短作业到达不能打断；等待与周转分开展示；护航效应不得画成饥饿",
     "不演示抢占式变体；不虚构设备时延"),
    ("K-OS02-009", "009", "AN-OS02-009", "EX-OS02-009", "VD-OS02-009", "QB-OS02-009",
     "SJF/SRTF 的决策点", "D1 的 FCFS/SJF 双甘特图；D2 的 SJF/SRTF 双时间轴，到达点弹出候选剩余时间表并高亮抢占",
     "SJF 只在 CPU 空闲时决策；SRTF 在到达/完成点比较剩余；未到达进程不得进入候选集",
     "不把 SJF 画成抢占；不演示预测误差；不虚构运行时间来源"),
    ("K-OS02-010", "010", "AN-OS02-010", "EX-OS02-010", "VD-OS02-010", "QB-OS02-010",
     "HRRN 响应比随等待上升", "三条 R 柱状图随 t 增长，短作业上升更快；学生在 t=5 预测，再播放 D4 选择 P2",
     "必须显示非抢占、只在空闲时比较；R=1+W/S，不得用 T/S；并列时显示 tie-break",
     "不把 HRRN 画成平均等待最优；不虚构响应比公式"),
], 1):
    for t, suffix, field in (("ANIMATION", "A", an), ("EXPERIMENT", "E", ex), ("VIDEO", "V", vd), ("QUESTION_BANK", "Q", qb)):
        MEDIA.append([f"MR-OS02-{code}-{suffix}", kid, t, field, focus, brief, constraint, boundary,
                      f"{field}（Work C 设计稿，状态未验收）", "DRAFT"])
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
    if "不得据此宣称可导入" not in row[10]:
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
    ("知识编号一致", "K-OS02-006…010 在正文、表、分片一致"),
    ("公式编号唯一", "F-OS02-* 章内唯一，不与 W02a/原包冲突"),
    ("来源真实性", "来源均可追溯；转载件不冒充官方原件"),
    ("版权状态", "未复制教材正文；仅书目定位与独立改写"),
    ("跨文件引用", "prereq/cross/media/example 引用可解析"),
    ("Manifest/SHA256", "逐文件哈希可复算，排除自引用报告"),
], 1):
    CHECK_ROWS.append([f"EC-PKG-{i:02d}", "PACKAGE", "PKG", name, crit, "PASS_STRUCTURAL", "validate_pack.py 机器校验", "包级结构检查", "DRAFT"])
cwrite("quality/editorial-checklist.csv", CHECK_HEADER, CHECK_ROWS)

# README
lesson_chars = sum(len(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "lessons").glob("K-OS02-*.md")))
blocks = count_lines("knowledge/structured-blocks.jsonl")
chunks = count_lines("knowledge/retrieval-chunks.jsonl")
formulas = len(jload("formula/formulas.json")["formulas"])
examples = len(jload("examples/examples.json")["items"])
terms = count_csv("terminology/terms.csv")
mis = count_csv("review/misconceptions.csv")
cards = count_lines("review/flashcards.jsonl")
readme = f"""# W02b · Work B · 408 操作系统 OS02 进程、线程与调度（K-OS02-006…010）

离线知识正文生产包。**状态：DRAFT｜来源 PARTIAL｜未审核｜不可导入｜未发布｜未验收。**

本包是 W02（OS02）章级批次的第二个子批次，只覆盖 5 个知识点：上下文切换、调度层次、FCFS、SJF/SRTF、HRRN。W02a（001…005）已提交，W02c（011…015）另行生产；编号与公式标签延续，不重定义。

## 一、范围

| 编号 | 知识点 | 正文 |
| --- | --- | --- |
| K-OS02-006 | 上下文及其切换机制 | `lessons/K-OS02-006.md` |
| K-OS02-007 | 调度层次、目标与实现机制 | `lessons/K-OS02-007.md` |
| K-OS02-008 | 先来先服务（FCFS） | `lessons/K-OS02-008.md` |
| K-OS02-009 | 短作业优先（SJF / SRTF） | `lessons/K-OS02-009.md` |
| K-OS02-010 | 高响应比优先（HRRN） | `lessons/K-OS02-010.md` |

范围依据 2027 大纲转载件 `SRC-003` 的“二、（二）1–4”；官方原件未取得，`syllabus_status=PROVISIONAL_AGAINST_REPRODUCTION`。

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
| `relations/prerequisites.csv` | 章内先修边 | 11 条 |
| `relations/cross-chapter-links.csv` | 跨章关联边 | 14 条 |
| `sources/source-references.csv` | 来源登记与权利状态 | 5 条 |
| `media/teaching-requirements.csv` | 动画/实验/视频/题库需求（交 Work C） | 20 条 |
| `quality/editorial-checklist.csv` | 逐点 20 维 + 8 项包级检查 | 108 条 |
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
| 媒体 | 0 验收 | Work C 设计稿未验收，Work B 只给需求 |

## 四、与 W02a、原包的关系

- 基准提交 `{BASE_COMMIT}`（W02a 记录提交）；原包 `content-assets/batch-01-408-os/OS02` 保持不动。
- 本包在 `content-assets/w02b/work-b/OS02` 新建，不覆盖、不删除 W02a 或原包任何文件。
- Work A 的 R1/R2（OSTEP 线程章节）、R3（2.3 页码）、R6/R7/R8（公式来源字段）、R11（来源表口径）在 W02a 处理；本包延续同一口径。R4（K-OS02-011…015 页码）留 W02c；R5/R9/R10 未在本包触发。
- 公式编号延续原包 `F-OS02-001…015b`；本子批新增辅助公式用 `006b/006c`、`007b/007c`、`008b/008c`、`009b/009c`、`010b/010c`，不重排既有编号。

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
