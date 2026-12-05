# HANDOFF-TO-CODEX · W02b / OS03 007–012

**From**：Doubao-Work-C
**To**：Codex / 审计与工程接入
**批次**：W02b（OS03 经典同步问题 + 条件变量 + 死锁四条件）
**Branch**：`content/w02b-c-os03b-teaching-assets`
**Base**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`
**Head**：提交后见本分支最后一次提交
**状态**：`DRAFT_PREDESIGN / WORK_B_PENDING / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 本批交付

| 契约 | 文件 | 数量 | 状态 |
|---|---|---|---|
| C01 清点 | `inventory/existing-assets.csv` | 60 | 完成 |
| C01 缺口 | `inventory/asset-gap-register.csv` | 15 | 完成 |
| C01 来源 | `inventory/source-consumption.csv` | 6 | 完成 |
| C01 依赖 | `inventory/dependency-report.md` | 1 | 完成 |
| C02 动画索引 | `animations/animation-index.csv` | 6 | 完成 |
| C02 分镜 | `animations/storyboards/AN-OS03-007..012.md` | 6 | DESIGN_ONLY |
| C02 时间轴 | `animations/timelines/AN-OS03-007..012.csv` | 6 | DESIGN_TIMING |
| C03 实验索引 | `experiments/experiment-index.csv` | 6 | 完成 |
| C03 指导书 | `experiments/guides/EX-OS03-007..012.md` | 6 | GUIDE_ONLY |
| C03 用例 | `experiments/reference-cases.json` | 24 | 内部复算 |
| C03 验证 | `experiments/validation-requirements.csv` | 30 | NOT_RUN |
| C04 视频索引 | `videos/video-index.csv` | 6 | 完成 |
| C04 脚本 | `videos/scripts/VD-OS03-007..012.md` | 6 | SCRIPT_ONLY |
| C04 字幕 | `videos/subtitles/VD-OS03-007..012.srt/.vtt` | 12 | DESIGN_TIMING |
| C05 题审 | `questions/question-review.csv` | 24 | NEW / NOT_REVIEWED |
| C05 题干 | `questions/questions-revised.jsonl` | 24 | DRAFT |
| C05 答案 | `questions/answers-revised.jsonl` | 24 | DRAFT |
| C05 rubric | `questions/rubrics.jsonl` | 24 | 10 分制 |
| C05 提示 | `questions/hints.jsonl` | 24 | 锁定策略 |
| C05 映射 | `questions/revision-map.csv` | 24 | 全 NEW |
| C05 测评 | `assessment/pretest|independent-test|transfer|delayed-retest.jsonl` | 24 | 设计 |
| C06 图谱 | `graph/nodes.csv` / `edges.csv` / `pending-relations.csv` | 9 / 41 / 4 | PREDRAFT |
| C06 AI | `ai-teaching/scaffolded-hints.jsonl` / `error-diagnosis.jsonl` | 6 / 12 | DRAFT |
| C06 导入 | `import/media-field-mapping.csv` / `README.md` | 15 / 1 | NOT_IMPORTABLE |
| 质量 | `quality/*` | 3 | 92/92 |
| 交付 | `manifest.json` / `SHA256SUMS.txt` | 2 | 生成 |

## 2 已完成任务

- C01 60 行台账、15 项缺口、6 条来源消费、依赖报告。
- C02 6 份分镜（16 章节）+ 6 份 8 拍时间轴。
- C03 6 份指导书（21 章节）+ 24 用例 + 30 条验证要求。
- C04 6 份脚本（15 章节、8 幕）+ 12 份字幕。
- C05 24 题 + 答案 + rubric + 提示 + 映射 + 6×5 测评。
- C06 9 节点 / 41 边 / 4 待解析、6 组提示 / 12 诊断、15 条导入映射。

## 3 未完成 / 待补

- Work B OS03 正文/公式未推送：所有 block_id 空。
- 4 条跨章关系 013–016 未解析。
- 媒体未渲染、实验未运行、视频未拍摄、题库未专家审核。
- W02c（013–017）未开始。

## 4 待审核事项

1. 24 题答案与解析逐题复核（尤其 K-007 P 顺序、K-010 Mesa/Hoare、K-012 多实例）。
2. 6 份分镜的状态变量、交互节点、预测反馈。
3. 24 个参考用例与 30 条 VR 的可执行性。
4. 6 份脚本的旁白、公式顺序、字幕断句。
5. 9 节点 / 41 边 / 4 待解析的图谱口径。
6. 6 组提示与 12 条错因诊断的教学有效性。
7. 15 条导入映射与 scene props 契约。

## 5 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B OS03 正文 | PENDING | block_id、公式/定理/例题无法对齐 |
| 2027 大纲原件 | 转载件 | 管程定位只能标历史/扩展 |
| 汤小丹《计算机操作系统》正文 | 未取得 | 公式/页码定位不足 |
| 工程 scene/import 契约 | 未冻结 | 动画/视频不可导入 |
| W02c | 未生产 | 4 条 pending 无法解析 |

## 6 下一批

**W02c**：`K-OS03-013..017`（资源分配图、死锁预防、银行家算法、安全序列、死锁检测与解除）。
入口：先读本 HANDOFF、`inventory/dependency-report.md`、Work B 最新提交；沿用 ID 规则与状态口径。

## 7 红线

- 不改 `main`，不覆盖 `OS03/`、`OS03b/` 其他批次资产。
- 不伪造运行、渲染、审核、导入结果。
- 不把 `DESIGN_ONLY` 写成 `PASS`；不把 `DERIVED` 写成“教材原文”。
- 不把管程标成 2027 必考。
- 每个子批次独立 commit，提交信息带 `Content-Producer: Doubao-Work-C` 与 `Batch: W02b`。
