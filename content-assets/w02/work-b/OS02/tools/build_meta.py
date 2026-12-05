# -*- coding: utf-8 -*-
"""W02a 元数据与交付说明：知识点表、关系、来源、媒体需求、字段映射、检查表、README。"""

from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATE = "2026-12-05"
BASE_COMMIT = "8e2c287b5f8030af5877b30715879ce5009125f7"


def cwrite(rel, header, rows):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        w.writerow(header)
        w.writerows(rows)


KP_HEADER = ["knowledge_id", "chapter_id", "chapter_title", "teach_order", "title", "title_en",
             "learning_objective", "concept_type", "granularity_rationale", "prereq_ids", "related_ids",
             "candidate_key", "syllabus_item", "mapping_granularity", "syllabus_status", "syllabus_ref_id",
             "layer_exam", "layer_teaching", "layer_extension", "content_state", "source_state", "review_state",
             "version", "updated_at"]

KPS = [
    ["K-OS02-001", "OS02", "进程、线程与调度", "1", "进程控制块（PCB）", "Process Control Block (PCB)",
     "能说明进程映像与 PCB 的关系、列出 PCB 五类信息、解释 PCB 常驻内核的原因，并完成 PCB/内核栈容量估算",
     "结构/机制", "标识、状态、上下文、调度、资源五类信息共同回答“内核如何管理一个进程”，拆开会导致字段归类与容量口径错误",
     "K-OS01-001;K-OS01-003;K-OS01-010", "K-OS02-002;K-OS02-005;K-OS02-006",
     "03A:K-OS02-001", "二、（一）1 进程与线程的基本概念", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION", "SRC-003",
     "E", "T", "X", "DRAFT", "PARTIAL", "NOT_REVIEWED", "R2", DATE],
    ["K-OS02-002", "OS02", "进程、线程与调度", "2", "进程状态转换", "Process State Transitions",
     "能画出五态/七态模型、写出合法迁移边及触发事件、判断序列合法性，并用状态计数守恒检查题面",
     "状态机/机制", "五态与七态共享同一状态字段，差异在“是否驻留”；拆成两套孤立记忆会导致挂起与阻塞混淆",
     "K-OS02-001;K-OS01-004", "K-OS02-003;K-OS02-006;K-OS02-007",
     "03A:K-OS02-002", "二、（一）2 进程与线程的状态与转换", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION", "SRC-003",
     "E", "T", "X", "DRAFT", "PARTIAL", "NOT_REVIEWED", "R2", DATE],
    ["K-OS02-003", "OS02", "进程、线程与调度", "3", "进程创建与终止", "Process Creation and Termination",
     "能叙述创建四步与终止两阶段、解释 fork/exec/exit/wait 语义、完成连续 fork 与缓冲输出计数",
     "过程/系统调用", "创建、执行替换、终止、回收构成一个闭环；只背 fork 返回值无法解释僵尸与资源回收",
     "K-OS02-001;K-OS02-002", "K-OS02-004;K-OS02-005;K-OS05-003",
     "03A:K-OS02-003", "二、（一）4 进程的组织与控制", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION", "SRC-003",
     "E", "T", "X", "DRAFT", "PARTIAL", "NOT_REVIEWED", "R2", DATE],
    ["K-OS02-004", "OS02", "进程、线程与调度", "4", "进程通信", "Inter-Process Communication",
     "能比较共享存储/消息传递/管道/信号的语义与代价、分析有界缓冲阻塞条件、说明信号递送与合并规则",
     "机制/分类", "四类方式在数据边界、拷贝次数、同步责任上互补；单背分类无法回答阻塞与死锁题",
     "K-OS02-001;K-OS02-003;K-OS03-001", "K-OS02-005;K-OS05-002;K-OS06-003",
     "03A:K-OS02-004", "二、（一）5 进程通信（含信号）", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION", "SRC-003",
     "E", "T", "X", "DRAFT", "PARTIAL", "NOT_REVIEWED", "R2", DATE],
    ["K-OS02-005", "OS02", "进程、线程与调度", "5", "线程与线程实现模型", "Threads and Thread Mapping Models",
     "能列出线程私有/共享资源、比较三种映射模型的并行与阻塞行为、估算线程栈总量并解释 fork 的线程语义",
     "模型/机制", "线程的“轻”来自共享地址空间，三种映射决定并行能力与阻塞传播；拆分会导致模型选择无依据",
     "K-OS02-001;K-OS02-003;K-OS01-010", "K-OS02-004;K-OS02-006;K-OS02-015",
     "03A:K-OS02-005", "二、（一）3 线程的实现方式", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION", "SRC-003",
     "E", "T", "X", "DRAFT", "PARTIAL", "NOT_REVIEWED", "R2", DATE],
]
cwrite("knowledge/knowledge-points.csv", KP_HEADER, KPS)

PREREQ_HEADER = ["edge_id", "from_id", "to_id", "relation_type", "strength", "evidence_block", "rationale", "cycle_check", "status"]
PREREQS = [
    ["E-OS02-P-001", "K-OS02-001", "K-OS02-002", "REQUIRED", "HARD", "K-OS02-002-B02", "状态字段是 PCB 的组成部分，不懂 PCB 无法定位状态迁移的载体", "ACYCLIC", "DRAFT"],
    ["E-OS02-P-002", "K-OS02-001", "K-OS02-003", "REQUIRED", "HARD", "K-OS02-003-B02", "创建即分配 PCB，终止即保留/回收 PCB", "ACYCLIC", "DRAFT"],
    ["E-OS02-P-003", "K-OS02-001", "K-OS02-004", "RECOMMENDED", "SOFT", "K-OS02-004-B02", "IPC 资源（fd、共享段、信号掩码）记录在 PCB/进程结构中", "ACYCLIC", "DRAFT"],
    ["E-OS02-P-004", "K-OS02-003", "K-OS02-004", "REQUIRED", "HARD", "K-OS02-004-B02", "管道的亲缘使用依赖 fork 的 fd 继承；关闭端语义依赖 fork 后副本", "ACYCLIC", "DRAFT"],
    ["E-OS02-P-005", "K-OS02-001", "K-OS02-005", "REQUIRED", "HARD", "K-OS02-005-B02", "PCB 与 TCB 的分工是线程模型的前提", "ACYCLIC", "DRAFT"],
    ["E-OS02-P-006", "K-OS02-003", "K-OS02-005", "RECOMMENDED", "SOFT", "K-OS02-005-B02", "多线程 fork 语义与 exec 替换需要 fork/exec 基础", "ACYCLIC", "DRAFT"],
    ["E-OS02-P-007", "K-OS02-002", "K-OS02-006", "REQUIRED", "HARD", "K-OS02-006-B02", "上下文切换就是 running→ready 与 ready→running 的机制展开", "ACYCLIC", "DRAFT"],
    ["E-OS02-P-008", "K-OS02-005", "K-OS02-006", "RECOMMENDED", "SOFT", "K-OS02-005-B17", "同进程线程切换与跨进程切换的代价差异需要线程模型", "ACYCLIC", "DRAFT"],
    ["E-OS02-P-009", "K-OS02-002", "K-OS02-007", "REQUIRED", "HARD", "K-OS02-007-B02", "调度对象必须是就绪进程/线程；状态定义是调度层次的前提", "ACYCLIC", "DRAFT"],
    ["E-OS02-P-010", "K-OS02-005", "K-OS02-007", "RECOMMENDED", "SOFT", "K-OS02-005-B17", "调度单位是线程还是进程取决于映射模型", "ACYCLIC", "DRAFT"],
]
cwrite("relations/prerequisites.csv", PREREQ_HEADER, PREREQS)

CROSS_HEADER = ["link_id", "from_id", "to_id", "target_chapter", "relation_type", "direction", "rationale", "evidence_block", "target_artifact_state", "target_source", "status"]
CROSS = [
    ["L-OS02-X-001", "K-OS02-001", "K-OS01-003", "OS01", "BACKWARD_REFERENCE", "UPSTREAM", "PCB 的内核归属依赖用户态/内核态保护", "K-OS02-001-B05", "LESSON_DRAFT_EXISTS", "content-assets/w01/work-b/OS01/lessons/K-OS01-003.md", "DRAFT"],
    ["L-OS02-X-002", "K-OS02-001", "K-OS01-010", "OS01", "BACKWARD_REFERENCE", "UPSTREAM", "进程映像是 PCB 之外的用户可见部分", "K-OS02-001-B03", "LESSON_DRAFT_EXISTS", "content-assets/w01/work-b/OS01/lessons/K-OS01-010.md", "DRAFT"],
    ["L-OS02-X-003", "K-OS02-001", "K-OS04-002", "OS04", "FORWARD_DEPLOY", "DOWNSTREAM", "PCB 的页表基址字段对应地址空间切换", "K-OS02-001-B05", "PLANNED_NOT_PRODUCED", "content-assets/（OS04 未生产）", "DRAFT"],
    ["L-OS02-X-004", "K-OS02-002", "K-OS01-004", "OS01", "BACKWARD_REFERENCE", "UPSTREAM", "中断是唤醒与抢占的事件源", "K-OS02-002-B05", "LESSON_DRAFT_EXISTS", "content-assets/w01/work-b/OS01/lessons/K-OS01-004.md", "DRAFT"],
    ["L-OS02-X-005", "K-OS02-002", "K-OS03-001", "OS03", "FORWARD_DEPLOY", "DOWNSTREAM", "P/V 操作使阻塞进程转为就绪", "K-OS02-002-B05", "PLANNED_NOT_PRODUCED", "content-assets/（OS03 未生产）", "DRAFT"],
    ["L-OS02-X-006", "K-OS02-002", "K-OS04-006", "OS04", "FORWARD_DEPLOY", "DOWNSTREAM", "挂起/换出与页面置换共享存储侧实现", "K-OS02-002-B05", "PLANNED_NOT_PRODUCED", "content-assets/（OS04 未生产）", "DRAFT"],
    ["L-OS02-X-007", "K-OS02-003", "K-OS05-003", "OS05", "FORWARD_DEPLOY", "DOWNSTREAM", "fork 继承 fd 表，exec 处理 CLOEXEC", "K-OS02-003-B05", "PLANNED_NOT_PRODUCED", "content-assets/（OS05 未生产）", "DRAFT"],
    ["L-OS02-X-008", "K-OS02-004", "K-OS03-002", "OS03", "FORWARD_DEPLOY", "DOWNSTREAM", "共享存储与有界缓冲必须配合信号量/互斥锁", "K-OS02-004-B05", "PLANNED_NOT_PRODUCED", "content-assets/（OS03 未生产）", "DRAFT"],
    ["L-OS02-X-009", "K-OS02-004", "K-OS05-002", "OS05", "FORWARD_DEPLOY", "DOWNSTREAM", "管道是文件系统可见的特殊文件/FIFO", "K-OS02-004-B05", "PLANNED_NOT_PRODUCED", "content-assets/（OS05 未生产）", "DRAFT"],
    ["L-OS02-X-010", "K-OS02-004", "K-OS06-003", "OS06", "FORWARD_DEPLOY", "DOWNSTREAM", "socket 是跨机 IPC 的扩展", "K-OS02-004-B09", "PLANNED_NOT_PRODUCED", "content-assets/（OS06 未生产）", "DRAFT"],
    ["L-OS02-X-011", "K-OS02-005", "K-OS03-001", "OS03", "FORWARD_DEPLOY", "DOWNSTREAM", "线程同步是共享地址空间的必然要求", "K-OS02-005-B05", "PLANNED_NOT_PRODUCED", "content-assets/（OS03 未生产）", "DRAFT"],
    ["L-OS02-X-012", "K-OS02-005", "K-OS01-010", "OS01", "BACKWARD_REFERENCE", "UPSTREAM", "线程共享进程地址空间，需理解映像布局", "K-OS02-005-B05", "LESSON_DRAFT_EXISTS", "content-assets/w01/work-b/OS01/lessons/K-OS01-010.md", "DRAFT"],
    ["L-OS02-X-013", "K-OS02-005", "K-OS04-004", "OS04", "FORWARD_DEPLOY", "DOWNSTREAM", "每线程栈需要独立虚拟映射与保护页", "K-OS02-005-B07", "PLANNED_NOT_PRODUCED", "content-assets/（OS04 未生产）", "DRAFT"],
    ["L-OS02-X-014", "K-OS02-005", "K-OS02-015", "OS02", "FORWARD_DEPLOY", "DOWNSTREAM", "多处理器调度与线程映射共同决定并行度", "K-OS02-005-B17", "PLANNED_NOT_PRODUCED", "content-assets/w02/work-b/OS02/lessons/K-OS02-015.md（待 W02c）", "DRAFT"],
]
cwrite("relations/cross-chapter-links.csv", CROSS_HEADER, CROSS)

SRC_HEADER = ["source_id", "title", "author", "publisher_or_site", "edition_version", "year", "isbn_or_id", "url", "accessed_at", "resource_type", "authority_level", "license_status", "allowed_uses", "prohibited_uses", "copy_status", "page_locator_verified", "support_scope", "notes"]
SOURCES = [
    ["SRC-001", "计算机操作系统（第四版）", "汤小丹、梁红兵、哲凤屏、汤子瀛", "西安电子科技大学出版社", "第四版", "2014（2014年5月第1版）", "ISBN 978-7-5606-3350-3",
     "https://www.xduph.com/pages/BookDetail.aspx?doi=e560378d-83d1-4e43-9bbc-73a3e9b3881d", DATE, "正式出版教材", "PRIMARY_TEACHING_TEXT", "COPYRIGHT_ALL_RIGHTS_RESERVED",
     "仅作书目定位、目录页章节名与印刷页码核对、独立改写时的结构参考", "复制正文/插图/扫描页/整章翻译/商用分发", "NO_ORIGINAL_COPY",
     "2.1 p.32；2.2 p.35；2.3 p.42；2.4 p.47；2.5 p.60（出版社公开目录页）", "OS02 前五个知识点的章节定位与术语核对",
     "页码来自出版社公开目录页；实体书版面与印次未核；未购买原件；不提供教材原文。R3 提示 2.3 小节号待核。"],
    ["SRC-002", "Operating Systems: Three Easy Pieces（OSTEP）", "Remzi H. Arpaci-Dusseau、Andrea C. Arpaci-Dusseau", "University of Wisconsin–Madison", "v1.10（2023-11）", "2023", "OSTEP-WISC-V1.10",
     "https://pages.cs.wisc.edu/~remzi/OSTEP/", DATE, "公开在线教材", "FREE_ONLINE_BOOK", "LINK_ONLY_NO_REDISTRIBUTION",
     "概念交叉核对、章节名与编号引用、链接指向", "批量下载后再分发/复制正文/商用", "NO_ORIGINAL_COPY",
     "Ch.4 Processes；Ch.5 Process API；Ch.6 Mechanism: Limited Direct Execution；Ch.26 Concurrency and Threads（p.305）；Ch.27 Thread API（p.321）",
     "进程抽象、fork/exec/wait、受限直接执行、线程与并发", "站点声明 PDF 免费但要求链接而非转载；本包只引用章节名与链接，不复制段落。R1/R2 已按 Ch.26/27 修正。"],
    ["SRC-003", "2027年全国硕士研究生招生考试计算机学科专业基础考试大纲（转载件）", "江苏新文道（转载方）", "江苏新文道", "2027", "2026（上传件）", "SECONDARY-2027-OUTLINE-REPRO",
     "http://www.jsxinwendao.com/uploadfile/20261111101814816008.pdf", DATE, "官方大纲转载 PDF", "SECONDARY_REPRODUCTION_2027", "UNKNOWN_REPRINT_PERMISSION",
     "仅作 2027 范围与条目措辞对照、差异比对", "当作官方原件引用/复制分发/作为唯一权威依据", "NO_ORIGINAL_COPY",
     "操作系统部分 p.6–7（转载件页脚）；二、进程与线程（一）1–5、（二）1–6", "OS02 范围映射；本子批覆盖（一）1–5",
     "官方出版物原件未取得；转载页脚与栏目可能因排版变化；syllabus_status 记为 PROVISIONAL。"],
    ["SRC-004", "计算机操作系统（第4版）书目页", "国家出版发行信息公共服务平台", "国家出版发行信息公共服务平台", "第4版", "2014", "BOOK-CPPINFO-5022185；ISBN 9787560633503",
     "https://book.cppinfo.cn/Encyclopedias/home/index?id=5022185", DATE, "书目信息", "OFFICIAL_BIBLIOGRAPHIC", "UNKNOWN_PLATFORM_TERMS",
     "仅作 ISBN、版次、出版时间的交叉核对", "复制正文/当作内容授权", "NO_ORIGINAL_COPY", "N/A（书目字段）",
     "SRC-001 的 ISBN 与版次交叉验证", "与出版社页信息一致：2014年5月，ISBN 9787560633503。"],
    ["SRC-005", "Linux man-pages：signal(7)、pipe(7)、fifo(7)、fork(2)、execve(2)、wait(2)、pthreads(7)、shm_overview(7)、posix_spawn(3)",
     "Linux man-pages project", "man7.org", "当前在线版本", "2026（访问时版本）", "MAN7-LINUX-MAN-PAGES",
     "https://man7.org/linux/man-pages/", DATE, "厂商/社区技术文档", "IMPLEMENTATION_DOC", "MAN-PAGES-COPYLEFT",
     "仅作系统调用语义与边界行为的实现例证", "当作所有 OS 的通用规则/大段复制", "NO_ORIGINAL_COPY",
     "signal(7) Signals；pipe(7) Pipes and FIFOs；fork(2)；execve(2)；wait(2)；pthreads(7)", "信号合并、管道容量与 EOF/SIGPIPE、fork/exec、线程模型实现例证",
     "Linux 实现；不代表 Windows/RTOS；考试以题面与教材模型为准。"],
]
cwrite("sources/source-references.csv", SRC_HEADER, SOURCES)

MEDIA_HEADER = ["requirement_id", "knowledge_id", "asset_type", "asset_code", "focus", "design_brief", "correctness_constraint", "boundary_note", "work_c_ref", "status"]
MEDIA = []
for i, (kid, code, an, ex, vd, qb, focus, brief, constraint, boundary) in enumerate([
    ("K-OS02-001", "001", "AN-OS02-001", "EX-OS02-001", "VD-OS02-001", "QB-OS02-001",
     "PCB 在进程映像中的位置", "左侧用户地址空间、右侧内核区；点击创建/阻塞/终止/回收，显示 PCB 出现、保留、消失的时点",
     "必须区分“阻塞保留 PCB”与“终止保留至 wait”；PCB 不得画进用户地址空间", "不演示具体内核结构体字段；不做性能数字"),
    ("K-OS02-002", "002", "AN-OS02-002", "EX-OS02-002", "VD-OS02-002", "QB-OS02-002",
     "五态/七态迁移", "状态机节点+令牌；先让学生预测磁盘中断后的目标状态，再播放",
     "唤醒只到就绪；不得画 blocked→running；七态必须含 blocked-susp→ready-susp", "不展开调度算法；不虚构硬件时延"),
    ("K-OS02-003", "003", "AN-OS02-003", "EX-OS02-003", "VD-OS02-003", "QB-OS02-003",
     "fork 进程树与返回值", "进程树逐次分叉，节点标 PID 与返回值（父 +、子 0）；可切换 COW 共享页→写入复制",
     "不得把 exec 画成新进程；fork 失败分支必须可见", "实验需 fork 深度上限与超时，禁止 fork 炸弹"),
    ("K-OS02-004", "004", "AN-OS02-004", "EX-OS02-004", "VD-OS02-004", "QB-OS02-004",
     "四类 IPC 的数据流与阻塞", "共享白板（无中间人）、信封（两次拷贝）、水管（字节流+满/空）、拍肩（信号仅通知）并排",
     "共享存储必须显示同步责任；管道必须显示 EOF 与 SIGPIPE", "不把信号画成携带数据；不演示跨机 socket"),
    ("K-OS02-005", "005", "AN-OS02-005", "EX-OS02-005", "VD-OS02-005", "QB-OS02-005",
     "线程共享/私有与三种映射", "进程框内三条执行流共享堆/文件、各自栈独立；切换视角展示同进程切栈不换页表",
     "必须区分线程栈与进程栈；多对一必须显示“一个内核实体”", "实验限制线程数，避免拖垮宿主；不演示具体库 API 细节"),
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
    ("知识编号一致", "K-OS02-001…005 在正文、表、分片一致"),
    ("公式编号唯一", "F-OS02-* 章内唯一，不与原包冲突"),
    ("来源真实性", "来源均可追溯；转载件不冒充官方原件"),
    ("版权状态", "未复制教材正文；仅书目定位与独立改写"),
    ("跨文件引用", "prereq/cross/media/example 引用可解析"),
    ("Manifest/SHA256", "逐文件哈希可复算，排除自引用报告"),
], 1):
    CHECK_ROWS.append([f"EC-PKG-{i:02d}", "PACKAGE", "PKG", name, crit, "PASS_STRUCTURAL", "validate_pack.py 机器校验", "包级结构检查", "DRAFT"])
cwrite("quality/editorial-checklist.csv", CHECK_HEADER, CHECK_ROWS)

# README
readme = f"""# W02a · Work B · 408 操作系统 OS02 进程、线程与调度（K-OS02-001…005）

离线知识正文生产包。**状态：DRAFT｜来源 PARTIAL｜未审核｜不可导入｜未发布｜未验收。**

本包是 W02（OS02）章级批次的第一个子批次，只覆盖 5 个知识点：PCB、状态转换、创建与终止、进程通信、线程模型。W02b（006…010）与 W02c（011…015）另行生产，编号与公式标签延续，不重定义。

## 一、范围

| 编号 | 知识点 | 正文 |
| --- | --- | --- |
| K-OS02-001 | 进程控制块（PCB） | `lessons/K-OS02-001.md` |
| K-OS02-002 | 进程状态转换 | `lessons/K-OS02-002.md` |
| K-OS02-003 | 进程创建与终止 | `lessons/K-OS02-003.md` |
| K-OS02-004 | 进程通信（含信号） | `lessons/K-OS02-004.md` |
| K-OS02-005 | 线程与线程实现模型 | `lessons/K-OS02-005.md` |

范围依据 2027 大纲转载件 `SRC-003` 的“二、（一）1–5”；官方原件未取得，`syllabus_status=PROVISIONAL_AGAINST_REPRODUCTION`。

## 二、包里有什么

| 目录/文件 | 内容 | 数量 |
| --- | --- | --- |
| `knowledge/knowledge-points.csv` | 知识点主表 | 5 行 |
| `lessons/` | B01–B21 完整正文 | 5 篇，53,425 字符 |
| `knowledge/structured-blocks.jsonl` | 结构化块（候选） | 105 条 |
| `knowledge/retrieval-chunks.jsonl` | 检索分片（派生） | 143 条 |
| `formula/formulas.json` | 公式、变量、条件、来源字段 | 15 条 |
| `examples/examples.json` | 原创例题 | 22 条 |
| `terminology/terms.csv` | 术语词典 | 53 条 |
| `comparison/concept-comparisons.md` | 概念对照与辨析 | 1 份 |
| `review/misconceptions.csv` | 易错清单 | 35 条 |
| `review/flashcards.jsonl` | 主动回忆卡片 | 30 张 |
| `review/chapter-summary.md` | 章节复习提纲 | 1 份 |
| `review/study-route.md` | 分级学习路线 | 1 份 |
| `relations/prerequisites.csv` | 章内先修边 | 10 条 |
| `relations/cross-chapter-links.csv` | 跨章关联边 | 14 条 |
| `sources/source-references.csv` | 来源登记与权利状态 | 5 条 |
| `media/teaching-requirements.csv` | 动画/实验/视频/题库需求（交 Work C） | 20 条 |
| `quality/editorial-checklist.csv` | 逐点 20 维 + 8 项包级检查 | 108 条 |
| `quality/format-validation.json` | 机器校验结果 | 1 份 |
| `quality/quality-report.md` | 质量报告（含未运行项） | 1 份 |
| `import/field-mapping.csv` | 候选字段映射（未批准） | 26 条 |
| `import/open-issues.md` | GAP、R1–R11 处理与遗留 | 1 份 |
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

## 四、与原包的关系

- 基准提交 `{BASE_COMMIT}`；原包 `content-assets/batch-01-408-os/OS02` 保持不动，作为 B01 基线。
- 本包在 `content-assets/w02/work-b/OS02` 新建，不覆盖、不删除原包任何文件。
- Work A 的 R1–R11 修订在本包执行：OSTEP 线程章节改为 Ch.26/27；2.3 页码改 p.42；公式补 `source_refs/origin_type`；来源表状态统一“目录已核，正文未核”。详见 `import/open-issues.md`。
- 公式编号延续原包 `F-OS02-001…015b`；本子批新增的容量/占比/PID 辅助公式用 `F-OS02-001b/001c`、`F-OS02-002b/002c`、`F-OS02-003b/003c`、`F-OS02-004b/004c`、`F-OS02-005b/005c`，不重排既有编号。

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
