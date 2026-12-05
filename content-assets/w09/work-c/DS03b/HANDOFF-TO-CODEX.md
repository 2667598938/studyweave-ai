# HANDOFF-TO-CODEX · W09b / DS03 007–012

**From**：Doubao-Work-C
**To**：Codex / 审计与工程接入
**批次**：W09b（DS03 中段 6 点）
**Branch**：`content/w09b-c-ds03b-teaching-assets`
**Base**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`
**Status**：`DRAFT_PREDESIGN / WORK_B_PENDING / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 本批交付

| 契约 | 文件 | 数量 | 状态 |
|---|---|---|---|
| C01 清点 | `inventory/existing-assets.csv` | 60 | 完成 |
| C01 缺口 | `inventory/asset-gap-register.csv` | 12 | 完成 |
| C01 来源 | `inventory/source-consumption.csv` | 6 | 完成 |
| C02 动画 | `animations/animation-index.csv` + 6 分镜 + 6 时间轴 | 6 | DESIGN_ONLY |
| C03 实验 | `experiments/experiment-index.csv` + 6 指导书 + 24 用例 + 36 VR | 6/24/36 | GUIDE_ONLY |
| C04 视频 | `videos/video-index.csv` + 6 脚本 + 12 字幕 | 6/12 | SCRIPT_ONLY |
| C05 题库 | 24 题 + 24 答案 + 24 rubric + 24 提示 + 24 映射 | 24 | DRAFT_NEW |
| C05 测评 | 前测/独立/迁移/延迟 + blueprint | 24/6 | 设计 |
| C06 图谱 | `graph/nodes.csv` / `edges.csv` / `pending-relations.csv` | 6/38/0 | PREDRAFT |
| C06 AI | `ai-teaching/scaffolded-hints.jsonl` / `error-diagnosis.jsonl` | 6/12 | DRAFT |
| C06 导入 | `import/media-field-mapping.csv` / `README.md` | 15/1 | NOT_IMPORTABLE |
| 质量 | `quality/*` | 3 | 结构校验 |
| 交付 | `BATCH-RECORD.json` / `manifest.json` / `SHA256SUMS.txt` | 3 | 生成 |

## 2 已完成任务

- C01 60 行台账、12 项缺口、6 条来源消费、依赖报告。
- C02 6 份分镜（17 章节）+ 6 份 8 拍时间轴。
- C03 6 份指导书（20 章节）+ 24 用例 + 36 条验证要求。
- C04 6 份脚本（14 章节、8 幕）+ 12 份字幕。
- C05 24 题 + 答案 + rubric + 提示 + 映射 + 6×4 测评。
- C06 6 节点 / 38 边 / 0 pending、6 组提示 / 12 诊断、15 条导入映射。

## 3 未完成 / 待补

- Work B DS03 正文/公式未推送：所有 block_id 空。
- 教材 §3.3/§3.4.2/§3.4.3 多处只有目录；递归/队列/双端队列为 HIGH 缺口。
- 24 题未专家审核；递归深度/队列边界/互实现未独立复算。
- 媒体未渲染、实验未运行、视频未拍摄。
- DS03 013–017 尚未生产。
- W09c/W09d 路线尚未确认。

## 4 待审核事项

1. 24 题答案与解析（fact(5)、假溢出、cap=8 最多 7、唯一结点 tail、互实现复杂度）。
2. 6 份分镜的状态变量、交互节点、预测反馈。
3. 24 个参考用例与 36 条 VR 的可执行性。
4. 6 份脚本的旁白、公式顺序、字幕断句。
5. 6 节点 / 38 边的图谱口径。
6. 6 组提示与 12 条错因诊断。
7. 15 条导入映射与 scene props 契约。

## 5 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B DS03 正文 | PENDING | block_id、公式/定理/例题无法对齐 |
| 教材 §3.3/§3.4.2/§3.4.3 正文 | 未取得 | 递归/队列/双端队列只能按通行算法 |
| 栈队列互实现直接文本 | 缺失 | 只能按通行推导 |
| 工程 scene/import 契约 | 未冻结 | 动画/视频不可导入 |
| W09c 路线 | 未确认 | 下一批待定 |

## 6 下一批

**W09c（建议）**：DS03 013–017（数组地址计算、对称矩阵压缩、三角矩阵压缩、三对角矩阵压缩、稀疏矩阵存储）。启动前读 `ds03-source-map.csv` 013–017 行、Work A `HANDOFF-TO-WORK-C.md` 与本 HANDOFF；矩阵公式按 `CLUE_ONLY_VERSION_UNMATCHED` 处理，待 Work B 复核。

## 7 红线

- 不改 `main`，不覆盖 `content-assets/w09/work-c/DS03b/` 之外的其他批次资产。
- 不伪造运行、渲染、审核、导入结果。
- 不把 `DESIGN_ONLY` 写成 `PASS`；不把样张公式写成教材原文。
- 本包只覆盖 007–012，不得声称“DS03 全章完成”。
