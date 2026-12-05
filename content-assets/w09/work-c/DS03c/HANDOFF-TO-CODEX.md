# HANDOFF-TO-CODEX · W09c / DS03 013–017

**From**：Doubao-Work-C
**To**：Codex / 审计与工程接入
**批次**：W09c（DS03 末段 5 点）
**Branch**：`content/w09c-c-ds03c-teaching-assets`
**Base**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`
**Status**：`DRAFT_PREDESIGN / WORK_B_PENDING / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 本批交付

| 契约 | 文件 | 数量 | 状态 |
|---|---|---|---|
| C01 清点 | `inventory/existing-assets.csv` | 50 | 完成 |
| C01 缺口 | `inventory/asset-gap-register.csv` | 10 | 完成 |
| C01 来源 | `inventory/source-consumption.csv` | 5 | 完成 |
| C02 动画 | `animations/animation-index.csv` + 5 分镜 + 5 时间轴 | 5 | DESIGN_ONLY |
| C03 实验 | `experiments/experiment-index.csv` + 5 指导书 + 20 用例 + 30 VR | 5/20/30 | GUIDE_ONLY |
| C04 视频 | `videos/video-index.csv` + 5 脚本 + 10 字幕 | 5/10 | SCRIPT_ONLY |
| C05 题库 | 20 题 + 20 答案 + 20 rubric + 20 提示 + 20 映射 | 20 | DRAFT_NEW |
| C05 测评 | 前测/独立/迁移/延迟 + blueprint | 20/5 | 设计 |
| C06 图谱 | `graph/nodes.csv` / `edges.csv` / `pending-relations.csv` | 5/33/0 | PREDRAFT |
| C06 AI | `ai-teaching/scaffolded-hints.jsonl` / `error-diagnosis.jsonl` | 5/10 | DRAFT |
| C06 导入 | `import/media-field-mapping.csv` / `README.md` | 15/1 | NOT_IMPORTABLE |
| 质量 | `quality/*` | 3 | 结构校验 |
| 交付 | `BATCH-RECORD.json` / `manifest.json` / `SHA256SUMS.txt` | 3 | 生成 |

## 2 已完成任务

- C01 50 行台账、10 项缺口、5 条来源消费、依赖报告。
- C02 5 份分镜（17 章节）+ 5 份 8 拍时间轴。
- C03 5 份指导书（20 章节）+ 20 用例 + 30 条验证要求。
- C04 5 份脚本（14 章节、8 幕）+ 10 份字幕。
- C05 20 题 + 答案 + rubric + 提示 + 映射 + 5×4 测评。
- C06 5 节点 / 33 边 / 0 pending、5 组提示 / 10 诊断、15 条导入映射。

## 3 未完成 / 待补

- Work B DS03 013–017 正文/公式未推送：所有 block_id 空。
- 教材 §5.2/§5.3 只有目录/样张；公式全部 `CLUE_ONLY_VERSION_UNMATCHED`。
- 20 题未专家审核；数组地址/矩阵下标/稀疏因子未独立复算。
- 媒体未渲染、实验未运行、视频未拍摄。
- DS03 全章合并索引未做。

## 4 待审核事项

1. 20 题答案与解析（行/列优先、下/上三角、三对角、δ）。
2. 5 份分镜的状态变量、交互节点、预测反馈。
3. 20 个参考用例与 30 条 VR 的可执行性。
4. 5 份脚本的旁白、公式顺序、字幕断句。
5. 5 节点 / 33 边的图谱口径。
6. 5 组提示与 10 条错因诊断。
7. 15 条导入映射与 scene props 契约。

## 5 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B DS03 013–017 正文 | PENDING | block_id、公式/定理/例题无法对齐 |
| 教材 §5.2/§5.3 正文 | 未取得 | 只能按样张线索 |
| 0-based/1-based 口径 | 未统一 | 地址/下标可能差 L 或 1 |
| c 位置/三对角变体 | 未统一 | 一维下标可能差 1 |
| 工程 scene/import 契约 | 未冻结 | 动画/实验/视频不可导入 |

## 6 下一批

**W09d（建议）**：DS03 001–017 全章合并索引（只建索引，不复制资产、不改原包、不冒充验收）。启动前读 W09a/W09b/W09c 的 README、BATCH-RECORD、manifest 与 `ds03-source-map.csv` 全表。

## 7 红线

- 不改 `main`，不覆盖 `content-assets/w09/work-c/DS03c/` 之外的其他批次资产。
- 不伪造运行、渲染、审核、导入结果。
- 不把 `DESIGN_ONLY` 写成 `PASS`；不把样张公式写成教材原文。
- 本包只覆盖 013–017，不得声称“DS03 全章完成”。
