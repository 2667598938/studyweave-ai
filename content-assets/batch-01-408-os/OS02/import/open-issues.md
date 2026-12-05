# OS02 导入差异清单与兼容方案

> 原则：**不修改权威契约**。以下均为"发现差异 + 提出候选方案 + 等待 Owner/工程批准"，不是已实施的改动。

## GAP-01 `knowledge_versions.blocks` 无结构契约

- **事实**：R2 `core_schema.sql` 将 `blocks` 定义为 JSON；`openapi.yaml` 只写"版本化的 JSON 块数组，服务层校验其结构版本与兼容性"，没有块类型枚举、必填字段与序列化规则。
- **影响**：本包的 B01–B11 正文无法被判定"格式合法"；不同生产者会产出互不兼容的块。
- **兼容方案**：提议 `blocks` v0 信封：
  ```json
  {"schema":"sw.block.v0","blocks":[{"block_id":"B03","type":"mechanism","title":"…","body_md":"…","source_refs":["SRC-001#p.91"],"formula_refs":["F-OS02-009"],"conditions":["…"]}]}
  ```
  块类型候选：`objective / definition / mechanism / derivation / example / method / misconception / relation / exercise / exam_map / media / source`。
- **状态**：待批准。未批准前，本包只做离线存储，不调用导入接口。

## GAP-02 缺少教学目标与粒度字段

- **事实**：`knowledge_points` 只有 `stable_code / discipline / status`；`knowledge_versions` 只有 `title / blocks`。没有 `learning_objective`、`granularity_rationale`、`teach_order`。
- **影响**：无法在库内回答"这个点为什么独立""学习顺序是什么"，只能塞进 blocks 或旁路文件。
- **兼容方案**：短期放 `blocks.meta`（`schema:"sw.meta.v0"`），长期建议新增 `knowledge_profile` 表（不修改现有表）。

## GAP-03 `scene` 与媒体资产无 schema/注册表

- **事实**：`scene_versions.scene` 为 JSON，无组件与参数契约；动画、实验、视频没有对应表。
- **影响**：`media/design.md` 与 `timecodes.csv` 无法入库，也无法与 `knowledge_version_id` 建立可查询关联。
- **兼容方案**：先以 `scene` v0 描述交互实验（组件、参数、公式引用、断言、边界），动画/视频另建候选表 `media_asset`（类型、时长、分镜、版权、状态）。**不擅自改 R2 表结构。**

## GAP-04 `knowledge_sources.locator` 长度偏紧

- **事实**：`locator VARCHAR(255)`。
- **影响**：长 URL + 页码 + 小节定位容易超长；截断会丢失可核性。
- **兼容方案**：入库时 `url` 与 `page/section` 分离；`locator` 只存短标识（如 `SRC-001#p.91`），完整定位放 `locator_note`（若字段不存在则放离线 sources.csv）。长期建议 `locator TEXT`。

## GAP-05 `syllabus_mappings` 缺少条目级定位

- **事实**：表只有 `subject_id / exam_year / institution_code / exam_code / knowledge_id / scope_status / source_id`。
- **影响**：无法记录"映射到大纲二（二）4"这样的条目路径，只能靠 `scope_status` 表达确定性。
- **兼容方案**：复用 03A `release_items.locator` 记录条目路径，通过 `source_id → release → item` 关联；建议后续增加 `item_code` 字段（需契约评审）。

## GAP-06 题目元数据不足

- **事实**：`questions` 只有 `knowledge_id / current_version_id`；`question_versions` 只有 `stem / answer_key / difficulty / discrimination / status / content_hash / created_by`。
- **影响**：03I 要求的题族、题源、版权、曝光、证据用途无法落到现有表。
- **兼容方案**：按 03I `QuestionVersion` 候选字段导入，映射到现有表时把缺失字段序列化进 `answer_key.meta`（临时）；长期新增列或独立表。

## GAP-07 跨章前置导致外键不可满足

- **事实**：`knowledge_edges.from_id / to_id` 均引用 `knowledge_versions(id)`，且 `knowledge_versions.knowledge_id` 引用 `knowledge_points(id)`。
- **影响**：本包 15 个点依赖 `K-OS01-010`、`K-OS01-003` 等未生产节点；直接入库会因外键失败。
- **兼容方案**：两阶段导入——先导入本包 15 点（状态 DRAFT），前置边写为 `pending` 队列；待 OS01 批次生产后再解析。或允许 `external_stub` 节点（不推荐，会污染图谱）。

## GAP-08 `knowledge_points.status` 值域未定义

- **事实**：`status VARCHAR(24) NOT NULL`，无 CHECK、无枚举文档。
- **影响**：不同批次可能写入 `draft / DRAFT / 草稿` 三种值，查询与门禁失效。
- **兼容方案**：提议枚举 `DRAFT / SOURCE_VERIFIED / CONTENT_REVIEWED / IMPORT_READY / ACCEPTED / REJECTED`，并在服务层校验；本包离线先用仓库五态中文名。

## GAP-09 无批量导入 API

- **事实**：`openapi.yaml` 只有单条 `POST /api/v1/knowledge` 等接口，无 batch/manifest 接口。
- **影响**：15 个知识点 + 60 题 + 媒体设计需数百次调用，失败重试与幂等难以保证。
- **兼容方案**：离线包 + 导入器脚本（先校验 manifest/SHA256，再逐条调用，记录 external_id → ULID 映射）；批量接口需单独立项。

## GAP-10 无块级审核状态

- **事实**：`review_status` 在 `knowledge_versions` 级，`scene_versions.status` 在场景级。
- **影响**：无法表达"B03 公式已审、B04 例题未审"这种真实状态。
- **兼容方案**：块信封增加 `review_state`，并在导入时汇总为版本级状态（取最保守值）。

## GAP-11 无逐文件版权用途映射

- **事实**：`kg_artifact_dependencies` 只管产物依赖，不记录"这个文件允许什么用途"。
- **影响**：`sources.csv` 的 `allowed_uses / prohibited_uses` 无法入库审计。
- **兼容方案**：新增 `asset_rights` 候选表，或在 `sources.csv` 侧维护并随 manifest 归档。

## GAP-12 `content_hash` 规范化算法未定义

- **事实**：`knowledge_versions.content_hash CHAR(64)`，未说明 JSON 规范化方式。
- **影响**：同一内容因键序/空白不同产生不同哈希，幂等导入失效。
- **兼容方案**：采用 RFC 8785（JCS）或自定义 canonical JSON，并在 manifest 中记录 `hash_algo`。

## GAP-13 无真题映射表

- **事实**：`syllabus_mappings` 只到大纲层级；没有"年份/卷别/题号/题面哈希"的结构。
- **影响**：本包 `exam-map.csv` 的槽位无处落地。
- **兼容方案**：复用 03I `QuestionSource` 候选（题源、年份、题号、题面哈希、核验状态），或新建 `exam_question_map`；在未获批前保持槽位为空。

## 结论

本包可以**离线归档与格式校验**，但**不具备直接导入条件**：GAP-01、GAP-03、GAP-07、GAP-09 是硬阻塞；其余为字段级差异。任何"已导入/待导入"的表述都不成立。
