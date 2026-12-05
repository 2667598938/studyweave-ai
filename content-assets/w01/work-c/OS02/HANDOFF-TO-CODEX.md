# HANDOFF TO CODEX · W01 Work C / OS02

交给实现方的不是“已完成课程”，而是**可实施的设计包 + 可复核的参考数据 + 明确的未验证清单**。
请先读完本文件与 `quality/quality-report.md`，再动代码。

## 0 一眼看清

| 项 | 值 |
|---|---|
| 基准提交 | `8e2c287b5f8030af5877b30715879ce5009125f7` |
| 分支 | `content/w01-c-os02-teaching-assets` |
| 产出根 | `content-assets/w01/work-c/OS02/` |
| 原资产根（只读） | `content-assets/batch-01-408-os/OS02/` |
| 知识点 | `K-OS02-001..015` |
| 动画 | `AN-OS02-001..015`（设计稿） |
| 实验 | `EX-OS02-001..015`（指导书/参考模型） |
| 视频 | `VD-OS02-001..015`（脚本/字幕） |
| 题目 | 原 ID `Q-OS02-xxx-yy`，修订 `-R2` |
| 包状态 | `FORMAT_OK / NOT_SUBJECT_ACCEPTED / NOT_IMPORTABLE` |

## 1 先读什么

按顺序：

1. `README.md` — 目录地图与状态图例。
2. `quality/quality-report.md` — 已知缺陷、修复、未验证项。
3. `inventory/asset-gap-register.csv` — 50 项缺口与责任层。
4. `import/media-field-mapping.csv` — 旧字段→未来运行字段。
5. `animations/animation-index.csv`、`experiments/experiment-index.csv`、`videos/video-index.csv` — 状态总表。
6. `questions/revision-map.csv` — 哪些题改了、为什么改。
7. `graph/edges.csv` — 109 条关系与关系代码。

## 2 状态语义（不要混用）

| 状态 | 含义 | 可否当成品 |
|---|---|---|
| `DESIGN_ONLY` / `NOT_RENDERED` | 动画只有分镜与时间轴 | 否 |
| `SCRIPT_ONLY` / `DESIGN_TIMING` | 视频只有脚本与设计字幕 | 否 |
| `REFERENCE_IMPL_UNVERIFIED` | 有参考模型/内部复算，未独立验收 | 否 |
| `GUIDE_ONLY_NOT_IMPLEMENTED` | 只有指导书，无运行时 | 否 |
| `DRAFT_INTERNAL` / `NOT_REVIEWED` | 内容已生成，未学科审核 | 否 |
| `RESEARCH_ONLY` | 公式仅供研究/推导 | 否 |
| `NOT_IMPORTABLE` | 缺契约/外键/API，不能导入 | 否 |

## 3 P0：先解决契约，不要先写页面

### 3.1 场景 schema

权威容器：`baseline/r2/baseline/Yanshi_V5_Final_R1/00_项目章程与最高研发指令/contracts/scene.schema.json`
必填：`scene_id`、`version`、`knowledge_version`、`component_id`、`component_version`、`props`、`steps`、`fallback`。

当前缺口：`props` 内的 `layers`、`state`、`interaction` 子结构**未冻结**。C02 分镜已按“图层/状态/交互”组织，但字段名是设计字段，不是运行 schema。实现前必须先冻结以下三组：

```text
props.layers[]:   layer_id, z_index, visible, elements[]
props.state[]:    name, type, initial, min, max, step, unit
props.interaction[]: at_step, question, options[], correct, feedback_correct, feedback_wrong, lock_policy
steps[]:          step_id, at_ms, action, target, narration, snapshot, pause_policy
fallback:         timeout_ms, on_error, static_frame_ref
```

字段映射见 `import/media-field-mapping.csv`，其中标 `PROVISIONAL` 的 8 行就是待冻结项。

### 3.2 导入

`import/README.md` 列了 4 类硬阻断：无 blocks 契约、无 scene/媒体 schema、无跨章外键、无批量导入 API。**不要用脚本假装导入成功**；先做离线归档与单资产注册，等契约。

## 4 动画实现

### 4.1 共享能力

15 个组件应共用一套“时间轴 + 状态机 + 队列/甘特图”渲染内核，避免 15 套重复代码。建议最小内核：

- `TimelinePlayer`：`play/pause/step/seek/speed`；速度不改结果。
- `StateMachineView`：状态节点、迁移边、当前态高亮、非法边拒绝。
- `QueuePanel`：FIFO 队列，支持插入/弹出/高亮。
- `GanttPanel`：按进程行画段，段色=状态语义。
- `NumberTable`：C/W/T/R/T_w 表格，单元格可闪变。
- `PredictionGate`：先预测后揭示；答错给诊断反馈，不直接给答案。

### 4.2 每组件的关键不变量

| 组件 | 必须守住 |
|---|---|
| AN-001 PCB 容量 | 每进程 s+k；向下取整；单位统一 |
| AN-002 五态 | 只画合法边；“阻塞→运行”“就绪→终止”必须拒绝并解释 |
| AN-003 进程树 | fork 复制、exec 替换、exit 僵尸、wait 回收四件事分开 |
| AN-004 有界缓冲 | c 与 k 分开；满/空方向不能反 |
| AN-005 线程映射 | 共享五项互不包含；私有 PC/寄存器/栈 |
| AN-006 切换 | 模式切换≠进程切换；η=c/(q+c) 在稳态轮转中与 n 无关 |
| AN-007 三级调度 | 按对象分层，不按时间分层 |
| AN-008 FCFS | 同时到达按编号；W 到开始，T 到完成 |
| AN-009 SJF/SRTF | SJF 非抢占；SRTF 比剩余；每来新作业重算 |
| AN-010 HRRN | R=(W+S)/S；非抢占；同 R 按到达 |
| AN-011 优先级 | 先声明“小值=高”还是相反；老化上界 (L−1)T |
| AN-012 RR | 新到达先入、到期后入；R≤(n−1)q；q=2 的 D2 avgR=1.5 |
| AN-013 MLFQ | 五规则 + B 提升；B=0 表示关闭，不是每刻提升 |
| AN-014 指标 | T=C−A、W=S0−A、R=首次运行−A、T_w=T/S |
| AN-015 多核 | 下界 max(maxS_i, ΣS/m)；亲和/均衡冲突要可视 |

### 4.3 验收

- 15/15 组件可加载，`fallback` 可用。
- 时间轴与 `animations/timelines/*.csv` 逐拍一致；`duration_s` 误差 0。
- 每组件至少 3 个关键截图：初始、转折、终态。
- 交互预测题答错必须出现“错因反馈”，不能只显示“错了”。
- 暂停/回放/逐步播放可用；倍速不改变最终状态与数值。

## 5 实验运行时

### 5.1 统一参数模型

每个实验的 `parameters[]` 至少：

```json
{"name":"q","type":"int","unit":"ms","min":1,"max":64,"default":2,"step":1}
```

禁止任意表达式执行；只接受白名单参数与有限枚举。输入校验失败要定位到字段，不得只报“参数错误”。

### 5.2 计算与可视化分离

- 计算层输出：`timeline[]`、`metrics{}`、`reference_case_id`、`warnings[]`。
- 可视化层只消费上述结果，不二次计算。
- 浮点比较用容差；比率保留 4 位小数，平均等待保留 2 位或分数。
- 每个实验至少 1 组“可人工复核”的输入输出，已在 `experiments/reference-cases.json`。

### 5.3 必须优先接入的参考值

| 实验 | 参考值 |
|---|---|
| EX-001 FCFS D1 | avgW 8.5、avgT 12.25 |
| EX-002 SJF D1 | avgW 2.75、avgT 6.5 |
| EX-003 SRTF D2 | avgW 3.0、avgT 7.0、avgR 0.5 |
| EX-004 RR D2 q=2 | avgW 5.0、avgT 9.0、avgR 1.5（**不是 0.75**） |
| EX-005 优先级 D3 | avgW 2.6667 |
| EX-006 HRRN D4 | avgW 2.6667；SJF 1.6667 |
| EX-007 MLFQ D5 | avgW 2.0；C=(10,6,8) |
| EX-012 线程 | 512,800 vs 106,504；比值 4.8148 |
| EX-013 MLFQ B=0 | avgW 仍 2.0，但段不同；长作业有饥饿风险 |
| EX-015 多核 | [4,4,2,2] 双核下界 6，可达 |

### 5.4 缺模型

E-002、E-004、E-005、E-011、E-015 目前无运行时：分别是有界缓冲、线程映射、优先级反转、缓存亲和。不要用“演示动画”替代计算模型；先补模型，再接 UI。

## 6 视频与字幕

- 15 份脚本在 `videos/scripts/`；每份 8 幕。
- 30 份字幕在 `videos/subtitles/`，整秒设计时间轴；`DESIGN_TIMING`，不是实测。
- 生成视频后必须回填实测时间码，并保留设计时间码作对照；不得直接覆盖设计稿。
- 公式展示顺序以脚本第 6 节为准；动画素材关联以第 8 节为准。

## 7 题库与测评

### 7.1 数据关系

- `questions-revised.jsonl` → `answers-revised.jsonl`（`answer_ref`）
- `questions-revised.jsonl` → `rubrics.jsonl`（`rubric_ref`）
- `questions-revised.jsonl` → `assessment/*.jsonl`（`item_ref`）
- 前测：seq1，使用后锁定。
- 练习：seq2，课后可用提示。
- 独立测验：seq3，所有提示锁定、动画不可回看。
- 迁移：seq4，只允许 L1 概念提示，且必须先作答。
- 延迟复测：`Q-OS02-xxx-DR1`，平行变式，按 answer_key 评分，不复用原 rubric。

### 7.2 评分

- 60 条 rubric 全部 10 分制，`criteria` 分值之和必须=10。
- 0 分锚点：未作答/结论相反/只给结论无步骤。
- 部分锚点：步骤部分正确，但单位、口径、边界、分支有一处错误。
- 满分锚点：结论、步骤、单位、边界均正确且可复核。
- 独立测验与延迟复测禁止调用 `hints.jsonl`。

### 7.3 不要做

- 不要把 `-R2` 覆盖原题；原题必须保留。
- 不要用 AI 自动判分替代 rubric；开放题必须人工复核。
- 不要声称“专家审核通过”；当前 `expert_review=NOT_REVIEWED`。

## 8 图谱

- 节点 17：15 个本包节点 + 2 个跨章外部节点（`EXTERNAL_PENDING`）。
- 边 109：25 条旧关系保留 + 6 条新增知识关系 + 78 条资产关系。
- 关系代码固定为 10 类，见 `graph/edges.csv` 的 `relation_code`。
- 10 条跨章关系在 `pending-relations.csv`，目标章未生产；**不要创建伪造节点**，只保留引用。
- 教学使用时：`PREREQ_REQUIRED` 是硬门禁，`PREREQ_SUGGESTED` 是软提示，`CONTRAST` 用于辨析课，`APPLIES` 用于例题/实验。

## 9 导入

- 目标：单资产注册 → 批量 blocks → 场景挂载。
- 当前只能做离线归档；`media-field-mapping.csv` 的 25 条映射是未来实现依据。
- `props`/`steps` 未冻结前，不要写正式迁移脚本。
- 导入失败必须回滚，不得留下半注册状态。

## 10 验收命令与完成标准

```bash
cd content-assets/w01/work-c/OS02
python3 - <<'PY'
import json
v=json.load(open('quality/format-validation-w01.json'))
print(v['total'],v['pass'],v['fail'],v['status'])
PY
sha256sum -c SHA256SUMS.txt
```

完成标准（实现侧）：

1. `format-validation-w01.json` 保持 122/122。
2. 15/15 动画可加载；15/15 实验可运行；15/15 视频有实测字幕。
3. 每个实验至少 3 组参考用例误差在容差内。
4. 60 题 rubric 双评一致性达标。
5. 10 条 pending 关系有解析结果或明确延期。
6. 导入有回执、可回滚、幂等。

## 11 明确不要做

- 不要修改 `main`。
- 不要覆盖 `content-assets/batch-01-408-os/OS02/`。
- 不要改其他 Work 目录。
- 不要把设计稿标成 `RENDERED/VERIFIED/PASS`。
- 不要用未审公式做运行时权威计算。
- 不要把设计字幕标成实测时间。
- 不要用“演示动画”替代实验计算模型。

## 12 需要学科/架构决策的开放项

1. `layers/state/interaction` 子结构由谁冻结、何时冻结。
2. 18 条公式的符号、边界、单位由谁签字。
3. 题库 16 处修订是否接受；尤其是 Q-010-04 重写与 Q-002-02 新时刻表。
4. MLFQ 的 `B=0` 语义在运行时是否允许；建议禁止或显式警告。
5. 跨章 10 条关系在目标章未生产前的教学门禁策略。
6. 视频实测时间码回填由谁负责、以什么为准。
