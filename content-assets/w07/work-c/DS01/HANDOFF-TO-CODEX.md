# HANDOFF-TO-CODEX · W07 / DS01 001–007

**From**：Doubao-Work-C
**To**：Codex / 审计与工程接入
**批次**：W07（DS01 全章 7 点）
**Branch**：`content/w07-c-ds01-teaching-assets`
**Base**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`
**Head**：提交后见本分支最后一次提交
**状态**：`DRAFT_PREDESIGN / WORK_B_PENDING / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 本批交付

| 契约 | 文件 | 数量 | 状态 |
|---|---|---|---|
| C01 清点 | `inventory/existing-assets.csv` | 70 | 完成 |
| C01 缺口 | `inventory/asset-gap-register.csv` | 14 | 完成 |
| C01 来源 | `inventory/source-consumption.csv` | 7 | 完成 |
| C01 依赖 | `inventory/dependency-report.md` | 1 | 完成 |
| C02 动画索引 | `animations/animation-index.csv` | 7 | 完成 |
| C02 分镜 | `animations/storyboards/AN-DS01-001..007.md` | 7 | DESIGN_ONLY |
| C02 时间轴 | `animations/timelines/AN-DS01-001..007.csv` | 7 | DESIGN_TIMING |
| C03 实验索引 | `experiments/experiment-index.csv` | 7 | 完成 |
| C03 指导书 | `experiments/guides/EX-DS01-001..007.md` | 7 | GUIDE_ONLY |
| C03 用例 | `experiments/reference-cases.json` | 28 | 内部复算 |
| C03 验证 | `experiments/validation-requirements.csv` | 42 | NOT_RUN |
| C04 视频索引 | `videos/video-index.csv` | 7 | 完成 |
| C04 脚本 | `videos/scripts/VD-DS01-001..007.md` | 7 | SCRIPT_ONLY |
| C04 字幕 | `videos/subtitles/VD-DS01-001..007.srt/.vtt` | 14 | DESIGN_TIMING |
| C05 题审 | `questions/question-review.csv` | 28 | NEW / NOT_REVIEWED |
| C05 题干 | `questions/questions-revised.jsonl` | 28 | DRAFT |
| C05 答案 | `questions/answers-revised.jsonl` | 28 | DRAFT |
| C05 rubric | `questions/rubrics.jsonl` | 28 | 10 分制 |
| C05 提示 | `questions/hints.jsonl` | 28 | 锁定策略 |
| C05 映射 | `questions/revision-map.csv` | 28 | 全 NEW |
| C05 测评 | `assessment/pretest|independent-test|transfer|delayed-retest.jsonl` | 28 | 设计 |
| C06 图谱 | `graph/nodes.csv` / `edges.csv` / `pending-relations.csv` | 7 / 44 / 0 | PREDRAFT / NONE |
| C06 AI | `ai-teaching/scaffolded-hints.jsonl` / `error-diagnosis.jsonl` | 7 / 14 | DRAFT |
| C06 导入 | `import/media-field-mapping.csv` / `README.md` | 15 / 1 | NOT_IMPORTABLE |
| 质量 | `quality/*` | 3 | 结构校验 |
| 交付 | `BATCH-RECORD.json` / `manifest.json` / `SHA256SUMS.txt` | 3 | 生成 |

## 2 已完成任务

- C01 70 行台账、14 项缺口、7 条来源消费、依赖报告。
- C02 7 份分镜（17 章节）+ 7 份 8 拍时间轴。
- C03 7 份指导书（20 章节）+ 28 用例 + 42 条验证要求。
- C04 7 份脚本（14 章节、8 幕）+ 14 份字幕。
- C05 28 题 + 答案 + rubric + 提示 + 映射 + 7×4 测评。
- C06 7 节点 / 44 边 / 0 pending、7 组提示 / 14 诊断、15 条导入映射。

## 3 未完成 / 待补

- Work B DS01 正文/公式未推送：所有 block_id 空。
- 教材 §1.2–§1.4 多处只有目录；数据/ADT/空间/递归为 HIGH 缺口。
- 28 题未专家审核；复杂度/递归数值未独立复算。
- 媒体未渲染、实验未运行、视频未拍摄。
- 主定理为教学扩展，不在本批来源；不得称教材公式。
- W08 及后续路线尚未确认，不得凭空假定。

## 4 待审核事项

1. 28 题答案与解析逐题复核（3×4=12 项、n=100→10000、O(n log n)、O(2^n) 等）。
2. 7 份分镜的状态变量、交互节点、预测反馈。
3. 28 个参考用例与 42 条 VR 的可执行性。
4. 7 份脚本的旁白、公式顺序、字幕断句。
5. 7 节点 / 44 边的图谱口径。
6. 7 组提示与 14 条错因诊断的教学有效性。
7. 15 条导入映射与 scene props 契约。

## 5 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B DS01 正文 | PENDING | block_id、公式/定理/例题无法对齐 |
| 教材 §1.2–§1.4 正文 | 未取得 | 定义/五性/空间/递归只能按通行口径 |
| 主定理/递归式 | 不在本批来源 | 只能标“扩展”，不能当教材公式 |
| 工程 scene/import 契约 | 未冻结 | 动画/视频不可导入 |
| 后续 W08 路线 | 待确认 | 不得假定 DS02 章节映射 |

## 6 下一批

**W08**：DS02 线性表（12 点）由 Work A W03 已研究；启动前读 `ds02-source-map.csv`、`HANDOFF-TO-WORK-C.md` 与本 HANDOFF。若 Work B 正文仍未推送，继续预设计并登记缺口，不阻塞。

## 7 红线

- 不改 `main`，不覆盖 `content-assets/w07/work-c/DS01/` 之外的其他批次资产。
- 不伪造运行、渲染、审核、导入结果。
- 不把 `DESIGN_ONLY` 写成 `PASS`；不把 `CLUE_ONLY` 写成“教材原文”。
- 每个子批次独立 commit，提交信息带 `Content-Producer: Doubao-Work-C` 与 `Batch: W07`。
