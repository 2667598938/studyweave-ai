# HANDOFF-TO-CODEX · W04a / OS05 001–008

**From**：Doubao-Work-C
**To**：Codex / 审计与工程接入
**批次**：W04a（文件系统基础）
**Branch**：`content/w04a-c-os05a-teaching-assets`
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
| C02 分镜 | `animations/storyboards/AN-OS05-001..008.md` | 8 | DESIGN_ONLY |
| C02 时间轴 | `animations/timelines/AN-OS05-001..008.csv` | 8 | DESIGN_TIMING |
| C03 实验索引 | `experiments/experiment-index.csv` | 8 | 完成 |
| C03 指导书 | `experiments/guides/EX-OS05-001..008.md` | 8 | GUIDE_ONLY |
| C03 用例 | `experiments/reference-cases.json` | 32 | 内部复算 |
| C03 验证 | `experiments/validation-requirements.csv` | 41 | NOT_RUN |
| C04 视频索引 | `videos/video-index.csv` | 8 | 完成 |
| C04 脚本 | `videos/scripts/VD-OS05-001..008.md` | 8 | SCRIPT_ONLY |
| C04 字幕 | `videos/subtitles/VD-OS05-001..008.srt/.vtt` | 16 | DESIGN_TIMING |
| C05 题审 | `questions/question-review.csv` | 32 | NEW / NOT_REVIEWED |
| C05 题干 | `questions/questions-revised.jsonl` | 32 | DRAFT |
| C05 答案 | `questions/answers-revised.jsonl` | 32 | DRAFT |
| C05 rubric | `questions/rubrics.jsonl` | 32 | 10 分制 |
| C05 提示 | `questions/hints.jsonl` | 32 | 锁定策略 |
| C05 映射 | `questions/revision-map.csv` | 32 | 全 NEW |
| C05 测评 | `assessment/pretest|independent-test|transfer|delayed-retest.jsonl` | 32 | 设计 |
| C06 图谱 | `graph/nodes.csv` / `edges.csv` / `pending-relations.csv` | 9 / 52 / 1 | PREDRAFT / NEXT_SUBBATCH |
| C06 AI | `ai-teaching/scaffolded-hints.jsonl` / `error-diagnosis.jsonl` | 8 / 16 | DRAFT |
| C06 导入 | `import/media-field-mapping.csv` / `README.md` | 15 / 1 | NOT_IMPORTABLE |
| 质量 | `quality/*` | 3 | 结构校验 |
| 交付 | `BATCH-RECORD.json` / `manifest.json` / `SHA256SUMS.txt` | 3 | 生成 |

## 2 已完成任务

- C01 80 行台账、16 项缺口、8 条来源消费、依赖报告。
- C02 8 份分镜（17 章节）+ 8 份 8 拍时间轴。
- C03 8 份指导书（21 章节）+ 32 用例 + 41 条验证要求。
- C04 8 份脚本（15 章节、8 幕）+ 16 份字幕。
- C05 32 题 + 答案 + rubric + 提示 + 映射 + 8×5 测评。
- C06 9 节点 / 52 边 / 1 待办、8 组提示 / 16 诊断、15 条导入映射。

## 3 未完成 / 待补

- Work B OS05 正文/公式未推送：所有 block_id 空。
- 6 个知识点教材正文 TOC_ONLY；FCB/inode 未学科裁决。
- 32 题未专家审核；容量/块数/权限数值未独立复算。
- 媒体未渲染、实验未运行、视频未拍摄。
- OS05 两包未合并；W04a 1 条 pending 待 W04b 009。
- W05 尚未确定，不得凭空假定。

## 4 待审核事项

1. 32 题答案与解析逐题复核（记录偏移、跨块、目录容量、inode 最大文件、nlink、rwx、分配开销）。
2. 8 份分镜的状态变量、交互节点、预测反馈。
3. 32 个参考用例与 41 条 VR 的可执行性。
4. 8 份脚本的旁白、公式顺序、字幕断句。
5. 9 节点 / 52 边 / 1 待办的图谱口径。
6. 8 组提示与 16 条错因诊断的教学有效性。
7. 15 条导入映射与 scene props 契约。

## 5 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B OS05 正文 | PENDING | block_id、公式/定理/例题无法对齐 |
| 教材 7.x/8.1 正文 | 未取得 | 6 点 TOC_ONLY |
| FCB/inode 裁决 | 未做 | 不能写“FCB=inode” |
| 2027 大纲原件 | 转载件 | 范围只能标“据转载件” |
| 工程 scene/import 契约 | 未冻结 | 动画/视频不可导入 |
| OS05 两包合并 | 未做 | 1 条 pending 未回填 |

## 6 下一批

**W04b**：OS05 009–016（空闲空间位图、文件系统层次、VFS、挂载、打开文件表、磁盘调度、格式化、SSD 磨损均衡）。启动前读 Work A `os05-source-map.csv` 009–016 行、本 HANDOFF 与 W04a `README`/`quality`。

## 7 红线

- 不改 `main`，不覆盖 `content-assets/w04/work-c/OS05b/` 或其他批次资产。
- 不伪造运行、渲染、审核、导入结果。
- 不把 `DESIGN_ONLY` 写成 `PASS`；不把 `DERIVED` 写成“教材原文”。
- 每个子批次独立 commit，提交信息带 `Content-Producer: Doubao-Work-C` 与 `Batch: W04a`。
