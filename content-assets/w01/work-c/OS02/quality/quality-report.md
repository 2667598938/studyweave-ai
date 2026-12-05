# W01 Work C · OS02 教学质量报告

生成时间：2026-12-05 22:53 JST
基准提交：`8e2c287b5f8030af5877b30715879ce5009125f7`
分支：`content/w01-c-os02-teaching-assets`
产出目录：`content-assets/w01/work-c/OS02/`
内容生产者：`Content-Producer: Doubao-Work-C` / `Batch: W01`

## 1 结论先行

本包完成了 OS02 已有教学资产的清点、纠错、标准化与深化设计，**不是从零重产**。

- 已读取原 OS02 全部 **47 个文件**，覆盖 15 篇正文、18 条公式、60 道题、17 个图谱节点、25 条边、15 套动画/实验/视频设计、45 行分镜时间码、调度参考模型与轨迹、旧质量报告与导入差异。
- 已产出 **15 份动画详细分镜 + 15 份时间轴**、**15 份实验指导书 + 62 个参考用例 + 73 条验证要求**、**15 份视频脚本 + 30 份 SRT/VTT 草稿**、**60 题逐题复核 + 60 题修订版 + 60 条答案 + 60 条评分点 + 60 条提示 + 60 条测评关系**、**17 节点/109 边/10 条待解析关系 + 15 组三级提示 + 30 条错因诊断**、**25 条导入字段映射**。
- 结构化校验 **122 项全部通过**（`quality/format-validation-w01.json`），但这只是格式/引用/计数校验，**不等于学科质量验收**。
- 全包状态：`FORMAT_OK / CONTENT_INTERNAL_REVIEW / NOT_SUBJECT_ACCEPTED / NOT_IMPORTABLE`。

## 2 读取与复用范围

| 类别 | 原文件 | 读取结果 |
|---|---|---|
| 知识正文 | `lessons/K-OS02-001..015.md` | 15 篇，53,884 字符；B01–B11 结构 |
| 公式 | `formula/formulas.json` | 18 条，全部 `RESEARCH_ONLY` |
| 题库 | `questions/questions.csv`、`answers.json` | 60 题 + 60 答案 + 60 rubric |
| 图谱 | `graph/nodes.csv`、`graph/edges.csv` | 17 节点、25 边 |
| 媒体设计 | `media/design.md` | 15 动画、15 实验、15 视频设计卡 |
| 分镜时间码 | `media/timecodes.csv` | 45 行 |
| 参考模型 | `experiments/scheduler_sim.py`、`quant_models.py`、`reference-runs.json` | 已读并内部复算；未执行来源不明程序 |
| 旧质量 | `quality/quality-report.md`、`checks.csv`、`format-validation.json` | 42 文件口径；保留不改，另出差异清单 |
| 导入 | `import/open-issues.md`、`field-mapping.csv` | 4 类硬阻断 |
| 规范 | LEARN-04-R1、场景目录、十场景样例、KNOWLEDGE-ASSET-OFFLINE-R1 | 已读；本包按其“设计稿/运行资产分离”口径 |

## 3 C01 清点与差异

- `inventory/existing-assets.csv`：150 行（15 知识点 × 10 类资源），十个中文状态列逐项标注。
- `inventory/asset-gap-register.csv`：50 项缺口，`GAP-C01-001..050`，含严重度、影响、建议动作、责任层。
- `inventory/version-diff-47-vs-42.csv`：47 个文件逐文件对照 42/45/46 三套口径。
- `inventory/version-diff-summary.csv`：5 行汇总。

### 3.1 四套文件口径

| 口径 | 文件数 | 说明 |
|---|---|---|
| 磁盘实际 | 47 | `find` 计数 |
| 旧质量报告 | 42 | 排除 `manifest.json`、`SHA256SUMS.txt`、3 份 `quality/*` 的内容口径 |
| 旧 `manifest.json` | 45 | 未含 `import/` 等 2 个文件 |
| 旧 `format-validation.json` | 46 | 与 manifest 差 1 个文件 |

同口径 42 文件合计 **298,265 B**；旧报告记 **297,193 B**，差 **+1,072 B**。旧报告没有逐文件基线，**无法定位**这 1,072 B 落在哪个文件；本包只报聚合差异，不伪造单文件差值。

### 3.2 哈希复核

- `manifest.json` 45 条：**45/45 哈希匹配**。
- `format-validation.json` 46 条：**44/46 匹配**；2 条自引用旧值失效：
  - `manifest.json` 记 12,135 B，实际 11,582 B；
  - `SHA256SUMS.txt` 记 4,127 B，实际 3,999 B。
- 因此旧报告“FORMAT_VALID 0 errors”不能原样复现；本包另出 `format-validation-w01.json`。

### 3.3 旧资产主要逻辑问题

| ID | 问题 | 严重度 | 本轮处理 |
|---|---|---|---|
| Q-002-02 | 事件顺序与答案错位，时间片到期被标成阻塞 | 高 | 重写题干为 t0–t7 显式时刻表，答案逐段对齐 |
| Q-003-02 | 真值标签错误（正确为真/假/假/真） | 高 | 答案与解析改正 |
| Q-004-01 | 未给发送/接收交错，首次阻塞序号不唯一 | 高 | 补 `S,S,S,S,R,R,S,S` 显式序列 |
| Q-010-04 | 与 Q-010-01 高度重复 | 中 | 重写为“改变 P3 到达时刻”的敏感性任务 |
| Q-008-04/010-02/012-01/012-03/013-01/014-01 | 引用 D1/D2/D4/D5 但未给数据 | 中 | 题干内嵌进程表与规则 |
| 全部 60 题 rubric | 总分 6–9 不一致 | 中 | 统一 10 分制，补 0/部分/满分锚点 |
| K-012 B03 表 | 缺 q=3 行 | 中 | 登记缺口；C02/C04 用完整九段替代 |
| K-003 例 2 | 僵尸/孤儿表述纠缠 | 中 | 登记缺口；C05 答案与 C04 脚本分开讲 |

原文件一律未改；修订只在 W01 目录以 `-R2` 表达。

## 4 C02 动画分镜

- `animations/animation-index.csv`：15 行，`AN-OS02-001..015`，legacy `A-001..015`，状态 `DESIGN_ONLY / NOT_RENDERED`。
- `animations/storyboards/AN-OS02-001..015.md`：15 份，合计 184,667 B，平均 12.3 KB；每份 16 个必备章节。
- `animations/timelines/AN-OS02-001..015.csv`：15 份，逐拍起止、事件、状态、快照、旁白，全部 `DESIGN_TIMING`。

覆盖要点：PCB 容量表、五态状态机、进程树、有界缓冲、线程映射、切换时间轴、三级队列、FCFS/SJF/SRTF/HRRN/优先级/RR/MLFQ 甘特图与队列快照、指标对照、多核亲和。

已修正：RR(q=2) 的 D2 平均响应原稿写 **0.75**，正确为 **1.5**；平均等待 **5.0**。该错误已从 C02/C03 全局替换。

## 5 C03 实验指导书

- `experiments/experiment-index.csv`：15 行，`EX-OS02-001..015`，legacy `E-001..015`。
- `experiments/guides/EX-OS02-001..015.md`：15 份，合计 99,876 B；每份 20 节，含参数单位/范围/默认、预测任务、公式引用、状态规则、参考输入输出、边界、异常、错误反馈、解释题、验证要求、工程确认。
- `experiments/reference-cases.json`：62 个用例，全部 `INTERNAL_RECOMPUTE_ONLY / NOT_REVIEWED`。
- `experiments/validation-requirements.csv`：73 条 `VR-*`，全部 `NOT_RUN`。

调度假设已分算法写明：FCFS 非抢占、同时到达按编号；SJF 非抢占、只看已到达；SRTF 抢占、比剩余；HRRN 非抢占、R=(W+S)/S；优先级静态/动态与抢占分开；RR 新到达先入、到期后入；MLFQ 五条规则 + 提升周期 B。

状态：`REFERENCE_IMPL_UNVERIFIED`（有参考模型）或 `GUIDE_ONLY_NOT_IMPLEMENTED`（无运行时）。**指导书不等于实验已运行**。

## 6 C04 视频脚本与字幕

- `videos/video-index.csv`：15 行，`VD-OS02-001..015`，legacy `V-001..015`，`SCRIPT_ONLY / DESIGN_TIMING`。
- `videos/scripts/VD-OS02-001..015.md`：15 份，合计 75,960 B；每份 14 节。
- `videos/subtitles/VD-OS02-001..015.srt` 与 `.vtt`：30 份，每视频 8 个 cue，末点=设计总时长。

设计时长：V001 360、V002 480、V003 420、V004 540、V005 480、V006 360、V007 420、V008 360、V009 600、V010 420、V011 480、V012 480、V013 600、V014 360、V015 540 秒。**字幕时间是设计时间，不是实际视频测量时间**。

## 7 C05 题库精修

- `questions/question-review.csv`：60 行逐题十项检查 + 决定 + 发现。
- `questions/questions-revised.jsonl`：60 题，保留原 ID，修订版 `-R2`。
- `questions/answers-revised.jsonl`：60 条答案、步骤、常见错误。
- `questions/rubrics.jsonl`：60 条 10 分制评分点，含 0/部分/满分锚点。
- `questions/hints.jsonl`：60 条单步提示，独立测验/延迟复测锁定。
- `questions/revision-map.csv`：60 行原→修订映射。

决定分布：**44 题保留、15 题修订、1 题重写**；共 **16 题**发生实质变更。修订字段包括题干补数据、答案改正、解析重写、难度校准（006-02、012-02、013-01、014-01 升 L2）。

测评关系：`assessment/pretest.jsonl`（seq1，15 题）、`independent-test.jsonl`（seq3，15 题）、`transfer.jsonl`（seq4，15 题）、`delayed-retest.jsonl`（15 个平行变式，7 天后）、`blueprint.csv`（每知识点五角色映射与曝光规则）。前测使用后锁定；独立测验前不曝光；延迟变式此前不曝光。

**未做**：专家审核、效度/信度/区分度统计、学生试测。不得声称“题库已通过专家审核”。

## 8 C06 图谱与 AI 教学

- `graph/nodes.csv`：17 节点；15 个本包节点 `CONTENT_READY_NOT_REVIEWED`，2 个跨章节点 `EXTERNAL_PENDING`。
- `graph/edges.csv`：109 条。保留原 25 条 + 新增 6 条知识关系 + 15 题目 + 15 动画 + 15 实验 + 15 视频 + 18 公式。
- `graph/pending-relations.csv`：10 条待解析关系，目标章/主题明确，**不创建伪造正式节点**。
- `ai-teaching/scaffolded-hints.jsonl`：15 组 L1 概念/L2 策略/L3 局部步骤 + 独立任务 + 锁定策略 + 误解防护。
- `ai-teaching/error-diagnosis.jsonl`：30 条症状—追问—成因—反馈—后续任务。

关系类型已区分：`PREREQ_REQUIRED`、`PREREQ_SUGGESTED`、`COMPOSES`、`CONTRAST`、`APPLIES`、`QUESTION_LINK`、`MEDIA_LINK`、`EXPERIMENT_LINK`、`VIDEO_LINK`、`FORMULA_LINK`，并补方向、教学用途、依据、强度、来源层。

## 9 格式与结构校验

`quality/format-validation-w01.json`：122 项检查，覆盖：

- 必备文件存在；
- CSV 行数（150/50/47/15/73/60/17/109/10/25）；
- JSONL 条数与 ID 唯一（60/60/60/60/15/15/15/15/30）；
- 答案引用、评分点引用、rubric 总分=10、三档锚点；
- 图谱起点可解析、关系代码合法、15 知识点五类资产边齐全、待解析关系不伪造节点；
- 15 份时间轴起点 0、单调、无缝、`DESIGN_TIMING`；
- 15 份分镜 16 章节、15 份指导书 18 章节、15 份脚本 13 章节；
- 30 份字幕 8 个连续 cue、VTT 头正确；
- 题目/测评/媒体 ID 交叉引用。

结果：**122/122 PASS**。该结果只证明结构完整、引用闭合、计数一致，不证明学科正确性。

## 10 真实验证缺口

| 缺口 | 现状 | 影响 |
|---|---|---|
| 动画渲染 | 0/15 渲染 | 分镜可实施，但未证明组件可跑 |
| 实验运行 | 参考模型内部复算；E-002/E-004/E-005 无运行时，E-011 无锁/反转模型，E-015 无缓存亲和模型 | 不能声称“实验已验证” |
| 视频 | 0/15 生成；字幕为设计时间 | 不能声称“视频已产出” |
| 公式 | 18 条均 `RESEARCH_ONLY` | 不能作为运行时权威公式 |
| 题目 | AI 自审 + 内部复算 | 未做专家审核/心理测量 |
| 图谱 | 跨章 10 条待解析 | 不能作为正式全图导入 |
| 导入 | 无 blocks 契约、无 scene schema、无批量 API | `NOT_IMPORTABLE` |

## 11 风险登记

| 风险 | 等级 | 说明 | 缓解 |
|---|---|---|---|
| 把设计稿误当成品 | 高 | 动画/实验/视频均为设计态 | 所有索引文件标 `DESIGN_ONLY / SCRIPT_ONLY / REFERENCE_IMPL_UNVERIFIED` |
| 把格式校验误当学科验收 | 高 | 122 项只查结构 | 报告首行与 README 重复声明 |
| rubric 不匹配变式 | 中 | 延迟复测用平行变式 | 延迟复测改用 answer-key 评分，不复用原 rubric |
| 跨章引用断裂 | 中 | K-OS01 节点未生产 | 保留 pending-relations，不伪造节点 |
| 旧报告字节差无法定位 | 低 | 无逐文件基线 | 只报聚合差，不编造单文件差值 |
| 媒体 schema 未冻结 | 高 | layers/state/interaction 子结构未定 | 字段映射标 `PROVISIONAL` |

## 12 验收清单

- [x] 原 47 文件实际读取并登记
- [x] 15 份动画分镜 + 15 份时间轴
- [x] 15 份实验指导书 + 62 用例 + 73 验证要求
- [x] 15 份视频脚本 + 30 份字幕
- [x] 60 题逐题复核 + 修订 + 答案 + rubric + 提示 + 测评关系
- [x] 17 节点 / 109 边 / 10 待解析
- [x] 15 组三级提示 + 30 条错因诊断
- [x] 25 条导入字段映射
- [x] 结构化校验 122/122
- [ ] 学科专家审核
- [ ] 动画/实验/视频实现与验收
- [ ] 题库心理测量
- [ ] 正式导入

**结论：本包可作为 Codex 实现与学科审核的输入，不可作为已验收课程上线。**
