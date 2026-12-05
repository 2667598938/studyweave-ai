# HANDOFF-TO-CODEX · W06 / OS04–OS06 合并层

**From**：Doubao-Work-C
**To**：Codex / 最终审计与工程接入
**批次**：W06（跨包合并，不是新章节）
**Branch**：`content/w06-c-os04-06-consolidation`
**Base**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`
**Status**：`CONSOLIDATION_FORMAT_OK / WORK_B_PENDING / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 本批交付

| 契约 | 文件 | 数量 | 状态 |
|---|---|---|---|
| 包索引 | `index/package-index.csv` | 6 | 完成 |
| 知识点索引 | `index/knowledge-index.csv` | 47 | 完成 |
| 合并节点 | `graph/merged-nodes.csv` | 47 | DRAFT_PREDRAFT |
| 合并边 | `graph/merged-edges.csv` | 83 | MERGED_RESOLVED |
| 未解析关系 | `graph/pending-relations.csv` | 0 | 已清空 |
| 跨包解析 | `inventory/cross-package-dependencies.csv` | 21 | 21/21 RESOLVED |
| 缺口台账 | `inventory/consolidated-gap-register.csv` | 95 | OPEN |
| 状态注册 | `contracts/status-registry.csv` | 11 | 完成 |
| 校验 | `quality/consolidation-validation.json` | 12/12 | PASS |
| 质量报告 | `quality/quality-report.md` | 1 | 完成 |

## 2 合并结论

- 6 包全部可追溯：branch、HEAD、root、manifest 文件数/字节数、原包校验数均入索引。
- 47 个知识点 ID 唯一；OS04 23、OS05 16、OS06 8。
- 21 条 pending 全部解析为实际边；其中 W03c 的 7 条“合并审计”指向 W03b 的 7 条 pending，已按目标 ID 回填。
- 83 条合并边只保留知识点—知识点关系；题目/动画/实验/视频/公式的资产边仍留在各原包，不重复计数。
- 95 条缺口记录按源包汇总，未做语义去重；每条保留原 `gap_id` 前缀 `W06-` 与 `source_batch`。

## 3 未完成 / 待补

- Work B OS04–OS06 正文/公式仍未推送：block_id 空，无法做块级对齐。
- 原包媒体未渲染、实验未运行、视频未拍摄、题库未专家审核。
- OS04c 的 96/96 校验数低于其他包 99/99，需在最终审计时解释（其文件数 76，较少）。
- 原包 BATCH 记录的 `total_bytes_manifest` 与 manifest 曾有个别差异，W06 以实际 manifest 为准，并在 package-index 记录 manifest 值。
- W07 及后续路线未确认；不得假定下一章或下一学科。

## 4 待审核事项

1. 47 个知识点的章节顺序、前置关系、跨章边界。
2. 83 条合并边的方向、关系代码、强度。
3. 21 条 pending 的解析是否符合原意（尤其 W03c 的 `PR-OS04B-*` 别名）。
4. 95 条缺口的去重/合并策略。
5. 6 包 HEAD/数量是否与远端最终一致。
6. 最终 55 批统一审计与导入。

## 5 下一批

**W07**：等待 W01–W55 路线与 Work A 下一章/下一学科来源确认；在路线未确认前，Work C 不凭空生产新章节。可执行的非阻塞工作只限本合并层的维护与回填。

## 6 红线

- 不改 `main`；不覆盖 W03a–W05 六个原包。
- 不把合并索引当成新正文/新题库；不复制原包资产。
- 不把 `MERGED_RESOLVED` 写成 `EXPERT_VERIFIED`。
- 不伪造媒体、实验、审核或导入结果。
