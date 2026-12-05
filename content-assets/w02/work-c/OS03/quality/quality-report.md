# W02a · OS03 教学资源预设计质量报告

**批次**：W02a（OS03 前 6 个知识点）
**生产者**：`Content-Producer: Doubao-Work-C`
**基准**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`（main）
**Work A 参考**：`607414e` / `content-assets/w01/work-a/os03-research-outline.md`
**分支**：`content/w02-c-os03-teaching-assets`
**状态**：`FORMAT_OK / PREDESIGN / WORK_B_PENDING / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 结论先行

W02a 完成了 OS03 前 6 个知识点（K-OS03-001..006）的**教学资源预设计**：
6 份动画分镜 + 6 份时间轴、6 份实验指导书 + 20 个参考用例 + 30 条验证要求、6 份视频脚本 + 12 份字幕、24 道原创题 + 24 条答案 + 24 条 rubric + 24 条提示、6 组测评关系、9 节点/39 边/6 条待解析、6 组三级提示 + 12 条错因诊断、15 条导入映射。

**这不是“OS03 已完成”**：Work B 的 OS03 正文/公式尚未推送；本轮所有资产标 `DRAFT_PREDESIGN` / `WORK_B_PENDING`，不能当已对齐正文的成品。

## 2 范围与复用

| 项 | 值 |
|---|---|
| 本轮知识点 | 6 / 17（001–006） |
| 未生产 | 007–017（W02b/W02c） |
| Work A 来源 | `W01A-OS03-001..017` 来源图 + `os03-research-outline.md` |
| Work B 正文 | **PENDING**，无 B01–B11 块 |
| 已有 OS03 资产 | 0；本轮为新生产，不是“深化已有” |
| 原 OS02 资产 | 只读，未覆盖 |

## 3 数量

| 资源 | 数量 | 状态 |
|---|---|---|
| 动画分镜/时间轴 | 6/6 | DESIGN_ONLY / NOT_RENDERED |
| 实验指导书 | 6 | GUIDE_ONLY_NOT_IMPLEMENTED |
| 参考用例 | 20 | INTERNAL_RECOMPUTE_ONLY |
| 验证要求 | 30 | NOT_RUN |
| 视频脚本 | 6 | SCRIPT_ONLY |
| 字幕 | 12（SRT+VTT） | DESIGN_TIMING |
| 原创题 | 24 | DRAFT_NEW / NOT_REVIEWED |
| 答案/解析 | 24 | DRAFT_INTERNAL |
| rubric | 24（10 分制） | DRAFT_INTERNAL |
| 提示 | 24 | 独立/延迟锁定 |
| 测评关系 | 6×5 | 设计关系 |
| 图谱节点 | 9（6 本包 + 3 外部） | 6 DESIGN_PREDRAFT / 3 EXTERNAL_REFERENCE |
| 图谱边 | 39 | 9 知识 + 30 资产 |
| 待解析关系 | 6 | TARGET_NOT_PRODUCED |
| AI 提示/错因 | 6/12 | DRAFT_INTERNAL |
| 导入映射 | 15 | 多数 PROVISIONAL |

## 4 关键设计点

- **K-001**：x++ 拆成读—改—写；无锁交错 final=1，期望 2；锁必须覆盖整个 RMW。
- **K-002**：四原则逐条评分；Peterson 3/4（不满足让权等待）；严格轮转违反空闲让进。
- **K-003**：Peterson 的 turn 语义“最后写入者让出优先权”；互斥证明用 turn 同时 0/1 矛盾；两进程 + barrier 边界。
- **K-004**：TAS 原子读旧值+置 1；简单 TAS 无 FIFO，有限等待不满足；关中断多核无效。
- **K-005**：自旋成本 w vs 阻塞 2c；w=0.05/c=0.1 自旋，w=5 阻塞；4 个自旋者 3 ms 浪费 12 ms。
- **K-006**：S=2 连做 4 个 P 得 −2、队列 2 人；三次 V 后 S=1；生产者消费者先 P(empty/full) 再 P(mutex)。

## 5 已知缺口

| 缺口 | 级别 | 说明 |
|---|---|---|
| Work B OS03 正文未推送 | 高 | 题干/脚本无法绑定 block_id；需 B 到达后回填 |
| 2027 大纲正式原件未取得 | 高 | 只能写“据转载件” |
| 汤小丹正文未取得 | 高 | 只有目录/节级定位 |
| 公式未正式生产 | 高 | 只有 `F-OS03-DERIVED-*`，`DERIVED_PENDING` |
| 动画/实验/视频未实现 | 高 | 设计稿/参考稿，不是成品 |
| 题库未专家审核/试测 | 高 | 难度/区分度未知 |
| 图谱 6 条跨章未解析 | 中 | 007–013 未生产 |
| 导入不可行 | 高 | 无 blocks/scene/API |

## 6 格式校验

`quality/format-validation-w02a.json`：92 项检查，覆盖文件存在、行数、JSONL 唯一、rubric 总分、图谱引用、时间轴单调、分镜/指导书/脚本章节、字幕 cue、交叉引用。结果见文件；**格式通过 ≠ 学科验收**。

## 7 验收清单

- [x] 6 知识点 × 10 类资源台账（60 行）
- [x] 15 项缺口登记
- [x] 6 动画分镜 + 6 时间轴
- [x] 6 实验指导书 + 20 参考用例 + 30 验证要求
- [x] 6 视频脚本 + 12 字幕
- [x] 24 题 + 答案 + rubric + 提示
- [x] 6×5 测评关系
- [x] 9 节点/39 边/6 待解析
- [x] 6 组提示 + 12 错因
- [x] 92 项结构校验
- [ ] Work B 正文块级对齐
- [ ] 学科专家审核
- [ ] 运行/渲染/视频
- [ ] 导入
