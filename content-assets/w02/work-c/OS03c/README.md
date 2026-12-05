# W02c · OS03 013–017 教学资源预设计包

**Work C / 内容生产中心**
**批次**：W02c（OS03 资源分配图、预防、银行家、安全序列、检测解除）
**生产者**：`Content-Producer: Doubao-Work-C`
**分支**：`content/w02c-c-os03c-teaching-assets`
**基准**：`08449e5`（main）
**状态**：`FORMAT_OK / PREDESIGN / WORK_B_PENDING / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 批次记录

| 项 | 内容 |
|---|---|
| 批次编号 | W02c |
| 生产者 | Doubao-Work-C |
| 基准提交 | `08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6` |
| Work A 依据 | `607414e`，`content-assets/w01/work-a/os03-research-outline.md` |
| 交付目录 | `content-assets/w02/work-c/OS03c/` |
| 知识点 | `K-OS03-013..017`（5 个；OS03 收尾） |
| 已完成 | C01–C06 生成；89 项结构校验；manifest/SHA；commit/push/回读 |
| 未完成 | Work B 正文/公式对齐；媒体/实验/视频实现；专家审核/数值复算；导入 |
| 待审核 | 全部学科内容、媒体、实验、题库 |
| 依赖缺口 | Work B OS03 正文/公式未推送；银行家数值未独立复算 |
| 下一批 | W03（按已确定路线；启动前读 Work A/Work B 最新交接） |

## 2 范围

| ID | 知识点 | 核心 |
|---|---|---|
| K-OS03-013 | 资源分配图 | 进程/资源节点、分配/请求边、单实例环⇔死锁、多实例化简 |
| K-OS03-014 | 死锁预防 | 四条件各拆一种；全局有序/一次性申请/抢占/SPOOLing |
| K-OS03-015 | 银行家算法 | Need=Max−Allocation、Work 安全检查、请求试分配 |
| K-OS03-016 | 安全状态与安全序列 | 安全序列定义、不唯一、安全≠实际调度 |
| K-OS03-017 | 死锁检测与解除 | 等待图/化简、检测时机、终止/抢占/回滚 |

**OS03 闭合说明**：W02a 做 001–006，W02b 做 007–012，W02c 做 013–017；17 个知识点均有教学资产预设计。三包合并后才是完整 OS03，单包不能冒充全章。

## 3 目录

```
OS03c/
├── README.md
├── HANDOFF-TO-CODEX.md
├── manifest.json
├── SHA256SUMS.txt
├── inventory/           # 50 行台账、15 项缺口、5 条来源消费
├── animations/          # 5 分镜 + 5 时间轴
├── experiments/         # 5 指导书 + 20 用例 + 25 验证要求
├── videos/              # 5 脚本 + 5 SRT + 5 VTT
├── questions/           # 20 题 + 答案 + rubric + 提示 + 映射
├── assessment/          # 前测/独立/迁移/延迟 + blueprint
├── graph/               # 8 节点 / 34 边 / 0 待解析
├── ai-teaching/         # 5 组三级提示 + 10 条错因
├── import/              # 15 条字段映射
└── quality/             # 质量报告、结构校验、技术待办
```

## 4 实际数量

| 资源 | 数量 |
|---|---|
| 知识点台账 | 5 × 10 类 = 50 行 |
| 缺口 | 15 项 |
| 动画 | 5 分镜 / 5 时间轴 |
| 实验 | 5 指导书 / 20 用例 / 25 验证要求 |
| 视频 | 5 脚本 / 10 字幕 |
| 题库 | 20 题 / 20 答案 / 20 rubric / 20 提示 |
| 测评 | 5×4 + 5 行 blueprint |
| 图谱 | 8 节点 / 34 边 / 0 待解析 |
| AI 教学 | 5 组提示 / 10 条诊断 |
| 导入映射 | 15 条 |

## 5 状态口径

- 所有资产：`DRAFT_PREDESIGN` / `WORK_B_PENDING`。
- 题目：`DRAFT_NEW`、`NOT_REVIEWED`；不是旧题修订。
- 动画：`DESIGN_ONLY`、`NOT_RENDERED`。
- 实验：`GUIDE_ONLY_NOT_IMPLEMENTED`；25 条 VR 全 `NOT_RUN`。
- 视频：`SCRIPT_ONLY`；字幕是设计时间轴，不是实测。
- 图谱：5 个本包节点 `DESIGN_PREDRAFT`；3 个外部节点 `EXTERNAL_REFERENCE`。
- 导入：`NOT_IMPORTABLE`。

## 6 主要缺口

1. Work B OS03 正文/公式未推送，block_id 全空。
2. 银行家算法数值为自算，未独立复算/专家审核。
3. 2027 大纲为转载件；汤小丹正文未取得。
4. 公式为 `DERIVED_PENDING`，不能标“教材原文”。
5. 媒体/实验/视频未实现，题库未专家审核。
6. W02b 四条关系需在合并审计时回填。

详见 `inventory/dependency-report.md` 与 `quality/technical-verification-backlog.csv`。

## 7 校验

`quality/format-validation-w02c.json` 覆盖 89 项：文件存在、行数、JSONL 唯一、rubric 总分=10、图谱引用、时间轴单调、章节齐全、字幕 8 cue、交叉引用。

**格式通过不等于学科验收**；在最终 55 批审计前不得标 `PASS/VERIFIED/已验收`。
