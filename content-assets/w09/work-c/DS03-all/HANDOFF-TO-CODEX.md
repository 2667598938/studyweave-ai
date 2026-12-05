# HANDOFF-TO-CODEX · W09d / DS03 全章合并索引

**From**：Doubao-Work-C
**To**：Codex / 审计与工程接入
**批次**：W09d（只建索引）
**Branch**：`content/w09d-c-ds03-consolidation`
**Base**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`
**Status**：`MERGED_INDEX_ONLY / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 本批交付

| 文件 | 数量 | 状态 |
|---|---|---|
| `index/package-index.csv` | 3 包 | 实际 HEAD/manifest |
| `index/knowledge-index.csv` | 17 | 001–017 连续 |
| `graph/merged-nodes.csv` | 17 | 唯一 |
| `graph/merged-edges.csv` | 111 | 109 原边+2 跨包 |
| `inventory/cross-package-dependencies.csv` | 2 | MERGED_RESOLVED |
| `inventory/consolidated-gap-register.csv` | 34 | 保留源包状态 |
| `quality/consolidation-validation.json` | 12/12 | PASS |

## 2 已完成

- 读取 W09a/W09b/W09c 的回读分支与 manifest 实际值。
- 合并 17 节点、111 边；补充 006→007、012→013 两条跨包前置。
- 登记 2 条跨包依赖并解析；汇总 34 项缺口，不去重、不改原状态。
- 12 项一致性检查全部通过。

## 3 未完成 / 待补

- Work B DS03 全章正文/公式未推送；所有 block_id 空。
- 17 个知识点的媒体/实验/视频未实现；20+24+20 题未专家审核。
- 34 项缺口未逐项整改；跨包依赖只做索引解析，未做学科验证。
- 原三包未做全章语义一致性审。

## 4 待审核

1. 17 节点顺序与先修关系（尤其 006→007、012→013）。
2. 111 条边的方向/强度/关系码是否符合全章教学顺序。
3. 34 项缺口的严重度与合并策略（是否语义去重）。
4. 三包公式口径（栈/队列/数组/矩阵）是否冲突。
5. 原包全部资产仍为 DRAFT，禁止导入。

## 5 下一批

DS04 或项目所有者指定的下一章。启动前需确认 W01–W55 路线文件；不得自行把 W09d 当作官方批次编号。

## 6 红线

- 不改 `main`；不覆盖 W09a/W09b/W09c；不复制资产；不删除历史。
- 不伪造运行/渲染/审核/导入；不把 `MERGED_RESOLVED` 写成 `VERIFIED`。
