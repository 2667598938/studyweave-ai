# HANDOFF-TO-CODEX · W05 / OS06 001–008

**From**：Doubao-Work-C
**To**：Codex / 审计与工程接入
**批次**：W05（OS06 全章 8 点）
**Branch**：`content/w05-c-os06-teaching-assets`
**Base**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`
**Head**：提交后见本分支最后一次提交
**状态**：`DRAFT_PREDESIGN / WORK_B_PENDING / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 本批交付

| 契约 | 文件 | 数量 | 状态 |
|---|---|---|---|
| C01 清点 | `inventory/existing-assets.csv` | 80 | 完成 |
| C01 缺口 | `inventory/asset-gap-register.csv` | 16 | 完成 |
| C01 来源 | `inventory/source-consumption.csv` | 8 | 完成 |
| C01 依赖 | `inventory/dependency-report.md` | 1 | 完成 |
| C02 动画索引 | `animations/animation-index.csv` | 8 | 完成 |
| C02 分镜 | `animations/storyboards/AN-OS06-001..008.md` | 8 | DESIGN_ONLY |
| C02 时间轴 | `animations/timelines/AN-OS06-001..008.csv` | 8 | DESIGN_TIMING |
| C03 实验索引 | `experiments/experiment-index.csv` | 8 | 完成 |
| C03 指导书 | `experiments/guides/EX-OS06-001..008.md` | 8 | GUIDE_ONLY |
| C03 用例 | `experiments/reference-cases.json` | 32 | 内部复算 |
| C03 验证 | `experiments/validation-requirements.csv` | 44 | NOT_RUN |
| C04 视频索引 | `videos/video-index.csv` | 8 | 完成 |
| C04 脚本 | `videos/scripts/VD-OS06-001..008.md` | 8 | SCRIPT_ONLY |
| C04 字幕 | `videos/subtitles/VD-OS06-001..008.srt/.vtt` | 16 | DESIGN_TIMING |
| C05 题审 | `questions/question-review.csv` | 32 | NEW / NOT_REVIEWED |
| C05 题干 | `questions/questions-revised.jsonl` | 32 | DRAFT |
| C05 答案 | `questions/answers-revised.jsonl` | 32 | DRAFT |
| C05 rubric | `questions/rubrics.jsonl` | 32 | 10 分制 |
| C05 提示 | `questions/hints.jsonl` | 32 | 锁定策略 |
| C05 映射 | `questions/revision-map.csv` | 32 | 全 NEW |
| C05 测评 | `assessment/pretest|independent-test|transfer|delayed-retest.jsonl` | 32 | 设计 |
| C06 图谱 | `graph/nodes.csv` / `edges.csv` / `pending-relations.csv` | 9 / 52 / 0 | PREDRAFT / NONE |
| C06 AI | `ai-teaching/scaffolded-hints.jsonl` / `error-diagnosis.jsonl` | 8 / 16 | DRAFT |
| C06 导入 | `import/media-field-mapping.csv` / `README.md` | 15 / 1 | NOT_IMPORTABLE |
| 质量 | `quality/*` | 3 | 结构校验 |
| 交付 | `BATCH-RECORD.json` / `manifest.json` / `SHA256SUMS.txt` | 3 | 生成 |

## 2 已完成任务

- C01 80 行台账、16 项缺口、8 条来源消费、依赖报告。
- C02 8 份分镜（17 章节）+ 8 份 8 拍时间轴。
- C03 8 份指导书（20 章节）+ 32 用例 + 45 条验证要求。
- C04 8 份脚本（14 章节、8 幕）+ 16 份字幕。
- C05 32 题 + 答案 + rubric + 提示 + 映射 + 8×5 测评。
- C06 9 节点 / 52 边 / 0 pending、8 组提示 / 16 诊断、15 条导入映射。

## 3 未完成 / 待补

- Work B OS06 正文/公式未推送：所有 block_id 空。
- 教材 6.5–6.7 多处只有目录；SPOOLing/设备分配/三种缓冲是 HIGH 缺口。
- 32 题未专家审核；中断次数/缓冲时序/命中率数值未独立复算。
- 媒体未渲染、实验未运行、视频未拍摄。
- 设备分配表字段与 SPOOLing 结构仅为示意。
- W06 及后续路线尚未确认，不得凭空假定。

## 4 待审核事项

1. 32 题答案与解析逐题复核（1KB/4B=256、N=8→7、h=0.9→0.19ms 等）。
2. 8 份分镜的状态变量、交互节点、预测反馈。
3. 32 个参考用例与 45 条 VR 的可执行性。
4. 8 份脚本的旁白、公式顺序、字幕断句。
5. 9 节点 / 52 边的图谱口径。
6. 8 组提示与 16 条错因诊断的教学有效性。
7. 15 条导入映射与 scene props 契约。

## 5 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B OS06 正文 | PENDING | block_id、公式/定理/例题无法对齐 |
| 教材 6.5–6.7 正文 | 未取得 | SPOOLing/设备分配/三种缓冲只能示意 |
| 设备分配/SPOOLing 实现 | 未验证 | 表字段/进程模型不可当实现规范 |
| 工程 scene/import 契约 | 未冻结 | 动画/视频不可导入 |
| 后续 W06 路线 | 未确认 | 不得假定章节映射 |

## 6 下一批

**W06**：待按 W01–W55 路线与 Work A 最新交接确认；不得凭空假定。启动前读 Work A 最新 source map、本 HANDOFF 与 W05 `README`/`quality`。

## 7 红线

- 不改 `main`，不覆盖 `content-assets/w05/work-c/OS06/` 之外的其他批次资产。
- 不伪造运行、渲染、审核、导入结果。
- 不把 `DESIGN_ONLY` 写成 `PASS`；不把 `CLUE_ONLY` 写成“教材原文”。
- 每个子批次独立 commit，提交信息带 `Content-Producer: Doubao-Work-C` 与 `Batch: W05`。
