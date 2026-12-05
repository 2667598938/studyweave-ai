# W03a 未决问题与缺口台账

状态：`DRAFT`｜本表只登记事实与缺口，不把“待补”写成“已完成”。

## 一、继承自 Work A / 全局契约的缺口

| 编号 | 问题 | 影响 | 当前处理 | 状态 |
| --- | --- | --- | --- | --- |
| GAP-01 | `structured-blocks` 无获批结构契约 | 块只能作候选，不能导入 | 沿用 W02c 的 `sw.block.v0-candidate`，标 `CANDIDATE_UNPUBLISHED` | OPEN |
| GAP-02 | `retrieval-chunks` 无获批分片契约 | 分片只能作检索候选 | 沿用 `sw.retrieval_chunk.v0-candidate` | OPEN |
| GAP-03 | 公式 schema 未批准 | 公式字段可能返工 | 保留 `label/tex/variables/conditions/source_refs` | OPEN |
| GAP-04 | 例题 schema 未批准 | 例题可能需重排字段 | 保留 `stem/answer/solution_steps` | OPEN |
| GAP-06 | 2027 官方大纲原件未取得 | `syllabus_status` 只能写 PROVISIONAL | 引用转载件 SRC-003，标“转载件” | OPEN |
| GAP-09 | `knowledge_edges` 文档与 `core_schema.sql` 外键不一致 | 先修/跨章边不能直接导入 | 只做候选 CSV，不改 schema | OPEN |
| GAP-11 | 无官方原卷与答案 | 真题槽位不能填 | 5 个槽位全 `UNVERIFIED_PENDING`，已核 0 条 | OPEN |
| GAP-13 | 教材正文未取得 | 公式页码只能到章节级 | SRC-001 标“目录已核，正文未核” | OPEN |
| GAP-14 | W03 共 17 个知识点，拆批无路线表确认 | W03a–d 的边界可能需重编号 | 本批按 001–005 推断，写入 manifest 与 BATCH-RECORD | OPEN |

## 二、本批触发或发现的问题

| 编号 | 问题 | 事实 | 处理 | 状态 |
| --- | --- | --- | --- | --- |
| W03A-01 | 来源编号不统一 | K-OS03-001…004 的 B20 把 2027 转载件写成 `SRC-004`；K-OS03-005 把 xv6 写成 `SRC-003` | 统一为 SRC-003=2027 转载件、SRC-004=xv6；五篇 B20 已改 | FIXED_IN_PACK |
| W03A-02 | K-OS03-004 标题错字 | 原写“学习目标与您知识边界” | 改为“学习目标与知识边界” | FIXED_IN_PACK |
| W03A-03 | K-OS03-005 字符量偏低 | 初稿 7,997 字符，低于本批 8,000 门槛 | 在 B19 增加第 7 个自我解释问题，现 8,024 字符 | FIXED_IN_PACK |
| W03A-04 | 媒体资产 ID 未确认 | Work C 的 OS03 资产是否已有同名 ID 未核 | 正文按同名规则写，`work_c_ref` 标“未确认” | OPEN |
| W03A-05 | 公式页码只能到章节级 | SRC-001 只有出版社目录页；正文未取得 | 公式来源写章节/小节，不写精确印刷页 | OPEN |
| W03A-06 | 例题未试测 | 20 道原创例题未做学生试测/难度校准 | 标 `SELF_CHECKED`，不称“已验证” | OPEN |
| W03A-07 | 无独立学科审稿 | 全部检查为 AI 自检或机器校验 | 质量报告明确写 `NOT_REVIEWED` | OPEN |
| W03A-08 | 5 个真题槽位为空 | 2025 Q45、2024 Q46 等仅为转载卷目检线索 | 不引用题干/答案，不填槽位 | OPEN |

## 三、Work B 不做、留给其他 Work 的事项

- Work A：官方大纲原件、官方原卷、教材正文、来源权利状态。
- Work C：动画/实验/视频/题库/知识图谱/教学评测的实际生产与验收。
- 最终审计：55 批完成后的统一审计、集中整改、专业验证、正式导入。

## 四、已知风险（不影响本批继续生产）

1. **拆批口径风险**：W03a=001–005 与 Work A 推荐“第 1 讲 001/002+003/004”不同；若最终路线表要求按讲切分，W03a–d 需重编号。已在 `BATCH-RECORD.md` 与 `manifest.json` 声明。
2. **公式编号连续性风险**：W03b 必须从 `F-OS03-006` 起，不能复用 001–005 的 `b/c` 后缀。
3. **来源一致性风险**：五篇 B20 已统一，但 Work A 的原始 CSV 使用 `W01A-SRC-*` 前缀；导入时需做 ID 映射，不能直接混用。
4. **状态口径风险**：本包全部 `DRAFT/PARTIAL/NOT_REVIEWED/NOT_IMPORTABLE`；任何下游不得据此宣称“已审核”或“可导入”。

## 五、下一批前必须核对的事项

- [ ] W03b 是否从 K-OS03-006 开始，是否沿用 5 点/批。
- [ ] W03b 公式编号从 006 起，术语编号从 T-OS03-041 起。
- [ ] W03b 的管程 K-OS03-010 必须标 `HISTORICAL_SCOPE`，不得写成 2027 必考。
- [ ] W03b 是否复用本批 `build_assets.py` 的 001–005 数据（应删除旧数据，只保留 006–010）。
- [ ] W03b 的分片数量可能与本批 128 不同，校验脚本按实际计数，不硬编码 129。
