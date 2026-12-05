# OS01 导入差异、阻塞与核查记录

> 原则：**不改权威契约**。本文件只记录“事实、证据、候选方案、当前状态”。
> 核查基线：`content/w01-b-os01-editorial` @ `8e2c287`（2026-12-05 读取）。原始 13 项 GAP 编号沿用 OS02 包，不重排。
> 状态口径：`OPEN`＝未关闭；`PARTIAL`＝有研究级候选但未批准/未实现；`CLOSED`＝有批准与实现证据（本包未发现任何 CLOSED）。

## 一、四项硬阻塞的核查结论

| GAP | 主题 | 核查动作 | 结论 | 证据 |
| --- | --- | --- | --- | --- |
| GAP-01 | `knowledge_versions.blocks` 无结构契约 | 检索 `core_schema.sql`、`04_API.md`、`03B` 契约、`content-engine` 专题 | **OPEN** | `core_schema.sql` 中 `blocks JSON NOT NULL`，无枚举/必填/序列化规则；`03B` 的 `parse_blocks` 属文档解析，不是知识块契约；未检索到块信封批准记录 |
| GAP-03 | `scene` 与媒体资产无 schema/注册表 | 检索 `03A/03B`、`content-engine/02-scene-engine-contract.md`、`06-conflict-register.md` C44 | **PARTIAL → 对导入仍为 OPEN** | `content-engine/02` 给出候选字段（component_id/version、props_schema_ref、allowed_actions、fallback…），但为研究候选；C44 仍标 `OPEN`；无注册组件清单与渲染器资格 |
| GAP-07 | 跨章前置导致外键不可满足 | 检查 `knowledge_edges` 定义与 OS02/OS03–OS06 产物状态 | **PARTIAL** | `knowledge_edges.from_id/to_id` 引用 `knowledge_points(id)`；OS02 包已存在但未导入，OS03–OS06 仅有 03A 候选，外键仍不可满足。OS02 文档写作“引用 knowledge_versions(id)”，与 R2 `core_schema.sql` 不一致，属文档差异，需契约方确认 |
| GAP-09 | 无批量导入 API | 检索 `04_API.md`、`03B/contracts/openapi.yaml` | **OPEN** | 只有单条写入接口；未发现 batch/manifest 端点 |

## 二、其余 GAP 的本包适用性

| GAP | 本包是否受影响 | 说明 |
| --- | --- | --- |
| GAP-02 缺教学目标与粒度字段 | 是 | `learning_objective / granularity_rationale / teach_order` 只能放 `blocks.meta`（候选） |
| GAP-04 `locator` 长度偏紧 | 是 | `SRC-00x#p.xx` 短标识可行；长 URL 需与定位分离 |
| GAP-05 `syllabus_mappings` 缺条目级定位 | 是 | 本包 `syllabus_item` 为“一、（三）1”级路径，现有表只能存 `scope_status` |
| GAP-06 题目元数据不足 | 否（本包不产题库） | 例题属教学内容，不写 `questions` 表；正式题库见 Work C |
| GAP-08 `status` 值域未定义 | 是 | 本包统一用 `DRAFT/PARTIAL/NOT_REVIEWED`，入库前需枚举确认 |
| GAP-10 无块级审核状态 | 是 | 本包 210 个块均为 `NOT_REVIEWED`，只能汇总为版本级最保守值 |
| GAP-11 无逐文件版权用途映射 | 是 | `allowed_uses/prohibited_uses` 留在 `sources/source-references.csv` |
| GAP-12 `content_hash` 规范化未定义 | 是 | 本包提供块级 `content_sha256`（原文 UTF-8 直接哈希），**不是** JCS 规范化结果 |
| GAP-13 无真题映射表 | 是 | 本包真题槽位全空，`UNVERIFIED_PENDING` |

## 三、OS01 新增候选缺口（候选编号，不改原有 13 项）

| 候选编号 | 主题 | 事实 | 影响 | 候选方案 | 状态 |
| --- | --- | --- | --- | --- | --- |
| GAP-14 | 无公式资产表 | `formulas.json` 28 条公式只有 `blocks[type=formula]` 一个落点 | 公式无法独立版本化、无法按符号检索、修订会牵动整篇 blocks | 新增 `formula_asset` 候选表（TeX 源、变量、条件、校验状态、关联例题） | OPEN |
| GAP-15 | 无术语注册表 | `terms.csv` 122 条术语无目标表 | 术语一致性只能靠离线比对，无法做别名/缩写检索 | 新增 `term_registry` 候选（lemma、缩写、知识 ID 多对多） | OPEN |
| GAP-16 | 检索分片无索引契约 | `retrieval-chunks.jsonl` 303 条为派生数据 | 分片重建规则、向量版本、权限过滤均无契约 | 由 O14 定义索引重建作业；分片不入权威库 | OPEN |
| GAP-17 | 无媒体需求表 | `media/teaching-requirements.csv` 40 条需求 | 需求与 `scene_versions` 无法关联 | 归入 GAP-03 同一评审 | OPEN |
| GAP-18 | 无“教学例题 ≠ 题库题”的边界字段 | `examples.json` 39 条 | 若误入 `questions` 表会污染题库口径与曝光统计 | 在块类型中固定 `example`，题库导入器显式拒绝 | OPEN |
| GAP-19 | 无来源“待补证”状态机 | Work A 尚未回填，本包 `source_state=PARTIAL` | 无法表达“书目已核、原件未取、等待补证”的中间态 | 来源状态建议五态：`LOCATED / BIBLIO_VERIFIED / EXCERPT_VERIFIED / RIGHTS_CLEARED / WITHDRAWN` | OPEN |

## 四、Work A 来源协同状态

- 本包已核来源 5 条（SRC-001…SRC-005），均为**书目/目录页/公开章节**级核对，`copy_status=NO_ORIGINAL_COPY`。
- Work A 负责 OS01/OS02/OS03 的来源整理；本包正文保留 `PARTIAL` 与 `UNVERIFIED_PENDING` 标记，待其成果回填后重评。
- **未回填前不得**把任何条目升级为 `SOURCE_VERIFIED`，也不得把教材目录页当作教材正文证据。

## 五、结论

本包可离线归档、可格式校验、可作 Work C 的输入；**不具备直接导入条件**。任何“已导入 / 待导入 / 可直接入库”的表述均不成立。
