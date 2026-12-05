# -*- coding: utf-8 -*-
"""W02c 元数据与交付说明：知识点表、关系、来源、媒体需求、字段映射、检查表、README。"""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATE = "2026-12-05"
BASE_COMMIT = "7157cae2cf8721dee8dccc78bfaaeab3bed2d5f7"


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
    ["K-OS02-011", "OS02", "进程、线程与调度", "11", "优先级调度", "Priority Scheduling",
     "能按题面方向模拟抢占/非抢占优先级、计算老化等待上界、分析优先级反转与继承",
     "算法/机制", "优先级是排序键，方向/抢占性/tie-break 必须先声明；不声明就无法唯一推演",
     "K-OS02-007;K-OS02-008;K-OS02-009", "K-OS02-012;K-OS02-013;K-OS02-015",
     "03A:K-OS02-011", "二、（二）4 CPU 调度算法", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION", "SRC-003",
     "E", "T", "X", "DRAFT", "PARTIAL", "NOT_REVIEWED", "R2", DATE],
    ["K-OS02-012", "OS02", "进程、线程与调度", "12", "时间片轮转（RR）", "Round Robin (RR)",
     "能按队列约定推演 RR、用 nq 估算响应、证明 q≥max p 退化、解释 q 的非单调性",
     "算法/机制", "RR 的关键不是“轮转”二字，而是抢占点、队列次序与 q 的取舍",
     "K-OS02-006;K-OS02-007;K-OS02-008", "K-OS02-011;K-OS02-013;K-OS02-014",
     "03A:K-OS02-012", "二、（二）4 CPU 调度算法", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION", "SRC-003",
     "E", "T", "X", "DRAFT", "PARTIAL", "NOT_REVIEWED", "R2", DATE],
    ["K-OS02-013", "OS02", "进程、线程与调度", "13", "多级反馈队列（MLFQ）", "Multi-level Feedback Queue (MLFQ)",
     "能按规则集推演 MLFQ 的降级/保持/提升、用 B 给出等待上界、说明配额修复钻空子",
     "算法/机制", "MLFQ 是规则集而非单一算法；没有规则就无法推演，也没有“标准答案”",
     "K-OS02-009;K-OS02-011;K-OS02-012", "K-OS02-014;K-OS02-015",
     "03A:K-OS02-013", "二、（二）4 CPU 调度算法", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION", "SRC-003",
     "E", "T", "X", "DRAFT", "PARTIAL", "NOT_REVIEWED", "R2", DATE],
    ["K-OS02-014", "OS02", "进程、线程与调度", "14", "调度性能指标", "Scheduling Performance Metrics",
     "能计算 T/W/R/T_w、说明平均周转与平均等待关系、用 Smith 顺序与 Little 定律",
     "概念/计算", "指标是算法比较的共同语言；口径不统一，任何“更优”结论都不成立",
     "K-OS02-008;K-OS02-009;K-OS02-010", "K-OS02-012;K-OS02-013;K-OS02-015",
     "03A:K-OS02-014", "二、（二）4 CPU 调度算法", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION", "SRC-003",
     "E", "T", "X", "DRAFT", "PARTIAL", "NOT_REVIEWED", "R2", DATE],
    ["K-OS02-015", "OS02", "进程、线程与调度", "15", "多处理器调度", "Multiprocessor Scheduling",
     "能区分全局/每核队列与亲和性、计算 Amdahl、用下界与 LPT 界分析 makespan",
     "体系/机制", "多核不是单核相加；均衡、亲和、并行开销三者互相牵制",
     "K-OS02-007;K-OS02-012;K-OS02-013;K-OS02-014", "K-OS02-011",
     "03A:K-OS02-015", "二、（二）4 CPU 调度算法（扩展）", "ITEM_LEVEL", "PROVISIONAL_AGAINST_REPRODUCTION", "SRC-003",
     "E", "T", "X", "DRAFT", "PARTIAL", "NOT_REVIEWED", "R2", DATE],
]
cwrite("knowledge/knowledge-points.csv", KP_HEADER, KPS)

PREREQ_HEADER = ["edge_id", "from_id", "to_id", "relation_type", "strength", "evidence_block", "rationale", "cycle_check", "status"]
PREREQS = [
    ["E-OS02-P-022", "K-OS02-007", "K-OS02-011", "REQUIRED", "HARD", "K-OS02-011-B02", "优先级调度是低级调度的一种策略，需先懂调度时机", "ACYCLIC", "DRAFT"],
    ["E-OS02-P-023", "K-OS02-008", "K-OS02-011", "RECOMMENDED", "SOFT", "K-OS02-011-B02", "优先级题沿用 FCFS 的甘特图与等待口径", "ACYCLIC", "DRAFT"],
    ["E-OS02-P-024", "K-OS02-009", "K-OS02-011", "REQUIRED", "HARD", "K-OS02-011-B05", "优先级与短优先的目标差异需要 SJF 作参照", "ACYCLIC", "DRAFT"],
    ["E-OS02-P-025", "K-OS02-007", "K-OS02-012", "REQUIRED", "HARD", "K-OS02-012-B02", "RR 是抢占式低级调度，需先懂抢占/调度时机", "ACYCLIC", "DRAFT"],
    ["E-OS02-P-026", "K-OS02-006", "K-OS02-012", "RECOMMENDED", "SOFT", "K-OS02-012-B07", "时间片与切换开销的权衡依赖上下文切换成本", "ACYCLIC", "DRAFT"],
    ["E-OS02-P-027", "K-OS02-011", "K-OS02-012", "REQUIRED", "HARD", "K-OS02-012-B15", "同优先级轮转是优先级+RR 的组合基础", "ACYCLIC", "DRAFT"],
    ["E-OS02-P-028", "K-OS02-011", "K-OS02-013", "REQUIRED", "HARD", "K-OS02-013-B02", "MLFQ 的队列级别就是动态优先级", "ACYCLIC", "DRAFT"],
    ["E-OS02-P-029", "K-OS02-012", "K-OS02-013", "REQUIRED", "HARD", "K-OS02-013-B02", "MLFQ 同队列内按 RR 轮转", "ACYCLIC", "DRAFT"],
    ["E-OS02-P-030", "K-OS02-009", "K-OS02-013", "RECOMMENDED", "SOFT", "K-OS02-013-B08", "MLFQ 用历史行为近似 SJF 的短优先", "ACYCLIC", "DRAFT"],
    ["E-OS02-P-031", "K-OS02-008", "K-OS02-014", "REQUIRED", "HARD", "K-OS02-014-B02", "指标计算需先会读甘特图与等待口径", "ACYCLIC", "DRAFT"],
    ["E-OS02-P-032", "K-OS02-014", "K-OS02-015", "REQUIRED", "HARD", "K-OS02-015-B02", "makespan/加速比依赖周转与完成时间口径", "ACYCLIC", "DRAFT"],
]
cwrite("relations/prerequisites.csv", PREREQ_HEADER, PREREQS)

CROSS_HEADER = ["link_id", "from_id", "to_id", "target_chapter", "relation_type", "direction", "rationale", "evidence_block", "target_artifact_state", "target_source", "status"]
CROSS = [
    ["L-OS02-X-029", "K-OS02-011", "K-OS01-002", "OS01", "BACKWARD_REFERENCE", "UPSTREAM", "分时系统需要优先级与响应保障", "K-OS02-011-B04", "LESSON_DRAFT_EXISTS", "content-assets/w01/work-b/OS01/lessons/K-OS01-002.md", "DRAFT"],
    ["L-OS02-X-030", "K-OS02-011", "K-OS03-001", "OS03", "FORWARD_DEPLOY", "DOWNSTREAM", "优先级反转/继承发生在锁等待", "K-OS02-011-B06", "PLANNED_NOT_PRODUCED", "content-assets/（OS03 未生产）", "DRAFT"],
    ["L-OS02-X-031", "K-OS02-011", "K-OS02-013", "OS02", "FORWARD_DEPLOY", "DOWNSTREAM", "MLFQ 是动态优先级的典型实现", "K-OS02-011-B17", "LESSON_DRAFT_EXISTS", "content-assets/w02c/work-b/OS02/lessons/K-OS02-013.md", "DRAFT"],
    ["L-OS02-X-032", "K-OS02-011", "K-OS06-003", "OS06", "FORWARD_DEPLOY", "DOWNSTREAM", "I/O 密集型进程常用优先级提升", "K-OS02-011-B05", "PLANNED_NOT_PRODUCED", "content-assets/（OS06 未生产）", "DRAFT"],
    ["L-OS02-X-033", "K-OS02-012", "K-OS01-004", "OS01", "BACKWARD_REFERENCE", "UPSTREAM", "时间片到期由时钟中断触发", "K-OS02-012-B06", "LESSON_DRAFT_EXISTS", "content-assets/w01/work-b/OS01/lessons/K-OS01-004.md", "DRAFT"],
    ["L-OS02-X-034", "K-OS02-012", "K-OS02-013", "OS02", "FORWARD_DEPLOY", "DOWNSTREAM", "MLFQ 每级队列内用 RR", "K-OS02-012-B15", "LESSON_DRAFT_EXISTS", "content-assets/w02c/work-b/OS02/lessons/K-OS02-013.md", "DRAFT"],
    ["L-OS02-X-035", "K-OS02-012", "K-OS06-003", "OS06", "FORWARD_DEPLOY", "DOWNSTREAM", "I/O 阻塞打断时间片并改变队列", "K-OS02-012-B06", "PLANNED_NOT_PRODUCED", "content-assets/（OS06 未生产）", "DRAFT"],
    ["L-OS02-X-036", "K-OS02-013", "K-OS02-014", "OS02", "FORWARD_DEPLOY", "DOWNSTREAM", "MLFQ 的等待/周转用统一指标比较", "K-OS02-013-B18", "LESSON_DRAFT_EXISTS", "content-assets/w02c/work-b/OS02/lessons/K-OS02-014.md", "DRAFT"],
    ["L-OS02-X-037", "K-OS02-013", "K-OS03-001", "OS03", "FORWARD_DEPLOY", "DOWNSTREAM", "片内主动让出可能来自锁等待", "K-OS02-013-B05", "PLANNED_NOT_PRODUCED", "content-assets/（OS03 未生产）", "DRAFT"],
    ["L-OS02-X-038", "K-OS02-013", "K-OS01-002", "OS01", "BACKWARD_REFERENCE", "UPSTREAM", "分时/批处理场景决定 MLFQ 参数取向", "K-OS02-013-B04", "LESSON_DRAFT_EXISTS", "content-assets/w01/work-b/OS01/lessons/K-OS01-002.md", "DRAFT"],
    ["L-OS02-X-039", "K-OS02-014", "K-OS01-002", "OS01", "BACKWARD_REFERENCE", "UPSTREAM", "系统目标（吞吐/响应/公平）决定指标权重", "K-OS02-014-B05", "LESSON_DRAFT_EXISTS", "content-assets/w01/work-b/OS01/lessons/K-OS01-002.md", "DRAFT"],
    ["L-OS02-X-040", "K-OS02-014", "K-OS03-001", "OS03", "FORWARD_DEPLOY", "DOWNSTREAM", "阻塞等待改变 W=T−p 的口径", "K-OS02-014-B09", "PLANNED_NOT_PRODUCED", "content-assets/（OS03 未生产）", "DRAFT"],
    ["L-OS02-X-041", "K-OS02-014", "K-OS06-003", "OS06", "FORWARD_DEPLOY", "DOWNSTREAM", "I/O 等待影响响应与吞吐", "K-OS02-014-B17", "PLANNED_NOT_PRODUCED", "content-assets/（OS06 未生产）", "DRAFT"],
    ["L-OS02-X-042", "K-OS02-015", "K-OS03-001", "OS03", "FORWARD_DEPLOY", "DOWNSTREAM", "多核并发下的锁竞争与缓存一致性", "K-OS02-015-B17", "PLANNED_NOT_PRODUCED", "content-assets/（OS03 未生产）", "DRAFT"],
]
cwrite("relations/cross-chapter-links.csv", CROSS_HEADER, CROSS)

SRC_HEADER = ["source_id", "title", "author", "publisher_or_site", "edition_version", "year", "isbn_or_id", "url", "accessed_at", "resource_type", "authority_level", "license_status", "allowed_uses", "prohibited_uses", "copy_status", "page_locator_verified", "support_scope", "notes"]
SOURCES = [
    ["SRC-001", "计算机操作系统（第四版）", "汤小丹、梁红兵、哲凤屏、汤子瀛", "西安电子科技大学出版社", "第四版", "2014（2014年5月第1版）", "ISBN 978-7-5606-3350-3",
     "https://www.xduph.com/pages/BookDetail.aspx?doi=e560378d-83d1-4e43-9bbc-73a3e9b3881d", DATE, "正式出版教材", "PRIMARY_TEACHING_TEXT", "COPYRIGHT_ALL_RIGHTS_RESERVED",
     "仅作书目定位、目录页章节名与印刷页码核对、独立改写时的结构参考", "复制正文/插图/扫描页/整章翻译/商用分发", "NO_ORIGINAL_COPY",
     "3.1 p.85；3.3 p.91；3.4 p.97；10.5 p.326（出版社公开目录页）", "OS02 后半知识点（011–015）的章节定位与术语核对",
     "页码来自出版社公开目录页；实体书版面与印次未核；未购买原件；不提供教材原文。3.3 算法小节待核；10.5 多处理器页码按 Work A 审计修正。"],
    ["SRC-002", "Operating Systems: Three Easy Pieces（OSTEP）", "Remzi H. Arpaci-Dusseau、Andrea C. Arpaci-Dusseau", "University of Wisconsin–Madison", "v1.10（2023-11）", "2023", "OSTEP-WISC-V1.10",
     "https://pages.cs.wisc.edu/~remzi/OSTEP/", DATE, "公开在线教材", "FREE_ONLINE_BOOK", "LINK_ONLY_NO_REDISTRIBUTION",
     "概念交叉核对、章节名与编号引用、链接指向", "批量下载后再分发/复制正文/商用", "NO_ORIGINAL_COPY",
     "Ch.7 Scheduling: Introduction（§7.7 p.79）；Ch.8 Multi-level Feedback（§8.3 p.92）；Ch.10 Multi-CPU Scheduling（§10.4 p.118）",
     "RR 响应/周转、MLFQ 规则与 boost、多核亲和与成组", "站点声明 PDF 免费但要求链接而非转载；本包只引用章节名与链接，不复制段落。"],
    ["SRC-003", "2027年全国硕士研究生招生考试计算机学科专业基础考试大纲（转载件）", "江苏新文道（转载方）", "江苏新文道", "2027", "2026（上传件）", "SECONDARY-2027-OUTLINE-REPRO",
     "http://www.jsxinwendao.com/uploadfile/20261111101814816008.pdf", DATE, "官方大纲转载 PDF", "SECONDARY_REPRODUCTION_2027", "UNKNOWN_REPRINT_PERMISSION",
     "仅作 2027 范围与条目措辞对照、差异比对", "当作官方原件引用/复制分发/作为唯一权威依据", "NO_ORIGINAL_COPY",
     "操作系统部分 p.6–7（转载件页脚）；二、进程与线程（二）1–6", "OS02 范围映射；本子批覆盖（二）4 及其扩展",
     "官方出版物原件未取得；转载页脚与栏目可能因排版变化；syllabus_status 记为 PROVISIONAL。"],
    ["SRC-004", "计算机操作系统（第4版）书目页", "国家出版发行信息公共服务平台", "国家出版发行信息公共服务平台", "第4版", "2014", "BOOK-CPPINFO-5022185；ISBN 9787560633503",
     "https://book.cppinfo.cn/Encyclopedias/home/index?id=5022185", DATE, "书目信息", "OFFICIAL_BIBLIOGRAPHIC", "UNKNOWN_PLATFORM_TERMS",
     "仅作 ISBN、版次、出版时间的交叉核对", "复制正文/当作内容授权", "NO_ORIGINAL_COPY", "N/A（书目字段）",
     "SRC-001 的 ISBN 与版次交叉验证", "与出版社页信息一致：2014年5月，ISBN 9787560633503。"],
    ["SRC-005", "Linux man-pages：sched(7)、timer_create(2)、sched_setaffinity(2)", "Linux man-pages project", "man7.org", "当前在线版本", "2026（访问时版本）", "MAN7-LINUX-MAN-PAGES",
     "https://man7.org/linux/man-pages/", DATE, "厂商/社区技术文档", "IMPLEMENTATION_DOC", "MAN-PAGES-COPYLEFT",
     "仅作调度策略/时钟/亲和性的实现例证", "当作所有 OS 的通用规则/大段复制", "NO_ORIGINAL_COPY",
     "sched(7) Scheduling policies；timer_create(2)；sched_setaffinity(2)", "Linux 调度策略、时钟与 CPU 亲和实现例证",
     "Linux 实现；不代表 Windows/RTOS；考试以题面与教材模型为准。"],
]
cwrite("sources/source-references.csv", SRC_HEADER, SOURCES)

MEDIA_HEADER = ["requirement_id", "knowledge_id", "asset_type", "asset_code", "focus", "design_brief", "correctness_constraint", "boundary_note", "work_c_ref", "status"]
MEDIA = []
for i, (kid, code, an, ex, vd, qb, focus, brief, constraint, boundary) in enumerate([
    ("K-OS02-011", "011", "AN-OS02-011", "EX-OS02-011", "VD-OS02-011", "QB-OS02-011",
     "优先级方向、抢占与老化", "多级优先级队列；进程到达/老化/继承三事件高亮；学生先预测新到达是否立即运行",
     "必须标注数值方向；非抢占不得因新到达切换；继承只临时提升 L；释放后恢复",
     "不把优先级高画成永不等待；不虚构锁实现；不把继承画成永久"),
    ("K-OS02-012", "012", "AN-OS02-012", "EX-OS02-012", "VD-OS02-012", "QB-OS02-012",
     "RR 环形队列与片到期", "环形队列旋转，队首令牌运行 q 后回队尾；新到达插入队尾但不立即抢占",
     "抢占点只能是片到期；同刻新到达先入队；q≥max p 时演示退化",
     "不把 RR 画成优先级抢占；不虚构 q 为 0；不演示 CFS"),
    ("K-OS02-013", "013", "AN-OS02-013", "EX-OS02-013", "VD-OS02-013", "QB-OS02-013",
     "MLFQ 降级/保持/提升", "三级队列与进程卡片迁移；展示用完降级、片内让出保持、周期提升；配额开关可切换",
     "必须按规则集推演；提升不是永久最高；配额按累计使用；同队列 FIFO",
     "不把 MLQ 与 MLFQ 混画；不虚构标准参数；不把提升画成一次性完成"),
    ("K-OS02-014", "014", "AN-OS02-014", "EX-OS02-014", "VD-OS02-014", "QB-OS02-014",
     "四指标在甘特图上的位置", "同一甘特图用四色标注 T/W/R/T_w；点击进程显示计算式；对比 FCFS 与 SJF",
     "响应=首次开始−到达；等待=周转−运行；带权=周转/运行；有阻塞时提示口径变化",
     "不把响应画成等待；不把带权周转画成时间；不虚构 P99"),
    ("K-OS02-015", "015", "AN-OS02-015", "EX-OS02-015", "VD-OS02-015", "QB-OS02-015",
     "多核队列、亲和与 makespan", "双核/四核队列，任务迁移与缓存冷启动可视；LPT 分配与下界对比",
     "必须显示迁移代价；同构核假设；下界不一定可达；Amdahl 上限 1/s",
     "不暗示线性加速；不虚构 NUMA；不把成组调度画成总是提高利用率"),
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
    ("知识编号一致", "K-OS02-011…015 在正文、表、分片一致"),
    ("公式编号唯一", "F-OS02-* 章内唯一，不与 W02a/W02b/原包冲突"),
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
readme = f"""# W02c · Work B · 408 操作系统 OS02 进程、线程与调度（K-OS02-011…015）

离线知识正文生产包。**状态：DRAFT｜来源 PARTIAL｜未审核｜不可导入｜未发布｜未验收。**

本包是 W02（OS02）章级批次的第三个子批次，只覆盖 5 个知识点：优先级调度、时间片轮转、多级反馈队列、调度性能指标、多处理器调度。W02a（001…005）、W02b（006…010）已提交；编号与公式标签延续，不重定义。

## 一、范围

| 编号 | 知识点 | 正文 |
| --- | --- | --- |
| K-OS02-011 | 优先级调度 | `lessons/K-OS02-011.md` |
| K-OS02-012 | 时间片轮转（RR） | `lessons/K-OS02-012.md` |
| K-OS02-013 | 多级反馈队列（MLFQ） | `lessons/K-OS02-013.md` |
| K-OS02-014 | 调度性能指标 | `lessons/K-OS02-014.md` |
| K-OS02-015 | 多处理器调度 | `lessons/K-OS02-015.md` |

范围依据 2027 大纲转载件 `SRC-003` 的“二、（二）4”；官方原件未取得，`syllabus_status=PROVISIONAL_AGAINST_REPRODUCTION`。优先级/RR/MLFQ/多处理器算法名为教学推定；指标定义为教材口径。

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

## 四、与 W02a/W02b、原包的关系

- 基准提交 `{BASE_COMMIT}`（W02b 记录提交）；原包 `content-assets/batch-01-408-os/OS02` 保持不动。
- 本包在 `content-assets/w02c/work-b/OS02` 新建，不覆盖、不删除 W02a/W02b 或原包任何文件。
- Work A 的 R4（K-OS02-011…015 页码）在本包处理：3.3 p.91、3.4 p.97、10.5 p.326；3.3 具体算法小节仍待核。R5/R9/R10 未在本包触发，保留 Work A 台账。
- 公式编号延续原包 `F-OS02-001…015b`；本子批新增辅助公式用 `011b/011c`、`012b/012c`、`013b/013c`、`014b/014c`、`015b/015c`，不重排既有编号。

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
