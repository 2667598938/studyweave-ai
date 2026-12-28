# 研序 · StudyWeave

> AI-native interactive learning platform — 让知识形成体系，让学习真正发生。

**第一阶段工程已启动，当前交接中。** 产品规划与隔离开发同步推进，尚未发布生产软件。

[开发计划](project-management/DEVELOPMENT-PLAN.md) · [任务清单](project-management/TASK-REGISTER.csv) · [工程交接与恢复](handoff/NEXT-TASKS.md)

StudyWeave 面向全体考研学生，围绕交互式教学、AI 个性化导师、错误诊断和学习效果验证组织学习。考生按报考年度、院校和实际科目组合选择任务。首批内容规划涵盖数学一、数学二、英语一、英语二、政治、计算机 408 和控制工程，分别核对考纲、题型与评价依据。

当前为非商用研发与技术验证，会员支付等商业化设计保留为远期能力，真实交易不开放。公开文档不等于已选择开源许可证；授权许可尚待项目所有者确定。

## 快速导航

| 文档 | 说明 |
| --- | --- |
| [产品定位与功能评审稿](project-management/product-plan/README.md) | 七科学习路径、四个核心模块与分科验收（待审） |
| [离线产品手册](project-management/product-plan/StudyWeave-Product-Plan.html) | 按科目与章节浏览教学方案、通用功能和验收索引 |
| [七科逐章教学规划](project-management/product-plan/curriculum/README.md) | 84 个章节单元、921 个候选知识点、136 个教学课段与章末检查设计 |
| [知识点索引](project-management/product-plan/curriculum/knowledge-index.csv) · [课段设计表](project-management/product-plan/curriculum/lesson-plan.csv) · [章末检查表](project-management/product-plan/curriculum/chapter-checks.csv) | 从原始编号追溯学科目标、交互与实验、AI 辅导、练习和回访 |
| [七科 × 四模块矩阵](project-management/product-plan/subject-matrix.csv) | 28 组学科目标、验收条件和对应文档 |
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

[全体考研学生定位与分科规划](project-management/REPLAN.md) · [408 等场景的学习者案例](project-management/cn-research/learner-cases.md) · [评论分析](project-management/cn-research/reviews.md) · [竞品对照](project-management/cn-research/competitors.md) · [当前签核与暂停状态](project-management/PROJECT-STATUS.md)

七科逐章教学与练习已有评审稿，下一步核对逐点资产、动画与实验标准，完成学科学习整体审查（LEARN-CROSS）后研究 PRACTICE-01 题库。工程线同步验证隔离底座。详见[工程规范索引](engineering-spec/START_HERE.md)。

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
