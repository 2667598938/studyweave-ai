# W02b · OS03 007–012 教学资源预设计包

**Work C / 内容生产中心**
**批次**：W02b（OS03 经典同步问题 + 条件变量 + 死锁四条件）
**生产者**：`Content-Producer: Doubao-Work-C`
**分支**：`content/w02b-c-os03b-teaching-assets`
**基准**：`08449e5`（main）
**状态**：`FORMAT_OK / PREDESIGN / WORK_B_PENDING / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 批次记录

| 项 | 内容 |
|---|---|
| 批次编号 | W02b |
| 生产者 | Doubao-Work-C |
| 基准提交 | `08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6` |
| Work A 依据 | `607414e`，`content-assets/w01/work-a/os03-research-outline.md` |
| 交付目录 | `content-assets/w02/work-c/OS03b/` |
| 知识点 | `K-OS03-007..012`（6 个；W02a 已做 001–006） |
| 已完成 | C01–C06 生成；结构校验；manifest/SHA；commit/push/回读 |
| 未完成 | Work B 正文/公式对齐；媒体/实验/视频实现；专家审核；导入 |
| 待审核 | 全部学科内容、媒体、实验、题库 |
| 依赖缺口 | Work B OS03 正文/公式未推送；管程 2027 定位未定 |
| 下一批 | W02c：`K-OS03-013..017`（资源分配图、预防、银行家、安全序列、检测解除） |

## 2 范围

| ID | 知识点 | 2027 定位 | 核心 |
|---|---|---|---|
| K-OS03-007 | 生产者-消费者 | 必考经典问题 | empty/full/mutex 三信号量、P 顺序 |
| K-OS03-008 | 读者-写者 | 必考经典问题 | readcount/rw、读者优先/写者优先 |
| K-OS03-009 | 哲学家进餐 | 必考经典问题 | 循环等待、资源有序/限流/仲裁/AND |
| K-OS03-010 | 管程 | 历史/扩展 | 自动互斥、入口/条件队列、Mesa/Hoare |
| K-OS03-011 | 条件变量 | 必考 | wait 原子释放锁、signal/broadcast、丢失唤醒 |
| K-OS03-012 | 死锁四条件 | 必考 | 四条件必要非充分；单实例环=死锁 |

**K-OS03-010 不是 2027 必考**：2027 转载件未列管程，本包按历史/扩展处理；正式原件到达后再定分类。

## 3 目录

```
OS03b/
├── README.md
├── HANDOFF-TO-CODEX.md
├── manifest.json
├── SHA256SUMS.txt
├── inventory/           # 60 行台账、15 项缺口、6 条来源消费
├── animations/          # 6 分镜 + 6 时间轴
├── experiments/         # 6 指导书 + 24 用例 + 30 验证要求
├── videos/              # 6 脚本 + 6 SRT + 6 VTT
├── questions/           # 24 题 + 答案 + rubric + 提示 + 映射
├── assessment/          # 前测/独立/迁移/延迟 + blueprint
├── graph/               # 9 节点 / 41 边 / 4 待解析
├── ai-teaching/         # 6 组三级提示 + 12 条错因
├── import/              # 15 条字段映射
└── quality/             # 质量报告、结构校验、技术待办
```

## 4 实际数量

| 资源 | 数量 |
|---|---|
| 知识点台账 | 6 × 10 类 = 60 行 |
| 缺口 | 15 项 |
| 动画 | 6 分镜 / 6 时间轴 |
| 实验 | 6 指导书 / 24 用例 / 30 验证要求 |
| 视频 | 6 脚本 / 12 字幕 |
| 题库 | 24 题 / 24 答案 / 24 rubric / 24 提示 |
| 测评 | 6×4 + 6 行 blueprint |
| 图谱 | 9 节点 / 41 边 / 4 待解析 |
| AI 教学 | 6 组提示 / 12 条诊断 |
| 导入映射 | 15 条 |

## 5 状态口径

- 所有资产：`DRAFT_PREDESIGN` / `WORK_B_PENDING`。
- 题目：`DRAFT_NEW`、`NOT_REVIEWED`；不是旧题修订。
- 动画：`DESIGN_ONLY`、`NOT_RENDERED`。
- 实验：`GUIDE_ONLY_NOT_IMPLEMENTED`；30 条 VR 全 `NOT_RUN`。
- 视频：`SCRIPT_ONLY`；字幕是设计时间轴，不是实测。
- 图谱：6 个本包节点 `DESIGN_PREDRAFT`；3 个外部节点 `EXTERNAL_REFERENCE`。
- 导入：`NOT_IMPORTABLE`。

## 6 主要缺口

1. Work B OS03 正文/公式未推送，block_id 全空。
2. 管程 2027 定位未定；本包只作历史/扩展。
3. 2027 大纲为转载件；汤小丹正文未取得。
4. 公式为 `DERIVED_PENDING`，不能标“教材原文”。
5. 媒体/实验/视频未实现，题库未专家审核。
6. 4 条跨章关系待 W02c 解析。

详见 `inventory/dependency-report.md` 与 `quality/technical-verification-backlog.csv`。

## 7 校验

`quality/format-validation-w02b.json` 覆盖 92 项：文件存在、行数、JSONL 唯一、rubric 总分=10、图谱引用、时间轴单调、章节齐全、字幕 8 cue、交叉引用。

**格式通过不等于学科验收**；在最终 55 批审计前不得标 `PASS/VERIFIED/已验收`。
