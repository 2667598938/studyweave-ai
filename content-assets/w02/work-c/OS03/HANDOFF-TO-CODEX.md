# HANDOFF-TO-CODEX · W02a / OS03

**From**：Doubao-Work-C
**To**：Codex / 审计与工程接入
**批次**：W02a（OS03 前 6 个知识点）
**Branch**：`content/w02-c-os03-teaching-assets`
**Base**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`
**Head**：提交前填 `git rev-parse HEAD`
**状态**：`DRAFT_PREDESIGN / WORK_B_PENDING / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 本批交付

| 契约 | 文件 | 数量 | 状态 |
|---|---|---|---|
| C01 清点 | `inventory/existing-assets.csv` | 60 | 完成 |
| C01 缺口 | `inventory/asset-gap-register.csv` | 15 | 完成 |
| C01 来源 | `inventory/source-consumption.csv` | 6 | 完成 |
| C01 依赖 | `inventory/dependency-report.md` | 1 | 完成 |
| C02 动画索引 | `animations/animation-index.csv` | 6 | 完成 |
| C02 分镜 | `animations/storyboards/AN-OS03-001..006.md` | 6 | DESIGN_ONLY |
| C02 时间轴 | `animations/timelines/AN-OS03-001..006.csv` | 6 | DESIGN_TIMING |
| C03 实验索引 | `experiments/experiment-index.csv` | 6 | 完成 |
| C03 指导书 | `experiments/guides/EX-OS03-001..006.md` | 6 | GUIDE_ONLY |
| C03 用例 | `experiments/reference-cases.json` | 20 | 内部复算 |
| C03 验证 | `experiments/validation-requirements.csv` | 30 | NOT_RUN |
| C04 视频索引 | `videos/video-index.csv` | 6 | 完成 |
| C04 脚本 | `videos/scripts/VD-OS03-001..006.md` | 6 | SCRIPT_ONLY |
| C04 字幕 | `videos/subtitles/VD-OS03-001..006.srt/.vtt` | 12 | DESIGN_TIMING |
| C05 题审 | `questions/question-review.csv` | 24 | NEW / NOT_REVIEWED |
| C05 题干 | `questions/questions-revised.jsonl` | 24 | DRAFT |
| C05 答案 | `questions/answers-revised.jsonl` | 24 | DRAFT |
| C05 rubric | `questions/rubrics.jsonl` | 24 | 10 分制 |
| C05 提示 | `questions/hints.jsonl` | 24 | 锁定策略 |
| C05 映射 | `questions/revision-map.csv` | 24 | 全 NEW |
| C05 测评 | `assessment/pretest|independent-test|transfer|delayed-retest.jsonl` | 24 | 设计 |
| C06 图谱 | `graph/nodes.csv` / `edges.csv` / `pending-relations.csv` | 9 / 39 / 6 | PREDRAFT |
| C06 AI | `ai-teaching/scaffolded-hints.jsonl` / `error-diagnosis.jsonl` | 6 / 12 | DRAFT |
| C06 导入 | `import/media-field-mapping.csv` / `README.md` | 15 / 1 | NOT_IMPORTABLE |
| 质量 | `quality/*` | 3 | 已完成（92/92） |
| 交付 | `manifest.json` / `SHA256SUMS.txt` | 2 | 70 文件 / 285,304 B |

## 2 已完成任务

- C01 清点 60 行、15 项缺口、6 条来源消费、依赖报告。
- C02 6 份分镜（16 章节）+ 6 份逐拍时间轴。
- C03 6 份指导书（21 章节）+ 20 用例 + 30 条验证要求。
- C04 6 份脚本（15 章节、8 幕）+ 12 份字幕。
- C05 24 题 + 答案 + rubric + 提示 + 映射 + 6×5 测评。
- C06 9 节点 / 39 边 / 6 待解析、6 组提示 / 12 诊断、15 条导入映射。
- 修正 K-006 变式答案：`S0=1`，`P,P,V,P,V` → 终态 `S=0`、队列空。

## 3 未完成 / 待补

- Work B OS03 正文/公式未推送：所有 block_id 空，资产只能 `WORK_B_PENDING`。
- 6 条跨章关系 007–013 未解析。
- 媒体未渲染、实验未运行、视频未拍摄、题库未专家审核。
- ~~quality 校验、manifest/SHA~~；commit/push/回读。
- W02b（007–012）、W02c（013–017）未开始。

## 4 待审核事项

1. 24 题答案与解析逐题复核（尤其 K-005 数值、K-006 PV 状态）。
2. 6 份分镜的状态变量、交互节点、预测反馈。
3. 20 个参考用例与 30 条 VR 的可执行性。
4. 6 份脚本的旁白、公式顺序、字幕断句。
5. 9 节点 / 39 边 / 6 待解析的图谱口径。
6. 6 组提示与 12 条错因诊断的教学有效性。
7. 15 条导入映射与 scene props 契约。

## 5 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B OS03 正文 | PENDING | block_id、公式/定理/例题无法对齐 |
| 2027 大纲原件 | 转载件 | 考纲口径只能标“据转载件” |
| 汤小丹《计算机操作系统》正文 | 未取得 | 公式/页码定位不足 |
| 工程 scene/import 契约 | 未冻结 | 动画/视频不可导入 |
| W02b/W02c | 未生产 | 6 条 pending 无法解析 |

## 6 下一批

**W02b**：`K-OS03-007..012`（生产者消费者、读者写者、哲学家、管程、条件变量、死锁四条件）。
入口：先读本 HANDOFF、`inventory/dependency-report.md`、Work B 最新提交；沿用本包 ID 规则与状态口径。

## 7 红线

- 不改 `main`，不覆盖 `content-assets/w01/work-c/OS02/` 与 Work A/B 目录。
- 不伪造运行、渲染、审核、导入结果。
- 不把 `DESIGN_ONLY` 写成 `PASS`；不把 `DERIVED` 写成“教材原文”。
- 每个子批次独立 commit，提交信息带 `Content-Producer: Doubao-Work-C` 与 `Batch: W02a`。
