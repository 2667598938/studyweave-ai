# W02b 待审计台账与遗留问题

状态：DRAFT｜NOT_REVIEWED｜NOT_IMPORTABLE。本文件只登记，不声称已整改。按项目所有者新策略，非阻塞性问题不暂停 W02c 及后续批次。

## 一、本批范围与状态

- 批次：W02b（W02 的第二个子批次）。
- 覆盖：K-OS02-006…010（上下文切换、调度层次、FCFS、SJF/SRTF、HRRN）。
- 基准：`785fef2bc10814466d52a05b11495ff2a085838f`（W02a 记录提交）。
- 分支：`content/w02b-b-os02-editorial`；目录 `content-assets/w02b/work-b/OS02`。
- 状态：正文 DRAFT、来源 PARTIAL、审核 NOT_REVIEWED、导入 NOT_IMPORTABLE、媒体未验收、真题 0。

## 二、继承自 W02a / Work A 的缺口（未关闭）

| ID | 问题 | 影响 | 本批处理 | 状态 |
| --- | --- | --- | --- | --- |
| GAP-01 | `blocks` 无获批结构契约 | 结构化块只能作候选 | 沿用 `sw.block.v0-candidate` | OPEN |
| GAP-02 | `chunks` 无获批分片契约 | 检索分片不可直接导入 | 沿用 `sw.retrieval_chunk.v0-candidate` | OPEN |
| GAP-03 | 公式 schema 未批准 | 公式 JSON 仅候选 | 沿用 W02a 字段并补 006–010 | OPEN |
| GAP-04 | 例题 schema 未批准 | 例题 JSON 仅候选 | 全部标 ORIGINAL | OPEN |
| GAP-05 | 术语 schema 未批准 | terms.csv 仅候选 | 40 条全部 DRAFT | OPEN |
| GAP-06 | 2027 官方大纲原件未取得 | 范围映射只能 provisional | `syllabus_status=PROVISIONAL_AGAINST_REPRODUCTION` | OPEN |
| GAP-07 | 易错库 schema 未批准 | 易错 CSV 仅候选 | 35 条 DRAFT | OPEN |
| GAP-08 | 学科字典未定 | chapter_id 映射需常量 | 保留 `408-OS` 候选 | OPEN |
| GAP-09 | `knowledge_edges` 外键文档与 `core_schema.sql` 不一致 | 关系表不可直接导入 | 沿用 W02a 的候选映射 | OPEN |
| GAP-10 | Work C 媒体资产未验收 | 媒体需求只能引用设计 ID | 20 条需求标未验收 | OPEN |
| GAP-11 | 无官方原卷与答案 | 真题 0 条 | 5 个槽位空 | OPEN |
| GAP-12 | 无独立学科审稿 | 教学正确性未验证 | AI 自检不计审稿 | OPEN |
| GAP-13 | 教材正文未取得 | 页码/小节/表述只能部分核 | 目录页已核、正文未核 | OPEN |
| GAP-14 | W01–W55 路线表未在仓库中找到 | W02=OS02、W02a/b/c 拆分为推断 | 在 BATCH-RECORD 声明 | OPEN |

## 三、本批新增或触发的具体问题

| ID | 问题 | 证据 | 临时处理 | 建议审计动作 |
| --- | --- | --- | --- | --- |
| W02B-01 | K-OS02-006 的“上下文切换”在教材 2.3 的具体小节号未核 | SRC-001 目录仅到 2.3 p.42 | 正文写“2.3 p.42（小节待核）” | 核对实体书目录/正文 |
| W02B-02 | K-OS02-007 的调度目标表述可能因教材版本不同 | SRC-001 3.1 p.85 仅目录级 | 只写通用目标，不引原文 | 核对 3.1 正文 |
| W02B-03 | FCFS/SJF/SRTF/HRRN 算法名为教学推定，大纲未逐条列 | SRC-003 二（二）4 只写“CPU 调度算法” | B12/B20 明确声明 | 取得官方大纲原件核对 |
| W02B-04 | F-OS02-009b 指数平均未在已读 OSTEP Ch.7 检出 | Work A 审计 | 标 `ORIGINAL_DERIVATION`；教材小节待核 | 核对教材/OSTEP Ch.8 |
| W02B-05 | HRRN 的教材小节与例题口径未核 | SRC-001 3.3 p.91 目录级 | 只写通用定义与自算例题 | 核对 3.3 正文 |
| W02B-06 | 真题槽位 5 个全空 | 无官方原卷 | `UNVERIFIED_PENDING`，不引题号 | 取得原卷后映射 |
| W02B-07 | Work C 的 006–010 媒体 ID 未逐条确认 | Work C README 只给 001–005 示例 | 按同名规则写 `AN/EX/VD/QB-OS02-006…010` | 与 Work C 交接核对 |
| W02B-08 | 例题未试测、难度未校准 | 20 题全部原创 | 标 `ORIGINAL`、`SELF_CHECKED` | 学习试测与难度标注 |
| W02B-09 | 公式页码为章节级，不是精确页 | 出版社目录页 | 在 B20 标“目录已核，正文未核” | 取得原件后逐条定位 |
| W02B-10 | 导入字段映射 26 条未批准 | 无目标库契约 | 全部 `CANDIDATE`，备注“不得据此宣称可导入” | 与工程侧确认 schema |

## 四、本批已做的自检修正

| 项 | 问题 | 修正 | 状态 |
| --- | --- | --- | --- |
| 1 | K-OS02-006 的 4 道例题未在 B10 标编号，结构化块无法引用 | 每篇 B10 增加“例题编号：E-OS02-xxx-01…04” | 已修 |
| 2 | K-OS02-008 例 2 的 FCFS 错峰等待易与同时到达前缀和混淆 | B07 增加 F-OS02-008b 递推，B10 明确按段计算 | 已修 |
| 3 | K-OS02-009 交换论证易被误用到错峰 | B05/B08/B09 三处声明“同时到达、非抢占、交换不影响其他作业” | 已修 |
| 4 | K-OS02-010 的“无饥饿”易被绝对化 | B05/B08/B09 限定“有限作业集”，无限到达只给直觉并声明局限 | 已修 |
| 5 | 公式编号可能与 W02a 的 001…005b/c 冲突 | 本批只用 006…010 及 b/c 后缀，校验唯一 | 已修 |

## 五、不阻塞后续批次的理由

- 上述问题均为来源/契约/审稿缺口，不影响 W02b 正文与自检交付；
- W02c（011…015）可独立生产，公式编号与目录已预留；
- 项目所有者已取消逐批等待审计，要求连续生产；
- 所有资产保持 DRAFT/NOT_REVIEWED/NOT_IMPORTABLE，最终集中审计时可统一整改。

## 六、给最终审计的优先顺序

1. 先核来源：教材 2.3/3.1/3.2/3.3 的小节与页码；官方 2027 大纲原件。
2. 再核内容：SJF 最优性证明的条件边界；HRRN 无饥饿的“有限集”限定；SRTF 饥饿构造。
3. 再核工程：blocks/chunks/formulas/examples/terms 的 schema 与 `knowledge_edges` 外键。
4. 最后核媒体与题库：Work C ID、真题原卷、例题试测。
