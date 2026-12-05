# HANDOFF-TO-CODEX · W03c / OS04 017–023

**From**：Doubao-Work-C
**To**：Codex / 审计与工程接入
**批次**：W03c（FIFO、LRU、Clock、Belady 异常、工作集、抖动、mmap）
**Branch**：`content/w03c-c-os04a-teaching-assets`
**Base**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`
**Head**：提交后见本分支最后一次提交
**状态**：`DRAFT_PREDESIGN / WORK_B_PENDING / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 本批交付

| 契约 | 文件 | 数量 | 状态 |
|---|---|---|---|
| C01 清点 | `inventory/existing-assets.csv` | 70 | 完成 |
| C01 缺口 | `inventory/asset-gap-register.csv` | 15 | 完成 |
| C01 来源 | `inventory/source-consumption.csv` | 7 | 完成 |
| C01 依赖 | `inventory/dependency-report.md` | 1 | 完成 |
| C02 动画索引 | `animations/animation-index.csv` | 7 | 完成 |
| C02 分镜 | `animations/storyboards/AN-OS04-017..023.md` | 7 | DESIGN_ONLY |
| C02 时间轴 | `animations/timelines/AN-OS04-017..023.csv` | 7 | DESIGN_TIMING |
| C03 实验索引 | `experiments/experiment-index.csv` | 7 | 完成 |
| C03 指导书 | `experiments/guides/EX-OS04-017..023.md` | 7 | GUIDE_ONLY |
| C03 用例 | `experiments/reference-cases.json` | 28 | 内部复算 |
| C03 验证 | `experiments/validation-requirements.csv` | 33 | NOT_RUN |
| C04 视频索引 | `videos/video-index.csv` | 7 | 完成 |
| C04 脚本 | `videos/scripts/VD-OS04-017..023.md` | 7 | SCRIPT_ONLY |
| C04 字幕 | `videos/subtitles/VD-OS04-017..023.srt/.vtt` | 14 | DESIGN_TIMING |
| C05 题审 | `questions/question-review.csv` | 28 | NEW / NOT_REVIEWED |
| C05 题干 | `questions/questions-revised.jsonl` | 28 | DRAFT |
| C05 答案 | `questions/answers-revised.jsonl` | 28 | DRAFT |
| C05 rubric | `questions/rubrics.jsonl` | 28 | 10 分制 |
| C05 提示 | `questions/hints.jsonl` | 28 | 锁定策略 |
| C05 映射 | `questions/revision-map.csv` | 28 | 全 NEW |
| C05 测评 | `assessment/pretest|independent-test|transfer|delayed-retest.jsonl` | 28 | 设计 |
| C06 图谱 | `graph/nodes.csv` / `edges.csv` / `pending-relations.csv` | 10 / 47 / 7 | PREDRAFT / MERGE_AUDIT |
| C06 AI | `ai-teaching/scaffolded-hints.jsonl` / `error-diagnosis.jsonl` | 7 / 14 | DRAFT |
| C06 导入 | `import/media-field-mapping.csv` / `README.md` | 15 / 1 | NOT_IMPORTABLE |
| 质量 | `quality/*` | 3 | 结构校验 |
| 交付 | `BATCH-RECORD.json` / `manifest.json` / `SHA256SUMS.txt` | 3 | 生成 |

## 2 已完成任务

- C01 70 行台账、15 项缺口、7 条来源消费、依赖报告。
- C02 7 份分镜（17 章节）+ 7 份 8 拍时间轴。
- C03 7 份指导书（21 章节）+ 28 用例 + 33 条验证要求。
- C04 7 份脚本（15 章节、8 幕）+ 14 份字幕。
- C05 28 题 + 答案 + rubric + 提示 + 映射 + 7×5 测评。
- C06 10 节点 / 47 边 / 7 合并待办、7 组提示 / 14 诊断、15 条导入映射。

## 3 未完成 / 待补

- Work B OS04 正文/公式未推送：所有 block_id 空。
- Clock 教材正文 TOC_ONLY；缺页/Belady/工作集数值未独立复算；28 题未专家审核。
- 媒体未渲染、实验未运行、视频未拍摄。
- OS04 三包未合并；W03a/W03b/W03c 的 pending 未回填。
- W04 尚未确定，不得凭空假定。

## 4 待审核事项

1. 28 题答案与解析逐题复核（尤其 FIFO/LRU 缺页数、Belady、工作集窗口、mmap 语义）。
2. 7 份分镜的状态变量、交互节点、预测反馈。
3. 28 个参考用例与 33 条 VR 的可执行性。
4. 7 份脚本的旁白、公式顺序、字幕断句。
5. 10 节点 / 47 边 / 7 合并待办的图谱口径。
6. 7 组提示与 14 条错因诊断的教学有效性。
7. 15 条导入映射与 scene props 契约。

## 5 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B OS04 正文 | PENDING | block_id、公式/定理/例题无法对齐 |
| 2027 大纲原件 | 转载件 | 范围只能标“据转载件” |
| 汤小丹正文 | 未取得 | Clock 口径不足 |
| 2025 Q27/Q30 | 回忆版 | 不能称官方真题 |
| 工程 scene/import 契约 | 未冻结 | 动画/视频不可导入 |
| OS04 三包合并 | 未做 | 13 条跨包 pending 未回填 |

## 6 下一批

**W04**：需按项目已确定的 W01–W55 路线与 Work A 最新交接确认章节；当前不得凭空假定 W04=OS05。启动前读 Work A 最新提交、本 HANDOFF 与 W03c `README`/`quality`。

## 7 红线

- 不改 `main`，不覆盖 `content-assets/w03/work-c/OS04a/`、`OS04b/` 或其他批次资产。
- 不伪造运行、渲染、审核、导入结果。
- 不把 `DESIGN_ONLY` 写成 `PASS`；不把 `DERIVED` 写成“教材原文”。
- 每个子批次独立 commit，提交信息带 `Content-Producer: Doubao-Work-C` 与 `Batch: W03c`。
