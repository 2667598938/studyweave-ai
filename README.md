# StudyWeave-AI C6 开发入口

当前集成分支为 `development/codex-c6-unified`。由 Codex 实施和交付，ChatGPT 独立审计。查阅 [C6 入口](handoff/CODEX-START-HERE.md)及 [77 项任务状态](project-management/c6/02-TASK-STATUS.json)。

## D0/P4 历史记录 · Muse 正式开发首切片交接
[Muse唯一入口](handoff/MUSE-START-HERE.md) · [最终交接](project-management/preparation/P4-MUSE-FINAL-HANDOFF.md)。ChatGPT首切片准备结束；Muse仅可领取A0并先通过本地预检。其他模块未授权；原件、风险、扩展冻结及发布门保持。

## 历史记录（以下旧状态不作为现行执行授权）
# 当前研发入口 · Muse单线准备
[Owner指令](project-management/D0-MUSE-SINGLE-TRACK-20261204.md) · [Muse入口](handoff/MUSE-START-HERE.md)。ChatGPT先完成准备，再交Muse；冻结扩展，不并行开发。

## 先前历史（保留，不作为现行执行授权）
# 2026-12-04 · D0正式开发收敛（当前生效）
[Owner签核](project-management/D0-OWNER-RESUME-20261204.md)、[准入](project-management/D0-DEVELOPMENT-ADMISSION.md)、[豆包入口](handoff/DOUBAO-START-HERE.md)。仅AUTH-A0可领取并先完成本地预检；其他实施未授权；不接生产，不推业务代码。下文为历史研究说明。

## 历史原文（保留）
# 研序 · StudyWeave

> AI-native interactive learning platform — 让知识形成体系，让学习真正发生。

**研发状态：R3 03G 前期产品研究与R2逻辑设计 / 历史有限参考实现；未发布生产软件。**

StudyWeave 以考研为首批场景，面向看网课容易走神、静态教材难以理解、使用 AI 却难以独立解题的人群。将知识体系、主动思考、交互实验、分级提示、独立测验和延迟复测串成闭环。目标不是延长用户停留时间，而是提高可独立验证的学习能力。

当前为非商用研发与技术验证，会员支付等商业化设计保留为远期能力，真实交易不开放。公开文档不等于已选择开源许可证；授权许可尚待项目所有者确定。

## 快速导航

| 文档 | 说明 |
| --- | --- |
| [项目总纲](docs/PROJECT_OVERVIEW.md) | 目标、用户、功能、七科、产品原则 |
| [总体架构](docs/ARCHITECTURE.md) | Java / Python / Vue、AI与数据、所有者后台 |
| [进度与证据](docs/PROGRESS.md) | 实际交付、计数口径、测试证据及缺口 |
| [交互式研发总览](docs/index.html) | 逐批浏览和当前里程碑（本地打开HTML） |
| [研发路线](docs/ROADMAP.md) | 03G研究与03H实验交接、阶段验收 |
| [最新决策](docs/DECISIONS.md) | 本版优先级和旧文档冲突治理 |
| [风险及集成门](docs/INTEGRATION_GATES.md) | 生产阻断与待完成契约 |
| [开发者指南](CONTRIBUTING.md) | 需求粒度、开发步骤及证据要求 |
| [R2/R1基线](baseline/r2/START_HERE_R2.md) | 历史产品与工程规范 |
| [所有者后台](specs/owner-console/START_HERE.md) | 初始24模块设计 |

## 核心能力

- 七类考试范围：408、数学一、数学二、英语一、英语二、控制工程、政治；共享知识节点与独立考纲映射。
- 主动学习：前测、预测、交互实验、辅助渐隐、独立测验、错因诊断、延迟复测。
- AI深度绑定：全局导师、场景Copilot、上下文、工具、记忆、RAG、Agent及受控生成式UI。
- 本地优先：确定性计算、业务查询和本地实验不消耗学生YC；复杂请求按授权调度外部模型。
- 教学可信：分科评测、可核验证据、错误纠正、内容版本治理。
- 所有者控制台：经营、内容、模型、财务、权限、审批、运维、研发和验收。

## 当前成果

已整理 R1/R2 基线、所有者后台首批设计，以及02A–02F、03A–03F十二个增量专题。十二批追踪表共 **107** 条独立候选功能规格；03A包含 **925** 条目录记录（其中921条概念候选、4条建设任务）、67个章节组及1146条考试范围候选映射。03B含有限参考解析程序及6个合成文件。已有参考测试日志记录410项Python测试通过（不含02A Schema样例；不是生产验收总数）。03C已生成15个隔离测试知识块；03D执行33块、26查询、208组对照实验。03E含921个候选概念节点、124条候选关系、8个路径样例和35项离线参考测试。03F执行61个作者冻结样例、74项参考测试，9个允许沙箱渲染，52个不应放行样例中0误放行（不代表正式模型表现）。累计233个候选API、137张候选表、622条计划验收（02F另有14条补充验收未计入）。本次归档检查不重跑全部历史测试。

## Next milestone / 下一步

**全项目工程规范重整（S0/S1）**。现行研究入口为 [Engineering Specification Repository](engineering-spec/START_HERE.md)。保留历史专题，优先全量需求、核心业务闭环、页面与Owner动作、跨域契约及设计验收；03I资源调查作为支撑，不开发正式软件。

## Repository scope

本仓库收录经过整理的公开研发文档、候选契约、合成样例、参考代码和历史测试证据，不包含旧私有仓库源码、生产密钥、用户数据或真实经营账本。历史材料仍保留 Yanshi/研时 名称和原ID以维持可追溯性，新品牌采用 StudyWeave。不得把候选SQL直接应用生产环境；跨批次契约整合尚未完成。

## 分批入口

- [02A](specs/02A/Combined.md)
- [02B](specs/02B/Combined.md)
- [02C](specs/02C/Combined.md)
- [02D](specs/02D/Combined.md)
- [02E](specs/02E/Combined.md)
- [02F](specs/02F/Combined.md)
- [03A](specs/03A/Combined.md)
- [03B](specs/03B/Combined.md)
- [03C](specs/03C/Combined.md)
- [03D](specs/03D/Combined.md)
- [03E](specs/03E/Combined.md) · [离线图谱手册](specs/03E/Handbook.html)

- [03F](specs/03F/Combined.md) · [可信教学证据审查台](specs/03F/Handbook.html)

- [03G现行研究入口](specs/03G/START_HERE.md) · [03H实验设计交接](specs/03G/research/24-03H-experiment-handoff.md)

- [03H研究入口](specs/03H/START_HERE.md)

- [03I 七科资源与题库建设先导研究](specs/03I/START_HERE.md)
