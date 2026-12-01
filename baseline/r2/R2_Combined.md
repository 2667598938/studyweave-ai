# 研时 R2 工程实施规范

# 研时 R2 工程实施规范包

原版R1完整保留在 baseline/Yanshi_V5_Final_R1/，R2增加 engineering/。产品决策以R1 D01–D13为准，R2是候选实施细化，不改已批准功能。

先读本文件→R1 START_HERE/P00→engineering/12_DELIVERY_AND_ROADMAP.md→对应专项。

本次提供 47 个页面族、110 个候选API操作、82 张候选MySQL表（Core 68 / AI 14）、36 个共享DTO、12 类候选事件，以及47页面/接口追踪CSV。

R2 01–13 Markdown各自独立，contracts含SQL、OpenAPI、事件JSON Schema、架构Mermaid。R2_Engineering.html为彩色交互导航与本地路由/预算模拟。R1原PDF及九项演示保留。

严格区分：本包不是生产源码、不是完整数据库迁移、不是视觉设计已通过；OpenAPI中的复杂object仍需按R1和实际代码细化。先只读P00，视觉批准后才正式前端。未经授权不覆盖旧项目、不支付、不部署、不推送。


# 前端47页面族 · 路由、组件与接口规格

原始页面名称及交互约束来自R1 03目录；本表的路由与组件名为R2候选设计，不是现有源码路径。全部页面状态见02。按页面入口分批开发，不以路由数量代替功能验收。

## U01 · 落地页/公开知识

**路由** `/`；**组件** `LandingHero,PublicKnowledgeList,SignupCTA`。

**原需求与边界：** 顶部品牌+搜索；价值说明、审核知识入口、注册；公开SEO；公开知识检索与示例，平台付费；未授权资料不显示；登录失败保留来源页

**接口：** publicKnowledge（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U01-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U02 · 注册/登录/恢复

**路由** `/auth`；**组件** `AuthForm,RecoveryForm,ConsentNotice`。

**原需求与边界：** 居中表单、协议、验证码、会话管理；客服解释，不读取密码；频控、错误不泄露账户存在、恢复流程

**接口：** register, login, refresh, logout, recover, resetPassword（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U02-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U03 · 首次建档

**路由** `/onboarding`；**组件** `GoalWizard,SubjectPicker,AvailabilityEditor`。

**原需求与边界：** 分步考试年份、院校、科目、基础、可用时间，允许跳过；解析自然语言目标，生成草稿；未知院校手动录入；不虚构录取概率

**接口：** readProfile, saveProfile（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U03-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U04 · 今日工作台

**路由** `/today`；**组件** `ContinueLearning,TaskList,DueReviews,StudySummary`。

**原需求与边界：** 顶部目标与今日任务、复习、开始学习；右AI建议；学情、积压、任务优先级；建议平台付款；无数据显示第一任务，离线可用

**接口：** today, duration（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U04-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U05 · 计划与日历

**路由** `/plans`；**组件** `CalendarGrid,ConstraintEditor,PlanDiff,CommitDialog`。

**原需求与边界：** 周/日历、固定日程、任务拖动、差异预览；CP-SAT草稿、冲突分析、确认后提交；无解提示约束；409重算

**接口：** listPlans, createPlan, planTasks, previewPlan, commitPlan（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U05-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U06 · 专注计时

**路由** `/focus`；**组件** `FocusClock,TaskPicker,SessionRecovery`。

**原需求与边界：** 大计时、任务选择、暂停/结束、快速记录；结束复盘可选；不持续监控；恢复会话、断网outbox

**接口：** startFocus, transitionFocus（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U06-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U07 · 知识中心

**路由** `/learn`；**组件** `SubjectNavigation,ChapterTree,KnowledgeSearch`。

**原需求与边界：** 科目筛选、考纲目录、章节进度、搜索；知识路径与先修建议；未审核节点不展示；缺失考纲标未知

**接口：** subjects, searchKnowledge（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U07-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U08 · 知识详情

**路由** `/learn/:knowledgeId`；**组件** `KnowledgeRenderer,FormulaBlock,ExperimentHost,CopilotDrawer`。

**原需求与边界：** 左目录、中央精讲/实验/练习/笔记、右AI；划词、公式解释、动态例题、引用；组件降级、离线版本标识

**接口：** knowledgeDetail（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U08-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U09 · 交互实验室

**路由** `/experiments`；**组件** `ExperimentCatalog,ParamEditor,SceneCanvas,Timeline`。

**原需求与边界：** 分类、参数控制区、主画布、结果、说明；工具生成参数与对比解释；非法输入、超时、重置、静态替代

**接口：** experiments, computeExperiment（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U09-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U10 · 题库与练习

**路由** `/practice`；**组件** `QuestionStem,AnswerEditor,HintLadder,FeedbackPanel`。

**原需求与边界：** 筛选考点、题目、作答、分步提示；题意解释、提示、错因；独立模式禁答案；未审核题不发布；断网暂存

**接口：** questions, attempt, feedback（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U10-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U11 · 模考

**路由** `/exams/:examId?`；**组件** `ExamClock,AnswerSheet,SubmitDialog,ExamLock`。

**原需求与边界：** 试卷说明、计时、答题卡、交卷；考试前组卷、考试后分析；考试中关闭解题；交卷幂等、恢复本地草稿

**接口：** createExam, readExam, submitExam（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U11-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U12 · 错题本

**路由** `/mistakes`；**组件** `MistakeList,CauseEditor,RetryPanel`。

**原需求与边界：** 错因筛选、证据、变式、复测；诊断候选、生成同考点练习；低置信未知、用户更正

**接口：** mistakes, updateMistake（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U12-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U13 · 笔记编辑

**路由** `/notes/:noteId?`；**组件** `BlockEditor,RevisionHistory,ConflictResolver`。

**原需求与边界：** 块编辑器、LaTeX、双链、版本历史；划词解释、整理草稿、卡片生成；冲突保留双方，撤销

**接口：** notes, createNote, updateNote, deleteNote（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U13-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U14 · 资料库/PDF伴读

**路由** `/documents/:documentId?`；**组件** `UploadQueue,DocumentViewer,SourceLocator`。

**原需求与边界：** 上传、目录、预览、搜索、来源页定位；OCR、跨文档问答、引用；扫描失败、超限、权限撤销

**接口：** uploadInit, uploadComplete, documents（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U14-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U15 · 知识图谱

**路由** `/graph`；**组件** `GraphCanvas,EdgeFilters,AccessibleList`。

**原需求与边界：** 搜索、缩放、先修/包含/关联筛选、个人层；路径建议与关联解释；大图渐进加载、列表替代

**接口：** knowledgeGraph（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U15-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U16 · 复习卡片

**路由** `/review`；**组件** `ReviewDeck,RatingButtons,NextDue`。

**原需求与边界：** 队列、翻面、自评、下次复习；卡片草稿、记忆策略；离线评分同步、手动纠错

**接口：** reviewsDue, reviewRate（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U16-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U17 · 学情报告

**路由** `/insights`；**组件** `EvidenceChart,MetricDefinition,UnknownState`。

**原需求与边界：** 证据数量、最近测评、趋势、未知维度、周报；解释指标和下一步建议；样本不足隐藏伪精确率

**接口：** learningReport（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U17-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U18 · 全局AI对话

**路由** `/ai/:conversationId?`；**组件** `ChatTimeline,ModelPicker,Composer,RunStatus,GeneratedUI`。

**原需求与边界：** 历史、模型选择、教学模式、输入与工具结果；统一上下文、RAG、Agent、生成式UI；预算、取消、错误、引用缺失

**接口：** conversations, createRun, runEvents, cancelRun, authorizeRun（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U18-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U19 · AI任务中心

**路由** `/ai/tasks`；**组件** `RunList,BudgetEditor,TaskDetails`。

**原需求与边界：** 触发规则、预算、状态、暂停、历史；定时/事件Agent，费用归属；失败/UNKNOWN、授权撤销

**接口：** aiTasks, approveAction（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U19-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U20 · 模型广场

**路由** `/models`；**组件** `ModelTable,CapabilityFilter,PriceEstimate`。

**原需求与边界：** 能力筛选、倍率、费用估计、状态、评测；预算内智能路由或固定模型；无授权不上架；不静默切高价

**接口：** models（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U20-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U21 · 会员/权益

**路由** `/membership`；**组件** `PlanComparison,EntitlementList,TermsDialog`。

**原需求与边界：** 套餐与周期、功能、额度、条款、续期；解释差异和估算；不默认续费；未确认不扣款

**接口：** products, membership（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U21-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U22 · 额度增购/收银台

**路由** `/checkout/:orderId?`；**组件** `OrderSummary,PaymentQR,PaymentStatus`。

**原需求与边界：** 商品、订单确认、支付状态、二维码；客服解释账单，不代付；Mock标识、超时查询、重复回调

**接口：** order, orderStatus（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U22-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U23 · 账单与用量

**路由** `/billing`；**组件** `QuotaBalance,GrantTable,LedgerTable,DisputeEntry`。

**原需求与边界：** 余额分批、到期、预占、模型消耗、明细；解释usage和费用，提交工单；UNKNOWN明确标识，不随意退款

**接口：** balance, ledger, refund（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U23-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U24 · 院校情报/择校

**路由** `/admissions`；**组件** `SchoolSearch,ProgramComparison,SourceTimeline`。

**原需求与边界：** 搜索、院校专业详情、年份、来源、对比；官方差异摘要、备考影响；未公布标未知，不估录取概率

**接口：** admissions, admissionWatch（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U24-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U25 · 复试与调剂

**路由** `/retest`；**组件** `RetestChecklist,RuleCalculator,MockInterview`。

**原需求与边界：** 材料清单、规则计算、机试、模拟口试；追问、评价、导师公开成果；资格以官方为准，简历不编造

**接口：** retestChecklist（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U25-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U26 · 研友/圈子

**路由** `/community`；**组件** `GroupList,PostComposer,SharePreview,ReportDialog`。

**原需求与边界：** 邀请、私密小组、讨论、举报、分享授权；匹配建议、讨论总结；撤回共享、屏蔽、审核

**接口：** groupsList, createGroup, createPost, shareResource, revokeShare（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U26-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U27 · 设置与隐私

**路由** `/settings`；**组件** `SettingsForm,ConsentManager,DeviceList,PrivacyRequest`。

**原需求与边界：** 设备、同步、主题、授权、导出删除、记忆；解释隐私设置，确认删除；二次确认、删除传播、回执

**接口：** consents, setConsent, privacyRequest, syncPush, syncPull（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U27-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U28 · 通知与反馈

**路由** `/notifications`；**组件** `NotificationList,FeedbackForm,ReadState`。

**原需求与边界：** 分类通知、静默时段、缺陷工单、版本公告；总结与反馈分类；去重、取消订阅

**接口：** notifications, readNotification（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U28-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U29 · 智能白板/语音

**路由** `/whiteboard`；**组件** `WhiteboardCanvas,AudioRecorder,RecognitionPreview`。

**原需求与边界：** 画布、笔划撤销、语音录入、局部选区；识别公式、逐步批注、语音打断；低置信人工确认；设备拒绝降级

**接口：** interpret（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U29-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U30 · 深度研究/微课

**路由** `/research`；**组件** `ResearchGoal,SourceScope,BudgetPreview,RunProgress`。

**原需求与边界：** 目标、来源范围、预算、任务进度、讲义；多源核验、生成课程草稿；无来源拒绝编造；取消

**接口：** research（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U30-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U31 · 教师工作台

**路由** `/teacher`；**组件** `TeacherGroups,AssignmentEditor,AuthorizedSummary`。

**原需求与边界：** 班组、布置练习、授权汇总、课程草稿；生成题组、授权学情摘要；小样本防重识别；撤权

**接口：** assign, teacherSummary（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U31-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U32 · 主动学习会话 / U08

**路由** `/learn/session/:sessionId`；**组件** `SessionStepper,PredictionPrompt,IndependentCheck,ResumeAction`。

**原需求与边界：** 顶部目标和阶段条；中央单个任务，右可折叠导师；底部暂停/继续；预测→实验→独立题→反馈；提示阶梯与恢复；严格测验隐藏AI答案；不提示掌握百分比；离线课程可用

**接口：** startLearning, readLearning, advanceLearning（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U32-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U33 · 答案验证详情 / U18

**路由** `/ai/run/:runId/verification`；**组件** `ClaimList,VerificationEvidence,SourceLocator,ReportIssue`。

**原需求与边界：** 关键声明、验证范围、来源、步骤、状态；查看实际证据、复制引用、提交纠错；未执行显示未知；不泄露私有推理或密钥

**接口：** verifyDetails, reportQuality（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U33-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U34 · 实验沙盒 / U09

**路由** `/experiments/:sceneId`；**组件** `ExperimentCanvas,ParamEditor,Timeline,ChallengePanel`。

**原需求与边界：** 参数栏、画布、多视图、时间轴、挑战任务；播放/暂停/回退/倍速/保存/自愿分享；参数校验、减动效、同seed回放，分享预览

**接口：** scene, experimentRecord（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U34-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## U35 · 个人学习证据 / U17

**路由** `/insights/evidence`；**组件** `EvidenceFilter,AttemptTable,ComparisonNotice`。

**原需求与边界：** 独立/辅助/迁移/延迟四类筛选、样本量、历史；解释差异、推荐下一步、用户纠错；证据不足显示未知，不贴依赖标签

**接口：** evidence（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 U35-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## A01 · 后台概览

**路由** `/admin/overview`；**组件** `MetricsOverview,AlertQueue`。

**原需求与边界：** 运营指标、告警、任务与筛选；自然语言查询授权指标；无数据不造数

**接口：** adminOverview（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 A01-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## A02 · 知识CMS

**路由** `/admin/knowledge`；**组件** `SourceRegistry,BlockEditor,ReviewQueue`。

**原需求与边界：** 来源、块编辑、预览、审核队列、版本差异；抽取、生成候选、校验；许可不明拒绝发布

**接口：** registerSource, draftKnowledge, publishKnowledge（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 A02-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## A03 · 题库管理

**路由** `/admin/questions`；**组件** `QuestionEditor,RubricEditor,ReviewQueue`。

**原需求与边界：** 题目、模板、验证结果、rubric、审核；候选生成、重复检测；参考验证失败不得发布

**接口：** draftQuestion, publishQuestion（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 A03-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## A04 · 供应商/模型

**路由** `/admin/models`；**组件** `ModelRegistry,HealthPanel,CredentialReference`。

**原需求与边界：** 密钥引用、健康、能力、版本、上下架；异常分析、路由建议；密钥不回显，未核验模型禁用

**接口：** updateModel（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 A04-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## A05 · 价格/商品/权益

**路由** `/admin/pricing`；**组件** `PriceEditor,CostSimulation,ApprovalDialog`。

**原需求与边界：** 价格版本、成本模拟、套餐配置、审批；单位经济分析，不能直接改价；双审、价格快照不可追溯

**接口：** priceDraft, pricePublish（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 A05-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## A06 · 订单/退款/对账

**路由** `/admin/reconciliation`；**组件** `OrderQueue,RefundQueue,ReconciliationDiff`。

**原需求与边界：** 状态、异常队列、账单差异、审批；解释差异、工单草稿；禁止直接修改账本

**接口：** reconciliation, approveRefund（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 A06-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## A07 · 用户/权限/举报

**路由** `/admin/moderation`；**组件** `RolePanel,ReportQueue,AppealDetails`。

**原需求与边界：** 角色、授权、举报、封禁、申诉；审核辅助、隐私风险；敏感操作审计、人工复核

**接口：** moderationReports, resolveReport（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 A07-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## A08 · 评测/实验

**路由** `/admin/evaluations`；**组件** `DatasetVersion,RunComparison,ArtifactLink`。

**原需求与边界：** 数据集版本、运行、对照、原始记录；错误分析与摘要；不得虚构实验指标

**接口：** evalStart, evalResult（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 A08-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## A09 · 运维/安全

**路由** `/admin/operations`；**组件** `TraceSearch,SLOPanel,FlagEditor`。

**原需求与边界：** trace、日志、SLO、告警、功能开关；故障定位建议；只读默认、变更审批

**接口：** opsHealth（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 A09-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## A10 · 用户反馈/增长

**路由** `/admin/growth`；**组件** `Funnel,FeedbackQueue,ExperimentPanel`。

**原需求与边界：** 同队列漏斗、留存、反馈工单、A/B；反馈聚类、指标解释；小样本标不足、脱敏

**接口：** growth（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 A10-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## A11 · 教学场景工厂 / A02

**路由** `/admin/scenes`；**组件** `SceneEditor,ParamSchemaEditor,LivePreview,ReviewQueue`。

**原需求与边界：** 分镜编辑、组件选择、参数、预览、校验及审核；AI生成DSL草稿、版本差异、审核；禁止任意代码，许可和学科测试阻断发布

**接口：** sceneDraft, scenePublish（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 A11-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。

## A12 · 教学质量与事故 / A08

**路由** `/admin/quality`；**组件** `IncidentQueue,ImpactGraph,CorrectionDiff,NotifyPreview`。

**原需求与边界：** 错误工单、声明、验证详情、依赖影响、审核队列；AI辅助复现、差异分析、通知草稿；撤回需审批；记录已通知与未通知；修复复测

**接口：** incidents, resolveIncident（对应 OpenAPI operationId；共享登录、同步、AI不重复列）。

**实施：** 路由加载先鉴权和功能开关；按对象ID取得数据，取消过期请求；所有提交禁重复、错误保留草稿；列表分页，详情支持深链接及返回位置；权限、教学状态和真实计费以服务端为准。

**验收 A12-E01：** 模拟实际主路径，断言真实接口返回及渲染；E02验证无数据、错误/离线、403及重试；E03检查1440/1280/390三宽度、键盘焦点和主要操作可见性。页面特有行为按原需求逐项测试，未实现入口隐藏且记录缺口。


---

# 前端、设计系统与视觉资产工程

## 目录结构与依赖规则
```
yanshi-web/src/
  app/                  # bootstrap、router、providers、layout
  pages/                # Uxx/Axx 路由容器，不直接调用供应商
  features/             # focus、plan、learning、exam、notes、billing 等纵向模块
  entities/             # typed DTO、领域对象、API adapter
  shared/ui/            # Design System 原子组件、组合组件
  shared/api/           # fetch、auth refresh、error、SSE、幂等
  shared/sync/          # IndexedDB、outbox、conflict、cursor
  shared/ai/            # Context SDK、action registry、run store
  learning/renderer/    # 知识块、KaTeX、安全链接、实验宿主
  learning/scene/       # schema、runtime、timeline、worker adapters
  assets/               # 审批后的品牌/学科素材
  tests/                # vitest/playwright/visual baselines
```
依赖方向 app→pages→features→entities→shared；共享 UI 不依赖业务 Store，实验引擎不读全局登录或账本。前端 TypeScript strict，API 类型从签核后的 OpenAPI 生成，禁止长期用 any 掩盖契约不一致。Vue Router 路由元数据包含 pageId、roles、featureFlag、requiresOnline、layoutMode；客户端路由保护只是用户体验，服务端始终重新鉴权。后台与教师采用独立布局与角色，不与用户页面混用。

## 视觉研发：先素材与样板，再生产代码
独立 design/prototypes，第一轮同一首页内容提供三种实际高保真方案，必须由产品负责人批准，之后完成U04/U07/U08/U32/U09-U34/U18-U33核心场景，再扩展。R1主色只是候选起点，不默认使用毛玻璃。软件外壳安静、学科内容生动；留白服务主任务，不用空卡片凑满视窗。1440×900、1280×800、390×844为验收画布。桌面导航220–240px可折叠，阅读正文约760px，实验和试卷按需全宽。AI侧栏默认收起或按场景打开，320–420px可调；窄屏用底部面板，不遮住提交。移动五入口：今日、计划、学习、AI、我的，其他入口明确二级路径。深色主题需独立对比度校验，不是简单反色。

设计 Token 使用语义变量：`--surface-canvas`、`--surface-panel`、`--text-primary`、`--text-muted`、`--border-subtle`、`--action-primary`、`--ai-accent`、`--status-success`、`--focus-ring`、`--space-1..12`、`--radius-sm/md/lg`、`--motion-fast/normal`。R1候选 #2563EB/#7C3AED/#16A34A/#D97706/#DC2626；不在业务页面硬编码主题色。普通正文14–16px、教学16–18px，标题24–28px；公式可放大且不裁切。交互控件默认高度36–44px，触屏保持足够点击区。基础动效120–200ms、过渡200–350ms，教学时间轴独立；用户减少动态偏好优先。

视觉资产独立登记：brand、subjects、illustrations、icons、diagrams、animations、3d-models、empty-states、motion、licenses。每个资产记录 asset_id、类型、学科、用途、文件、源/作者、授权范围、生成提示（若有）、版本、hash、alt、主题变体、审核状态。原创学科方向：408节点/芯片/数据流；数学曲线/几何/坐标；控制反馈与机械系统；英语语境/语法结构；政治历史与概念关系。数一数二与英一英二复用学科表达但清楚标识考试范围。图像工具实际不可用时只交明确临时素材及提示，不冒充生成资产。SVG净化禁止脚本/外链；位图优先WebP/AVIF，提供尺寸、防布局偏移；图标统一线性风格，版权不明不发布。严禁装饰图片压过今日主任务。素材是视觉工作，不是前端CSS的替代；实时计算图形不能用生成图片代替。

## 组件规范（Props / Events / 状态）
|组件|主要输入|输出事件|必须验证|
|---|---|---|---|
|TaskList|tasks:Task[]; loading; error|start(taskId),toggle(taskId,version)|键盘可操作；异步回滚；不自行改权威状态|
|FocusClock|session:Focus; serverOffset|pause/resume/finish(version)|页面刷新恢复；使用单调时钟显示，服务端结算|
|KnowledgeRenderer|versionId; blocks; mode|select(blockId,range), openSource|块类型白名单，HTML净化，未知块降级|
|ExperimentHost|sceneId; validatedProps; seed|paramChange,step,traceComplete|计算与动画分离；worker取消；不触发云端调用|
|HintLadder|level; allowed; questionVersion|requestHint(level)|服务端限制级别；独立模式无答案|
|AnswerEditor|questionPublic; savedDraft; deadline|saveDraft,submit(clientAttemptId)|不携带answerKey；交卷前保留草稿|
|CopilotDrawer|pageContext; mode; runId|send, cancel, authorize|页面上下文不含答案/隐私全文；切页取消旧请求|
|VerificationEvidence|records:Verification[]|openSource,reportIssue|PASS/FAIL/UNKNOWN/NA分项；证据可见范围|
|ConfirmDialog|previewId; argsHash; expiresAt; diff|approve, reject|过期禁确认；变化必须重新预览|
|QuotaBalance|available; reserved; stale|refresh|不将预占当消耗；0 YC需实际本地回执|
|ErrorState|code; requestId; retryable|retry,report|不泄露堆栈；重试复用幂等键|
|OfflineBanner|queueCount; lastSync; conflictCount|sync,resolve|不宣称未同步数据已保存到服务器|

## 状态及网络层
Pinia仅存会话、当前页面、AI运行态、专注显示与UI偏好；服务端数据用查询缓存或显式资源store，key包含用户/对象/版本，切换账号清理全部。不要把服务端数据复制到多个store。表单草稿局部状态，保存时传base_version。AbortController取消旧搜索和过期请求。SSE seq去重，断线指数退避；事件流不可作为权限/金额最终依据。结构化错误按code分流；认证刷新使用 single-flight，避免十个请求同时刷新。上传先请求签名URL，扫描通过后显示可用，拒绝执行PDF内脚本。

离线：IndexedDB stores `entities`, `outbox`, `meta`, `drafts`，主键带 user_id；每条 outbox 记录 client_op_id、resource_id、base_version、payload、created_at、state。先事务保存本地编辑+outbox，再异步push，逐条确认；pull顺序应用且更新cursor同事务，tombstone覆盖旧对象。禁止自动重放支付、删除、隐私共享等需要确认的操作。服务端409保留本地与远端，用户选择合并。退出账号清除其缓存或按授权保留加密草稿；共享设备默认不留。离线独立测验不能提前暴露题库答案，若正式考试规则需在线则不伪造提交成功。

## 质量与交付
Storybook或等价组件演示覆盖默认、hover、focus、disabled、loading、error、empty、offline、permission、quota、unknown、long text；不得只截图。Playwright捕获三宽度与主题，固定字体、时区、测试数据与减动效。可访问性以键盘、焦点顺序、对比度、读屏、非颜色状态和静态替代测试为准。性能记录真实设备、浏览器、样本量与p75/p95，候选INP p75≤200ms，常规实验60FPS、降级30FPS；低性能模式必须保留教学功能。视觉原型不连接真实支付或个人资料，演示数据显著标识。


---

# 数据库物理设计与迁移

## 统一约束
MySQL 8候选DDL在 contracts/core_schema.sql 和 ai_schema.sql，分别应用于空的 yanshi_core 与 yanshi_ai 开发库。禁止 Python 写 Java 库，禁止跨库外键。ULID 由服务端生成，字符串采用二进制比较；日期保存 UTC，客户端以用户时区显示，按当地日界切分跨午夜专注片段。所有 JSON 字段须在服务层执行版本化结构校验，禁止用 JSON 替代可检索的核心关系。计数与费用使用整数，成本小数仅用于内部核算。更新采用 version CAS，写失败返回409和当前版本，不默默覆盖。软删除仅适用于仍需同步的对象，隐私删除另有保留与擦除策略。

## 物理字段与所有权
下表逐列对应DDL；`?`代表可空。通用 id / created_at / updated_at 不再重复列出。业务状态枚举由服务层及测试约束；DDL没有覆盖全部跨行条件。

|表|写入域|字段（类型见DDL）|约束索引|
|---|---|---|---|
|`users`|core/identity|email:v255?, password_hash:v255?, status:v24, locale:v16, timezone:v64, version:n|UNIQUE KEY uq_email (email)|
|`roles`|core/identity|code:v48, label:v100|UNIQUE KEY uq_code (code)|
|`user_roles`|core/identity|user_id:id, role_id:id|UNIQUE KEY uq_user_role (user_id,role_id); FOREIGN KEY (user_id) REFERENCES users(id); FOREIGN KEY (role_id) REFERENCES roles(id)|
|`auth_sessions`|core/identity|user_id:id, refresh_hash:hash, family_id:id, expires_at:dt, revoked_at:dt?, replaced_by:id?|UNIQUE KEY uq_refresh (refresh_hash); KEY ix_session_user (user_id,expires_at); FOREIGN KEY (user_id) REFERENCES users(id)|
|`consents`|core/identity|user_id:id, scope:v80, policy_version:v32, granted:b, effective_at:dt|KEY ix_consent (user_id,scope,effective_at,id); FOREIGN KEY (user_id) REFERENCES users(id)|
|`learner_profiles`|core/identity|user_id:id, exam_year:i, target_school:v200?, target_major:v200?, preferences:j, version:n|UNIQUE KEY uq_profile (user_id); FOREIGN KEY (user_id) REFERENCES users(id)|
|`profile_subjects`|core/identity|profile_id:id, subject_code:v32, target_score:i?, baseline_score:i?|UNIQUE KEY uq_profile_subject (profile_id,subject_code); FOREIGN KEY (profile_id) REFERENCES learner_profiles(id)|
|`subjects`|core/knowledge|code:v32, title:v100, discipline:v32|UNIQUE KEY uq_subject (code)|
|`source_registry`|core/knowledge|uri:v1000, sha256:hash, license_code:v64, rights_status:v24, retrieved_at:dt, metadata:j|KEY ix_source_sha (sha256); KEY ix_source_rights (rights_status)|
|`knowledge_points`|core/knowledge|stable_code:v120, discipline:v32, status:v24, current_version_id:id?|UNIQUE KEY uq_knowledge_code (stable_code)|
|`knowledge_versions`|core/knowledge|knowledge_id:id, revision:i, title:v255, blocks:j, review_status:v24, content_hash:hash, created_by:id, published_at:dt?|UNIQUE KEY uq_knowledge_rev (knowledge_id,revision); FOREIGN KEY (knowledge_id) REFERENCES knowledge_points(id); FOREIGN KEY (created_by) REFERENCES users(id)|
|`knowledge_sources`|core/knowledge|knowledge_version_id:id, source_id:id, locator:v255, claim_key:v100|UNIQUE KEY uq_claim_source (knowledge_version_id,source_id,claim_key,locator); FOREIGN KEY (knowledge_version_id) REFERENCES knowledge_versions(id); FOREIGN KEY (source_id) REFERENCES source_registry(id)|
|`syllabus_mappings`|core/knowledge|subject_id:id, exam_year:i, institution_code:v64, exam_code:v32, knowledge_id:id, scope_status:v24, source_id:id|UNIQUE KEY uq_mapping (subject_id,exam_year,institution_code,exam_code,knowledge_id); FOREIGN KEY (subject_id) REFERENCES subjects(id); FOREIGN KEY (knowledge_id) REFERENCES knowledge_points(id); FOREIGN KEY (source_id) REFERENCES source_registry(id)|
|`knowledge_edges`|core/knowledge|from_id:id, to_id:id, edge_type:v32, source_id:id|UNIQUE KEY uq_edge (from_id,to_id,edge_type); FOREIGN KEY (from_id) REFERENCES knowledge_points(id); FOREIGN KEY (to_id) REFERENCES knowledge_points(id); FOREIGN KEY (source_id) REFERENCES source_registry(id)|
|`review_records`|core/knowledge|resource_type:v32, resource_id:id, reviewer_id:id, verdict:v24, evidence:j, resource_hash:hash|KEY ix_review (resource_type,resource_id,resource_hash); FOREIGN KEY (reviewer_id) REFERENCES users(id)|
|`scene_versions`|core/knowledge|component_key:v100, revision:i, knowledge_version_id:id, scene:j, status:v24, checksum:hash|UNIQUE KEY uq_scene (component_key,knowledge_version_id,revision); FOREIGN KEY (knowledge_version_id) REFERENCES knowledge_versions(id)|
|`plans`|core/learning|user_id:id, title:v255, version:n, status:v24, timezone:v64, constraints_json:j|KEY ix_plan_user (user_id,status); FOREIGN KEY (user_id) REFERENCES users(id)|
|`plan_tasks`|core/learning|plan_id:id, user_id:id, knowledge_id:id?, title:v255, due_at:dt?, duration_sec:i, status:v24, version:n|KEY ix_tasks_day (user_id,due_at,status); FOREIGN KEY (plan_id) REFERENCES plans(id); FOREIGN KEY (knowledge_id) REFERENCES knowledge_points(id); FOREIGN KEY (user_id) REFERENCES users(id)|
|`plan_previews`|core/learning|user_id:id, plan_id:id, base_version:n, patch:j, args_hash:hash, expires_at:dt, status:v24|FOREIGN KEY (plan_id) REFERENCES plans(id); FOREIGN KEY (user_id) REFERENCES users(id)|
|`focus_sessions`|core/learning|user_id:id, task_id:id?, started_at:dt, ended_at:dt?, active_seconds:i, state:v24, version:n|KEY ix_focus_user (user_id,started_at); FOREIGN KEY (user_id) REFERENCES users(id); FOREIGN KEY (task_id) REFERENCES plan_tasks(id)|
|`focus_segments`|core/learning|session_id:id, started_at:dt, ended_at:dt?|KEY ix_segment (session_id,started_at); FOREIGN KEY (session_id) REFERENCES focus_sessions(id)|
|`learning_sessions`|core/learning|user_id:id, knowledge_version_id:id, mode:v24, stage:v32, state:v24, version:n, progress_json:j|KEY ix_learn_user (user_id,state); FOREIGN KEY (user_id) REFERENCES users(id); FOREIGN KEY (knowledge_version_id) REFERENCES knowledge_versions(id)|
|`questions`|core/learning|knowledge_id:id, kind:v24, status:v24, current_version_id:id?|FOREIGN KEY (knowledge_id) REFERENCES knowledge_points(id)|
|`question_versions`|core/learning|question_id:id, revision:i, stem:j, answer_key:j, rubric:j, status:v24, source_id:id?|UNIQUE KEY uq_question_rev (question_id,revision); FOREIGN KEY (question_id) REFERENCES questions(id); FOREIGN KEY (source_id) REFERENCES source_registry(id)|
|`exam_runs`|core/learning|user_id:id, mode:v24, state:v24, started_at:dt, deadline_at:dt?, submitted_at:dt?, version:n|KEY ix_exam_user (user_id,state); FOREIGN KEY (user_id) REFERENCES users(id)|
|`exam_items`|core/learning|exam_id:id, question_version_id:id, ordinal:i, points:i|UNIQUE KEY uq_exam_order (exam_id,ordinal); FOREIGN KEY (exam_id) REFERENCES exam_runs(id); FOREIGN KEY (question_version_id) REFERENCES question_versions(id)|
|`learning_attempts`|core/learning|user_id:id, question_version_id:id, exam_item_id:id?, session_id:id?, client_attempt_id:id, answer:j, assistance:v24, evidence_kind:v24, grading_status:v24, correct:b?, score:dec?, submitted_at:dt|UNIQUE KEY uq_attempt (user_id,client_attempt_id); KEY ix_attempt_user (user_id,submitted_at); FOREIGN KEY (user_id) REFERENCES users(id); FOREIGN KEY (question_version_id) REFERENCES question_versions(id); FOREIGN KEY (exam_item_id) REFERENCES exam_items(id); FOREIGN KEY (session_id) REFERENCES learning_sessions(id)|
|`mastery_states`|core/learning|user_id:id, knowledge_id:id, model_version:v40, evidence_cutoff:dt, evidence_count:i, probability:dec?, version:n|UNIQUE KEY uq_mastery (user_id,knowledge_id,model_version); FOREIGN KEY (user_id) REFERENCES users(id); FOREIGN KEY (knowledge_id) REFERENCES knowledge_points(id)|
|`review_cards`|core/learning|user_id:id, knowledge_id:id?, payload:j, due_at:dt, scheduler_version:v40, scheduler_state:j, version:n|KEY ix_due (user_id,due_at); FOREIGN KEY (user_id) REFERENCES users(id); FOREIGN KEY (knowledge_id) REFERENCES knowledge_points(id)|
|`review_events`|core/learning|user_id:id, card_id:id, client_event_id:id, rating:i, reviewed_at:dt, scheduler_version:v40|UNIQUE KEY uq_review_event (user_id,client_event_id); FOREIGN KEY (card_id) REFERENCES review_cards(id); FOREIGN KEY (user_id) REFERENCES users(id)|
|`mistakes`|core/learning|user_id:id, attempt_id:id, cause:v48?, user_confirmed:b, status:v24, version:n|UNIQUE KEY uq_mistake (user_id,attempt_id); FOREIGN KEY (user_id) REFERENCES users(id); FOREIGN KEY (attempt_id) REFERENCES learning_attempts(id)|
|`notes`|core/personal|user_id:id, title:v255, blocks:j, version:n, deleted_at:dt?|KEY ix_note (user_id,updated_at); FOREIGN KEY (user_id) REFERENCES users(id)|
|`note_versions`|core/personal|note_id:id, revision:n, blocks:j, editor_id:id|UNIQUE KEY uq_note_rev (note_id,revision); FOREIGN KEY (note_id) REFERENCES notes(id); FOREIGN KEY (editor_id) REFERENCES users(id)|
|`documents`|core/personal|user_id:id, name:v255, object_key:v512, sha256:hash, media_type:v120, byte_size:n, status:v24, version:n, deleted_at:dt?|KEY ix_doc (user_id,status); FOREIGN KEY (user_id) REFERENCES users(id)|
|`resource_shares`|core/personal|owner_id:id, grantee_id:id, resource_type:v32, resource_id:id, permission:v24, revoked_at:dt?|UNIQUE KEY uq_share (owner_id,grantee_id,resource_type,resource_id); FOREIGN KEY (owner_id) REFERENCES users(id); FOREIGN KEY (grantee_id) REFERENCES users(id)|
|`sync_ops`|core/personal|user_id:id, client_op_id:id, resource_type:v32, resource_id:id, request_hash:hash, result:j|UNIQUE KEY uq_sync (user_id,client_op_id); FOREIGN KEY (user_id) REFERENCES users(id)|
|`sync_heads`|core/personal|user_id:id, sequence_no:n|UNIQUE KEY uq_sync_head (user_id); FOREIGN KEY (user_id) REFERENCES users(id)|
|`sync_changes`|core/personal|user_id:id, sequence_no:n, resource_type:v32, resource_id:id, resource_version:n, tombstone:b, payload:j|UNIQUE KEY uq_sync_seq (user_id,sequence_no); FOREIGN KEY (user_id) REFERENCES users(id)|
|`groups`|core/community|owner_id:id, title:v120, visibility:v24, state:v24|FOREIGN KEY (owner_id) REFERENCES users(id)|
|`group_members`|core/community|group_id:id, user_id:id, role:v24, state:v24|UNIQUE KEY uq_group_member (group_id,user_id); FOREIGN KEY (group_id) REFERENCES `groups`(id); FOREIGN KEY (user_id) REFERENCES users(id)|
|`posts`|core/community|group_id:id, author_id:id, body:t, state:v24, version:n|KEY ix_group_post (group_id,created_at); FOREIGN KEY (group_id) REFERENCES `groups`(id); FOREIGN KEY (author_id) REFERENCES users(id)|
|`reports`|core/community|reporter_id:id, resource_type:v32, resource_id:id, reason:v255, status:v24|KEY ix_report_queue (status,created_at); FOREIGN KEY (reporter_id) REFERENCES users(id)|
|`assignments`|core/community|group_id:id, teacher_id:id, title:v255, question_ids:j, due_at:dt?, status:v24|FOREIGN KEY (group_id) REFERENCES `groups`(id); FOREIGN KEY (teacher_id) REFERENCES users(id)|
|`institutions`|core/admissions|code:v64, title:v255|UNIQUE KEY uq_school (code)|
|`admission_snapshots`|core/admissions|institution_id:id, exam_year:i, program_code:v64, source_id:id, content_hash:hash, facts:j, published_at:dt?|KEY ix_school_year (institution_id,exam_year,program_code); FOREIGN KEY (institution_id) REFERENCES institutions(id); FOREIGN KEY (source_id) REFERENCES source_registry(id)|
|`admission_watches`|core/admissions|user_id:id, institution_id:id, program_code:v64, exam_year:i, state:v24|UNIQUE KEY uq_watch (user_id,institution_id,program_code,exam_year); FOREIGN KEY (user_id) REFERENCES users(id); FOREIGN KEY (institution_id) REFERENCES institutions(id)|
|`products`|core/commerce|sku:v64, kind:v24, title:v120, state:v24|UNIQUE KEY uq_sku (sku)|
|`product_versions`|core/commerce|product_id:id, revision:i, amount_minor:n, currency:v3, grant_yc:n, period_days:i?, terms:j, state:v24|UNIQUE KEY uq_product_rev (product_id,revision); FOREIGN KEY (product_id) REFERENCES products(id)|
|`orders`|core/commerce|user_id:id, product_version_id:id, client_key:v100, amount_minor:n, currency:v3, state:v24, expires_at:dt|UNIQUE KEY uq_order_key (user_id,client_key); KEY ix_order_state (state,expires_at); FOREIGN KEY (user_id) REFERENCES users(id); FOREIGN KEY (product_version_id) REFERENCES product_versions(id)|
|`payments`|core/commerce|order_id:id, provider:v32, provider_trade_id:v128?, amount_minor:n, state:v24, paid_at:dt?|UNIQUE KEY uq_trade (provider,provider_trade_id); KEY ix_payment_order (order_id); FOREIGN KEY (order_id) REFERENCES orders(id)|
|`payment_events`|core/commerce|provider:v32, provider_event_id:v128, payload_hash:hash, payment_id:id?, status:v24|UNIQUE KEY uq_payment_event (provider,provider_event_id); FOREIGN KEY (payment_id) REFERENCES payments(id)|
|`refunds`|core/commerce|order_id:id, request_key:v100, provider_refund_id:v128?, amount_minor:n, state:v24, reason:v255|UNIQUE KEY uq_refund (order_id,request_key); UNIQUE KEY uq_provider_refund (provider_refund_id); FOREIGN KEY (order_id) REFERENCES orders(id)|
|`memberships`|core/commerce|user_id:id, order_id:id, starts_at:dt, ends_at:dt, state:v24|UNIQUE KEY uq_membership_order (order_id); KEY ix_membership_user (user_id,ends_at); FOREIGN KEY (user_id) REFERENCES users(id); FOREIGN KEY (order_id) REFERENCES orders(id)|
|`model_catalog`|core/commerce|model_key:v100, provider:v40, capabilities:j, state:v24|UNIQUE KEY uq_model (model_key)|
|`model_price_versions`|core/commerce|model_id:id, revision:i, rate_json:j, effective_at:dt, state:v24|UNIQUE KEY uq_model_price (model_id,revision); FOREIGN KEY (model_id) REFERENCES model_catalog(id)|
|`quota_grants`|core/commerce|user_id:id, grant_key:v128, issued:n, available:n, reserved:n, consumed:n, expired:n, revoked:n, expires_at:dt?, grant_type:v24|UNIQUE KEY uq_grant (grant_key); KEY ix_grant_spend (user_id,expires_at,id); FOREIGN KEY (user_id) REFERENCES users(id); CHECK (issued=available+reserved+consumed+expired+revoked)|
|`task_budgets`|core/commerce|user_id:id, task_key:id, max_yc:n, allocated_yc:n, settled_yc:n, state:v24|UNIQUE KEY uq_task_budget (task_key); FOREIGN KEY (user_id) REFERENCES users(id); CHECK (allocated_yc+settled_yc<=max_yc)|
|`quota_reservations`|core/commerce|user_id:id, request_id:id, budget_id:id?, price_version_id:id, max_yc:n, actual_yc:n?, state:v24, request_hash:hash|UNIQUE KEY uq_reserve (request_id); FOREIGN KEY (user_id) REFERENCES users(id); FOREIGN KEY (budget_id) REFERENCES task_budgets(id); FOREIGN KEY (price_version_id) REFERENCES model_price_versions(id); CHECK (actual_yc IS NULL OR actual_yc<=max_yc)|
|`quota_allocations`|core/commerce|reservation_id:id, grant_id:id, reserved_yc:n, consumed_yc:n, released_yc:n|UNIQUE KEY uq_alloc (reservation_id,grant_id); FOREIGN KEY (reservation_id) REFERENCES quota_reservations(id); FOREIGN KEY (grant_id) REFERENCES quota_grants(id); CHECK (consumed_yc+released_yc<=reserved_yc)|
|`quota_ledger`|core/commerce|user_id:id, grant_id:id, reservation_id:id?, idempotency_key:v160, kind:v24, delta_available:s, delta_reserved:s, delta_consumed:s, delta_expired:s, delta_revoked:s, delta_issued:s|UNIQUE KEY uq_ledger (idempotency_key); KEY ix_ledger_user (user_id,created_at); FOREIGN KEY (user_id) REFERENCES users(id); FOREIGN KEY (grant_id) REFERENCES quota_grants(id); FOREIGN KEY (reservation_id) REFERENCES quota_reservations(id); CHECK (delta_issued=delta_available+delta_reserved+delta_consumed+delta_expired+delta_revoked)|
|`reconciliation_cases`|core/commerce|kind:v32, external_ref:v128, local_ref:id?, difference:j, state:v24, resolved_by:id?|KEY ix_recon (state,created_at); FOREIGN KEY (resolved_by) REFERENCES users(id)|
|`approvals`|core/platform|user_id:id, run_id:id, nonce_hash:hash, action:v100, args_hash:hash, object_version:n, expires_at:dt, state:v24|UNIQUE KEY uq_nonce (nonce_hash); FOREIGN KEY (user_id) REFERENCES users(id)|
|`notifications`|core/platform|user_id:id, dedup_key:v128, kind:v32, payload:j, read_at:dt?|UNIQUE KEY uq_notification (user_id,dedup_key); FOREIGN KEY (user_id) REFERENCES users(id)|
|`quality_incidents`|core/platform|resource_type:v32, resource_id:id, version_ref:v100, severity:v24, state:v24, impact:j|KEY ix_incident (state,severity)|
|`audit_logs`|core/platform|actor_id:id?, action:v100, object_type:v32, object_id:id?, request_id:id, outcome:v24, detail:j|KEY ix_audit (object_type,object_id,created_at); KEY ix_audit_req (request_id)|
|`outbox`|core/platform|event_key:id, event_type:v100, aggregate_id:id, aggregate_version:n, payload:j, state:v24, lease_until:dt?, attempts:i|UNIQUE KEY uq_event (event_key); KEY ix_outbox (state,lease_until,created_at)|
|`inbox`|core/platform|consumer:v64, event_key:id, processed_at:dt|UNIQUE KEY uq_inbox (consumer,event_key)|
|`idempotency_records`|core/platform|user_id:id, scope:v80, client_key:v128, request_hash:hash, response:j?, state:v24, expires_at:dt|UNIQUE KEY uq_idem (user_id,scope,client_key); KEY ix_idem_expiry (expires_at)|
|`conversations`|ai/ai|user_id:id, title:v255, state:v24, version:n|KEY ix_conversation (user_id,updated_at)|
|`messages`|ai/ai|conversation_id:id, user_id:id, ordinal:n, role:v24, content:j, state:v24|UNIQUE KEY uq_msg_ord (conversation_id,ordinal); FOREIGN KEY (conversation_id) REFERENCES conversations(id)|
|`agent_runs`|ai/ai|user_id:id, conversation_id:id?, request_id:id, mode:v24, selected_model:v100?, budget_id:id?, state:v24, deadline_at:dt, context_snapshot:j|UNIQUE KEY uq_run_request (request_id); KEY ix_run_user (user_id,state); FOREIGN KEY (conversation_id) REFERENCES conversations(id)|
|`agent_steps`|ai/ai|run_id:id, step_key:v100, state:v24, args_hash:hash, lease_until:dt?, fence:n, result:j?, attempts:i|UNIQUE KEY uq_step (run_id,step_key); KEY ix_step_lease (state,lease_until); FOREIGN KEY (run_id) REFERENCES agent_runs(id)|
|`run_events`|ai/ai|run_id:id, seq:n, event_type:v48, payload:j|UNIQUE KEY uq_run_event (run_id,seq); FOREIGN KEY (run_id) REFERENCES agent_runs(id)|
|`model_calls`|ai/ai|run_id:id, request_id:id, reservation_id:id?, provider_request_id:v160?, provider:v40, model_key:v100, price_version_id:id?, state:v24, raw_usage:j?, cost_minor:dec?|UNIQUE KEY uq_call_request (request_id); KEY ix_call_unknown (state,updated_at); FOREIGN KEY (run_id) REFERENCES agent_runs(id)|
|`memory_items`|ai/ai|user_id:id, kind:v24, payload:j, provenance:j, confirmed:b, consent_scope:v80, deleted_at:dt?, version:n|KEY ix_memory_user (user_id,kind,deleted_at)|
|`retrieval_chunks`|ai/ai|owner_id:id?, source_version_ref:v160, chunk_no:i, content:t, checksum:hash, visibility:v24, index_state:v24|UNIQUE KEY uq_chunk (source_version_ref,chunk_no); KEY ix_chunk_owner (owner_id,visibility)|
|`verification_records`|ai/ai|run_id:id, claim_key:v100, verifier:v80, verifier_version:v40, verdict:v24, scope:j, evidence:j|KEY ix_verify (run_id,claim_key); FOREIGN KEY (run_id) REFERENCES agent_runs(id)|
|`tool_runs`|ai/ai|run_id:id, step_id:id, tool_key:v100, args_hash:hash, state:v24, receipt:j?|UNIQUE KEY uq_tool_step (step_id); FOREIGN KEY (run_id) REFERENCES agent_runs(id); FOREIGN KEY (step_id) REFERENCES agent_steps(id)|
|`route_decisions`|ai/ai|run_id:id, router_version:v40, intent:v100, route:v24, decision_reason:v100, external_allowed:b, evidence:j|KEY ix_route_run (run_id); FOREIGN KEY (run_id) REFERENCES agent_runs(id)|
|`eval_runs`|ai/ai|dataset_version:v100, config:j, state:v24, artifact_uri:v512?, metrics:j?|KEY ix_eval_state (state,created_at)|
|`eval_results`|ai/ai|eval_run_id:id, sample_key:v128, result:j, verdict:v24|UNIQUE KEY uq_eval_sample (eval_run_id,sample_key); FOREIGN KEY (eval_run_id) REFERENCES eval_runs(id)|
|`ai_inbox`|ai/ai|consumer:v64, event_key:id, processed_at:dt|UNIQUE KEY uq_ai_inbox (consumer,event_key)|

## 事务与隔离
专注：锁会话；仅 RUNNING 可暂停，关闭当前片段并累计有效秒数；仅 PAUSED 可继续并插入片段。重复 idempotency key 返回原回执。跨日统计按片段交集计算，不能直接按 started_at 汇总。每用户是否允许多设备同时计时由产品决定；默认只允许一个活动会话，通过锁 users 行串行建立。课程：锁 learning_sessions，按状态与版本验证步骤，提交首次独立作答、证据事件和 outbox 同一事务，异步 BKT/FSRS 消费者按事件去重并记录版本。题目答案不下发给独立测验客户端；评分服务读取已固定 question_version。

同步：锁 sync_heads 行，分配单用户递增序号，变更记录与资源同事务写入；客户端持久化 outbox 与游标，pull 只读 `sequence_no>cursor`，按序分页。避免使用全局 auto_increment 当作提交顺序。删除用 tombstone，过期游标返回 RESET_REQUIRED，重新全量快照并保留未提交草稿。冲突记录双方版本。索引使用 EXPLAIN ANALYZE 在真实规模验证，不以DDL宣称性能。

账本：先锁 task_budgets，再按 (expires_at IS NULL, expires_at,id) 固定顺序锁可用 grant 行，写 reservation、allocations、ledger、outbox。父预算 allocated+settled<=max，父预算仅逻辑限制，不重复占用 grant。结算核对 provider 用量与固定 price_version，actual<=max，更新批次与分配；已到期释放转 expired。未知调用不自动释放；重复 key 检查 payload hash，不一致409。所有资金变更追加流水；重建余额时累加 delta 并与 grant 对照。支付回调锁订单，验签后校验金额、币种、商户、订单，唯一 grant_key `order:<id>` 防重复发放；退款锁订单与退款累计金额，补偿流水不删除历史。

## 迁移实施
P00 导出旧 SQLite/MySQL schema、记录行数/空值/重复键/孤儿外键，建立旧ID到ULID映射。测试库进行全量迁移→增量追赶→只读对比→小流量切换→验证；迁移保留原记录及版本，旧 BYOK 凭据禁止迁入并在审批后撤销/清理。兼容期旧库只读或单一权威写入，不双写。回滚需预先确定写入切换点与反向同步/冻结方案；不可逆变更使用 expand-contract。Flyway 管 core，Alembic 管 ai，CI 校验迁移版本与 checksum。生产执行须审批和恢复演练。


---

# API与事件契约

以下是候选OpenAPI的可读索引。路径统一前缀 `/api/v1`，内部服务不得通过公网暴露；前端禁止直连模型供应商。核心 API 由 Core 认证授权，AI 服务验证签发给其 audience 的短期凭证。cookie 模式补CSRF保护；浏览器访问令牌仅内存，刷新凭证 HttpOnly Secure SameSite 结合部署验证。GET不改变业务状态。写操作携带 Idempotency-Key，绑定用户、操作和请求哈希；不同内容复用键返回409。创建类异步任务只确认已受理，状态另查。

错误统一 `code,message,request_id,details`；客户端按code处理，不解析自然语言。SSE使用 fetch 读取流或短期订阅票据，禁止把长期token放URL；事件seq递增，断线重放，重复seq去重，慢客户端断开后恢复。状态终态只以服务端持久化事件为准。分页cursor不透明、含权限范围与稳定排序。

|页面|方法与路由|请求字段|响应字段|服务与表|授权及业务约束|
|---|---|---|---|---|---|
|U01|GET `/knowledge/public`|q:string?,cursor:string?|items:KnowledgeSummary[],next_cursor:string?|core / knowledge_points,knowledge_versions|public：公开已审核内容；不返回私有来源|
|U02|POST `/auth/register`|email:string,password:string,terms_version:string|user_id:id,verification_required:bool|core / users,consents|public：验证码/频控；不泄露已有账户|
|U02|POST `/auth/login`|email:string,password:string|access_token:string,expires_in:int,user_id:id|core / users,auth_sessions|public：刷新令牌 HttpOnly Secure cookie；错误统一|
|U02|POST `/auth/refresh`|无|access_token:string,expires_in:int|core / auth_sessions|refresh：轮换刷新令牌，重用检测撤销族|
|U02|POST `/auth/logout`|无|revoked:bool|core / auth_sessions|user：撤销当前会话|
|U02|POST `/auth/recovery`|email:string|accepted:bool|core / users|public：统一答复，受限渠道发送短期一次性令牌|
|U02|POST `/auth/recovery/confirm`|token:string,password:string|completed:bool|core / users,auth_sessions|public：凭证一次性；重置后撤销旧会话|
|U03|GET `/profile`|无|profile:Profile|core / learner_profiles,profile_subjects|user：仅本人|
|U03|PUT `/profile`|exam_year:int,target_school:string?,target_major:string?,subjects:string[],timezone:string,base_version:int|profile:Profile|core / learner_profiles,profile_subjects|user：CAS；允许未设置目标|
|U04|GET `/dashboard/today`|date:date?|day:date,active_seconds:int,tasks:Task[],due_count:int,continue_session_id:id?|core / focus_segments,plan_tasks,review_cards,learning_sessions|user：时区取授权档案；汇总本地数据|
|U04|GET `/learning/duration`|from:date,to:date|active_seconds:int,days:DurationDay[]|core / focus_sessions,focus_segments|user：区间限制；跨日按片段|
|U05|GET `/plans`|cursor:string?|items:Plan[],next_cursor:string?|core / plans|user：仅本人|
|U05|POST `/plans`|title:string,timezone:string,constraints:object|plan:Plan|core / plans|user：创建空计划不触发收费模型|
|U05|GET `/plans/{plan_id}/tasks`|无|items:Task[]|core / plans,plan_tasks|user：核验计划归属|
|U05|POST `/plans/preview`|plan_id:id,base_version:int,constraints:object|preview_id:id,base_version:int,feasible:bool,changes:object[],conflicts:string[],expires_at:dateTime|core / plans,plan_previews|user：调用CP-SAT；无解不修改原计划|
|U05|POST `/plans/{plan_id}/commit`|preview_id:id,base_version:int,confirmation_token:string|plan:Plan,applied:bool|core / plans,plan_previews,plan_tasks,approvals,outbox|user：确认绑定参数、版本及期限|
|U06|POST `/focus/sessions`|task_id:id?,started_at:dateTime?|session:Focus|core / focus_sessions,focus_segments|user：单活动会话；服务器时间校验|
|U06|POST `/focus/sessions/{session_id}/transition`|action:string,base_version:int,occurred_at:dateTime?|session:Focus|core / focus_sessions,focus_segments,outbox|user：状态机；不信任客户端时长|
|U07|GET `/subjects`|exam_year:int?,institution_code:string?|items:Subject[]|core / subjects,syllabus_mappings|user：考纲缺失明确unknown|
|U07|GET `/knowledge/search`|q:string,subject_code:string?,cursor:string?|items:KnowledgeSummary[],next_cursor:string?|core / knowledge_points,knowledge_versions|user：ACL先过滤；已发布版本|
|U08|GET `/knowledge/{knowledge_id}`|version_id:id?|knowledge:KnowledgeDetail|core / knowledge_points,knowledge_versions,knowledge_sources|user：未发布/撤回禁止读取|
|U09|GET `/experiments`|subject_code:string?,cursor:string?|items:Scene[],next_cursor:string?|core / scene_versions|user：只返回审核通过且兼容组件|
|U09|POST `/experiments/compute`|component_key:string,scene_version_id:id,parameters:object,seed:int?|result:object,engine_version:string,checksum:string|ai / scene_versions|user：白名单仿真、参数边界、零外部模型|
|U10|GET `/questions`|knowledge_id:id?,difficulty:string?,cursor:string?|items:QuestionPublic[],next_cursor:string?|core / questions,question_versions|user：不返回答案字段|
|U10|POST `/attempts`|question_version_id:id,client_attempt_id:id,answer:object,session_id:id?,exam_item_id:id?|attempt_id:id,grading_status:string,score:number?,correct:bool?|core / learning_attempts,outbox|user：辅助等级由服务端记录；独立测验中不回显正确性|
|U10|GET `/attempts/{attempt_id}/feedback`|无|grading_status:string,feedback:object?|core / learning_attempts,question_versions|user：考试锁解除后才返回解析|
|U11|POST `/exams`|subject_code:string,mode:string,question_version_ids:id[]|exam_id:id,state:string,deadline_at:dateTime?|core / exam_runs,exam_items|user：服务端选题/校验可访问版本；答案隔离|
|U11|GET `/exams/{exam_id}`|无|state:string,items:QuestionPublic[],deadline_at:dateTime?,version:int|core / exam_runs,exam_items|user：返回题目不返回答案；服务端截止时间|
|U11|POST `/exams/{exam_id}/submit`|base_version:int|exam_id:id,state:string,grading_status:string|core / exam_runs,learning_attempts,outbox|user：交卷幂等；关闭考试锁后方可反馈|
|U12|GET `/mistakes`|cause:string?,cursor:string?|items:Mistake[],next_cursor:string?|core / mistakes,learning_attempts|user：未诊断标未知|
|U12|PATCH `/mistakes/{mistake_id}`|cause:string?,status:string,base_version:int|mistake:Mistake|core / mistakes|user：用户纠正，保留来源|
|U13|GET `/notes`|q:string?,cursor:string?|items:Note[],next_cursor:string?|core / notes,resource_shares|user：本人或有效分享权限|
|U13|POST `/notes`|title:string,blocks:object[]|note:Note|core / notes,note_versions,sync_changes|user：块schema；纯文本/白名单渲染|
|U13|PATCH `/notes/{note_id}`|title:string,blocks:object[],base_version:int|note:Note|core / notes,note_versions,sync_changes|user：CAS，冲突保留双方|
|U13|DELETE `/notes/{note_id}`|base_version:int,confirmation_token:string|deleted:bool|core / notes,sync_changes,approvals|user：确认、墓碑、撤销索引|
|U14|POST `/documents/uploads`|name:string,media_type:string,byte_size:int,sha256:string|document_id:id,upload_url:string,expires_at:dateTime|core / documents|user：限制大小/MIME，短期签名URL|
|U14|POST `/documents/{document_id}/complete`|sha256:string|state:string|core / documents,outbox|user：核验对象哈希、隔离扫描后解析|
|U14|GET `/documents`|cursor:string?|items:Document[],next_cursor:string?|core / documents|user：不泄露对象存储内部路径|
|U15|GET `/knowledge/{knowledge_id}/graph`|depth:int?,edge_type:string?|nodes:KnowledgeSummary[],edges:Edge[]|core / knowledge_edges,knowledge_points|user：限制深度和节点数|
|U16|GET `/reviews/due`|limit:int?|items:ReviewCard[]|core / review_cards|user：顺序稳定，含版本|
|U16|POST `/reviews/{card_id}/rate`|client_event_id:id,rating:int,base_version:int,reviewed_at:dateTime|card:ReviewCard|core / review_cards,review_events,outbox|user：FSRS版本锁定、事件去重|
|U17|GET `/learning/report`|from:date,to:date|independent_count:int,assisted_count:int,mastery:Mastery[],duration:DurationDay[]|core / learning_attempts,mastery_states,focus_segments|user：样本不足标未知，不推断录取概率|
|U18|GET `/ai/conversations`|cursor:string?|items:Conversation[],next_cursor:string?|ai / conversations|user：本人会话|
|U18|POST `/ai/runs`|conversation_id:id?,message:string,mode:string,selected_model:string?,max_yc:int?,page_context:PageContext,authorization_id:id?|run_id:id,state:string,route:string,estimated_max_yc:int|ai / agent_runs,route_decisions|user：先本地路由；云端先授权预占|
|U18|GET `/ai/runs/{run_id}/events`|after_seq:int?|events:RunEvent[]|ai / run_events|user：SSE；Last-Event-ID续订，逐事件授权|
|U18|POST `/ai/runs/{run_id}/cancel`|无|state:string|ai / agent_runs,agent_steps|user：停止后续调用，已发生费用结算|
|U18|POST `/ai/runs/{run_id}/authorize`|max_yc:int,price_version_id:id,consent_scope:string,request_hash:string|authorization_id:id,expires_at:dateTime|core / approvals,task_budgets|user：绑定授权对象、价格、有效期|
|U19|GET `/ai/tasks`|cursor:string?|items:RunSummary[],next_cursor:string?|ai / agent_runs|user：本人任务、费用状态|
|U19|POST `/agent/runs/{run_id}/approve`|approval_id:id,args_hash:string,object_version:int,confirmation_token:string|approved:bool|core / approvals|user：一次性；防换参、重放、过期|
|U20|GET `/models`|无|items:Model[]|core / model_catalog,model_price_versions|user：只列获准且可用模型；不回显密钥|
|U21|GET `/products`|kind:string?|items:Product[]|core / products,product_versions|user：价格以服务端版本为准|
|U21|GET `/membership`|无|active:bool,ends_at:dateTime?,entitlements:object|core / memberships|user：权益来自账本/订单|
|U22|POST `/orders`|product_version_id:id|order_id:id,state:string,amount_minor:int,currency:string,expires_at:dateTime|core / orders,payments|user：真实支付默认禁用；价格快照|
|U22|GET `/orders/{order_id}`|无|state:string,payment_state:string,qr_url:string?|core / orders,payments|user：前端轮询，不以客户端回执认定成功|
|U23|GET `/quota/balance`|无|available:int,reserved:int,grants:Grant[]|core / quota_grants|user：过期批次按权威状态处理|
|U23|GET `/quota/ledger`|cursor:string?|items:LedgerItem[],next_cursor:string?|core / quota_ledger,quota_reservations|user：只读，不透露他人流水|
|U23|POST `/refunds`|order_id:id,amount_minor:int,reason:string|refund_id:id,state:string|core / refunds,orders|user：累计退款上限，异步审批|
|U24|GET `/admissions`|q:string?,exam_year:int?,cursor:string?|items:Admission[],next_cursor:string?|core / admission_snapshots,institutions|user：未披露不推断，来源与日期|
|U24|POST `/admissions/watches`|institution_id:id,program_code:string,exam_year:int|watch_id:id,state:string|core / admission_watches|user：提醒授权，去重|
|U25|GET `/retest/checklist`|institution_id:id,exam_year:int|facts:object,source_refs:string[],unknown_fields:string[]|core / admission_snapshots|user：基于官方快照；未知项保留|
|U26|GET `/groups`|cursor:string?|items:Group[],next_cursor:string?|core / groups,group_members|user：成员关系过滤|
|U26|POST `/groups`|title:string,visibility:string|group_id:id|core / groups,group_members|user：默认私密，创建者成员关系同事务|
|U26|POST `/groups/{group_id}/posts`|body:string|post_id:id,state:string|core / posts,group_members|user：成员鉴权、限流、审核|
|U26|POST `/shares`|resource_type:string,resource_id:id,grantee_id:id,permission:string,confirmation_token:string|share_id:id|core / resource_shares,approvals|user：用户确认范围及对象；默认拒绝|
|U26|DELETE `/shares/{share_id}`|无|revoked:bool|core / resource_shares,outbox|user：立即撤权，清理检索授权缓存|
|U27|GET `/privacy/consents`|无|items:Consent[]|core / consents|user：本人授权记录|
|U27|PUT `/privacy/consents`|scope:string,granted:bool,policy_version:string|effective_at:dateTime|core / consents,outbox|user：撤销后禁止后续传输|
|U27|POST `/privacy/requests`|kind:string,confirmation_token:string|request_id:id,state:string|core / audit_logs,outbox|user：导出/删除工作流；删除独立审批及回执|
|U28|GET `/notifications`|cursor:string?|items:Notification[],next_cursor:string?|core / notifications|user：只读本人|
|U28|POST `/notifications/{notification_id}/read`|无|read_at:dateTime|core / notifications|user：幂等标记|
|U29|POST `/multimodal/interpret`|document_id:id,region:object?,modality:string,authorization_id:id?|run_id:id,state:string|ai / agent_runs,model_calls|user：OCR/语音先本地，云端需授权；未确认转写不执行操作|
|U30|POST `/research/runs`|goal:string,source_scope:string[],max_yc:int,authorization_id:id|run_id:id,state:string|ai / agent_runs,agent_steps|user：来源白名单、预算、取消；输出草稿|
|U31|POST `/teacher/assignments`|group_id:id,title:string,question_version_ids:id[],due_at:dateTime?|assignment_id:id,state:string|core / assignments,group_members|teacher：教师/班组授权|
|U31|GET `/teacher/groups/{group_id}/summary`|无|sample_count:int,summary:object?,suppressed:bool|core / group_members,learning_attempts,consents|teacher：明确授权；小样本抑制|
|U32|POST `/learning/sessions`|knowledge_version_id:id,mode:string|session:LearningSession|core / learning_sessions|user：已发布版本、模式校验|
|U32|GET `/learning/sessions/{session_id}`|无|session:LearningSession|core / learning_sessions|user：断点恢复；过滤独立测验答案|
|U32|POST `/learning/sessions/{session_id}/advance`|base_version:int,action:string,interaction:object?|session:LearningSession|core / learning_sessions,outbox|user：服务端阶段机，不能伪造独立证据|
|U33|GET `/ai/runs/{run_id}/verification`|无|records:Verification[]|ai / verification_records|user：范围、版本、状态；不暴露私有推理|
|U33|POST `/quality/reports`|resource_type:string,resource_id:id,version_ref:string,description:string|incident_id:id,state:string|core / quality_incidents|user：保存证据，敏感内容脱敏|
|U34|GET `/scenes/{scene_id}`|无|scene:Scene|core / scene_versions|user：版本校验，参数schema|
|U34|POST `/experiments/records`|scene_version_id:id,seed:int,parameters:object,trace_hash:string|record_id:id,accepted:bool|core / learning_sessions,outbox|user：实验行为不等于掌握证据；本地记录可复现|
|U35|GET `/learning/evidence`|knowledge_id:id?,kind:string?,cursor:string?|items:Evidence[],next_cursor:string?|core / learning_attempts,mastery_states|user：辅助/独立/迁移/延迟区分|
|A01|GET `/admin/overview`|from:date,to:date|metrics:object,as_of:dateTime|core / outbox,orders,quality_incidents|ops：汇总指标不泄漏个人明细|
|A02|POST `/admin/sources`|uri:string,sha256:string,license_code:string,rights_status:string,metadata:object|source_id:id|core / source_registry|editor：未知权利禁止发布|
|A02|POST `/admin/knowledge/versions`|stable_code:string,title:string,blocks:object[],source_ids:id[]|version_id:id,content_hash:string,state:string|core / knowledge_points,knowledge_versions,knowledge_sources|editor：只能草稿；引用定位待核验|
|A02|POST `/admin/knowledge/{knowledge_id}/publish`|version_id:id,content_hash:string,review_id:id|published:bool|core / knowledge_versions,knowledge_points,review_records,outbox|reviewer：独立审核与许可校验；原子发布指针|
|A03|POST `/admin/questions/versions`|knowledge_id:id,stem:object,answer_key:object,rubric:object,source_id:id?|question_version_id:id,state:string|core / questions,question_versions|editor：候选题生成需审核|
|A03|POST `/admin/questions/{question_id}/publish`|version_id:id,review_id:id|published:bool|core / questions,question_versions,review_records|reviewer：题目验证通过且授权|
|A04|PUT `/admin/models/{model_id}`|capabilities:object,state:string,credential_ref:string?|model_id:id,state:string|core / model_catalog,audit_logs|ops：密钥引用非密钥值；发布审批|
|A05|POST `/admin/model-prices`|model_id:id,rate_json:object,effective_at:dateTime|price_version_id:id,state:string|core / model_price_versions|finance：草稿；不影响在途版本|
|A05|POST `/admin/model-prices/{price_id}/publish`|approval_id:id|published:bool|core / model_price_versions,approvals|finance_reviewer：双人审核、版本不可变|
|A06|GET `/admin/reconciliation`|state:string?,cursor:string?|items:object[],next_cursor:string?|core / reconciliation_cases|finance：禁止直接改历史账本|
|A06|POST `/admin/refunds/{refund_id}/approve`|approval_id:id|state:string|core / refunds,approvals,outbox|finance_reviewer：金额/权限复核；执行由worker|
|A07|GET `/admin/reports`|cursor:string?|items:object[],next_cursor:string?|core / reports|moderator：最小字段、审计|
|A07|POST `/admin/reports/{report_id}/resolve`|decision:string,reason:string|state:string|core / reports,audit_logs|moderator：保留申诉记录，角色分离|
|A08|POST `/admin/evaluations`|dataset_version:string,config:object|eval_run_id:id,state:string|ai / eval_runs|researcher：数据集隔离、版本固定|
|A08|GET `/admin/evaluations/{eval_id}`|无|state:string,metrics:object?,artifact_uri:string?|ai / eval_runs,eval_results|researcher：未完成不得展示虚构指标|
|A09|GET `/admin/health`|无|dependencies:object,as_of:dateTime|core / outbox|ops：不返回密钥、内部堆栈|
|A10|GET `/admin/growth`|from:date,to:date|metrics:object,sample_count:int|core / learning_attempts,orders|ops：明确口径与最小样本|
|A11|POST `/admin/scenes`|knowledge_version_id:id,component_key:string,scene:object|scene_id:id,state:string,checksum:string|core / scene_versions|editor：白名单DSL与参数验证|
|A11|POST `/admin/scenes/{scene_id}/publish`|review_id:id,checksum:string|published:bool|core / scene_versions,review_records|reviewer：正确性与性能证据必需|
|A12|GET `/admin/quality/incidents`|cursor:string?|items:object[],next_cursor:string?|core / quality_incidents|reviewer：按角色队列|
|A12|POST `/admin/quality/incidents/{incident_id}/resolve`|action:string,approval_id:id,impact:object|state:string|core / quality_incidents,outbox,approvals|reviewer：撤回/通知/回归证据|
|U27|POST `/sync/push`|operations:SyncOp[]|results:SyncResult[]|core / sync_ops,sync_heads,sync_changes|user：逐项幂等，409返回冲突|
|U27|GET `/sync/pull`|cursor:int,limit:int?|changes:SyncChange[],next_cursor:int,has_more:bool|core / sync_changes|user：游标过期要求快照|
|SYS|POST `/internal/quota/reserve`|user_id:id,request_id:id,budget_id:id?,price_version_id:id,max_yc:int,request_hash:string|reservation_id:id,state:string|core / quota_grants,quota_reservations,quota_allocations,quota_ledger|service：服务身份、事务预占|
|SYS|POST `/internal/quota/settle`|reservation_id:id,settlement_key:string,actual_yc:int,usage:object,provider_request_id:string?|state:string,actual_yc:int|core / quota_reservations,quota_allocations,quota_ledger|service：服务端重算YC；未知不得盲结|
|SYS|POST `/internal/quota/release`|reservation_id:id,release_key:string,evidence_ref:string|state:string|core / quota_reservations,quota_grants,quota_ledger|service：确认无消费才释放|
|SYS|POST `/payments/wechat/notify`|resource:object,id:string,event_type:string|code:string,message:string|core / payment_events,payments,orders,memberships,quota_grants|webhook：原始字节验签及解密；商户资质未确认不开启|
|SYS|POST `/admin/reviews`|resource_type:string,resource_id:id,resource_hash:string,verdict:string,evidence:object|review_id:id|core / review_records|reviewer：作者不得自审；实际证据绑定版本|

## 关键错误码与恢复
AUTH_EXPIRED → 刷新一次，仍失败回登录；FORBIDDEN → 不重试；VERSION_CONFLICT → 展示差异，重新预览；IDEMPOTENCY_CONFLICT → 不自动换键重试；VALIDATION_ERROR → 字段定位；EXAM_LOCKED → 禁止解题；BUDGET_REQUIRED → 展示上限与授权；QUOTA_INSUFFICIENT → 保留任务并提供本地替代；PROVIDER_UNKNOWN → 挂起对账；SYNC_RESET_REQUIRED → 获取快照；RATE_LIMITED → 遵守 Retry-After；DEPENDENCY_UNAVAILABLE → 退避且不盲重发副作用；CONTENT_WITHDRAWN → 旧缓存标撤回，通知受影响用户。

## 事件定义
公共信封：event_id、type、schema_version、aggregate_id、aggregate_version、occurred_at(UTC)、actor_ref(可空)、trace_id、payload。Outbox同业务事务写，投递至少一次；消费方在自身事务写 inbox 去重与业务副作用。按aggregate version 检查乱序，遇缺口重查权威快照。事件只含最小必要数据，不发送密码、密钥、完整聊天、答案密钥。事件保留策略须结合恢复窗口与隐私删除。


---

# Java Core · 领域、业务事务与实现方式

## 架构
Java 21 / Spring Boot 3.x 为候选基线；依赖版本在P00后冻结，Spring Security、MyBatis或JPA二选一（建议MyBatis清楚控制SQL）。模块化单体先行，包 `com.yanshi.core.{identity,learning,knowledge,personal,commerce,admissions,community,platform}`，每域 `api/application/domain/infrastructure`。Controller只解析DTO、认证与错误映射；Application编排权限、事务、领域服务；Domain保存不变量；Repository仅当前域访问。跨域通过明确应用接口，不直接访问对方Repository。异步CPU/IO任务由worker执行；不可在事务内等待模型、对象存储或支付网络。

|模块|核心应用服务|写入所有权与并发|
|---|---|---|
|identity|AuthService, ConsentService, ProfileService|users/session/consent/profile；refresh rotate，授权撤回事件|
|learning|PlanService, FocusService, AttemptService, ExamService, ReviewService|plan版本CAS；会话锁、交卷幂等、事件与尝试同事务|
|knowledge|SourceService, ContentReviewService, PublishService|source/knowledge/question/scene版本，审核hash绑定；公开指针原子切换|
|personal|NoteService, DocumentService, SyncService|note版本、资料ACL、单用户sync序号、墓碑|
|commerce|OrderService, PaymentService, GrantService, ReservationService, ReconcileService|MySQL权威，Redis仅限流/预检，补偿流水|
|admissions|SourceSnapshotService, WatchService|官方来源hash、年度/专业代码、差异通知|
|community|GroupService, SharingService, ModerationService|成员/角色、共享范围、撤权通知；审核日志|
|platform|ApprovalService, OutboxPublisher, AuditService, IncidentService|一次性确认、租约、事件重放与事故追溯|

## 请求链与权限
Spring Security 验证签名、issuer、audience、exp；从principal取userId，不信客户端身份。RBAC判角色，ABAC判断资源归属、授权范围、班组、当前独立测验及内容状态。读对象先查询带owner/ACL约束的资源，不在读取后再过滤。服务间短期凭证与独立scope，Python不能伪造userId。后台审查员和发布员角色分离，资金权限独立。错误返回统一code，不泄露内部异常。日志traceId、operationId、结果、耗时；不要记录密码、密钥、完整聊天与答案。

## 关键代码骨架（伪代码，不是运行实现）
```java
@Transactional
public CommitReceipt commitPlan(Principal actor, CommitRequest req) {
    var plan = plans.lockByIdAndOwner(req.planId(), actor.userId());
    var draft = previews.lockValid(req.previewId(), actor.userId());
    approvals.consumeBound(actor, req.confirmationToken(), draft.argsHash(), plan.version());
    if (plan.version() != req.baseVersion()) throw new VersionConflict();
    plan.applyValidatedPatch(draft.patch());
    plans.updateWithVersion(plan);
    outbox.append(PlanCommitted.from(plan));
    return receipts.saveIdempotently(req, plan);
}
```
实际实现先查幂等回执（同键同请求hash）；重复调用不能再次消费确认。锁顺序在所有相关服务一致。事务抛异常整体回滚，确认consume与更新同事务。优化求解在事务之外；commit再次验证固定日程、时长、冲突与当前版本。

## 定时器和考试
专注状态 CREATED/RUNNING/PAUSED/FINISHED/CANCELLED；开始、暂停、继续、结束使用同一 transition，服务器时间和片段作为权威。客户端离线发生时间须校验未来时间、重叠、上限，异常交用户确认；不把设备挂机时间自动当有效时间。考试 ACTIVE→SUBMITTED→GRADING→GRADED；截至时间由服务器判断，所有提交记录固定题目版本；答案与解析独立授权。严格考试锁在用户层和资源层生效，AI在所有入口拒绝相关解题工具、RAG、历史答案；不能保证阻止用户去外部工具作弊。评分人工/自动分开，无法判定为PENDING，不假判。

## Outbox、任务与缓存
业务事务写outbox；worker以 SELECT FOR UPDATE SKIP LOCKED 获取批次，设置lease和attempts，提交事务后推送Redis Streams；发布成功标记，进程崩溃可重复投递，消费inbox去重。每条job使用fencing token避免过期worker提交。重试区分429/暂时网络失败与业务错误；指数退避+jitter，最大次数后DLQ并人工重放。Redis cache-aside，权限撤销不能只靠TTL；资金余额永远从MySQL确认。分布式锁只作协调，不替代唯一键、CAS、事务约束。

## 构建与测试
Maven wrapper、固定Java版本、Flyway迁移；JUnit + Testcontainers MySQL/Redis。为事务边界写真实并发测试，不用H2推断MySQL锁语义。连接池、事务超时、线程池、请求上限、队列长度配置化；记录慢SQL、锁等待和饱和度，先测后调。CI禁止调用真实支付、真实模型和生产数据库。上线前验证数据修复脚本与回滚。


---

# Python AI、Agent及混合智能执行

## 模块结构
```
yanshi-ai/app/
  api/                  # FastAPI routers, auth middleware
  gateway/              # provider adapters, capability, prices, usage
  hybrid/               # rules, slots, classifier, policy, dispatcher
  runtime/              # run state, steps, checkpoints, cancel, SSE
  tools/                # schemas, handlers, MCP adapter
  context/              # page context, consent, prompt registry
  rag/                  # BM25, embedding, RRF, reranker, citation
  memory/               # structured state, provenance, TTL, deletion
  teaching/             # learning strategy, hint, lesson composition
  trust/                # claim, verifier, evidence, release gate
  algorithms/           # BKT, FSRS adapter, CP-SAT, simulation
  evals/                # datasets, baselines, reproducibility
  persistence/          # SQLAlchemy, migrations, repositories
  workers/              # durable jobs, provider reconciliation
```
FastAPI/Pydantic候选；async IO只在真正异步的SDK/驱动中使用，CPU仿真、OCR、模型推理进入有界worker；禁止async route执行无限阻塞计算。Python仅写yanshi_ai，自身持久化模型调用与Agent状态，Java负责业务数据和额度权威。模型适配 `generate/stream/capabilities/normalize_usage/health`，不同供应商工具与reasoning字段独立处理，统一输出公开content、tool_call、usage、error、done。能力、版本和合法商用经逐个验证才上架；不承诺全部市场模型。

## 本地优先路由
输入含 message、page_context、mode、selected_model、authorization、max_yc。先服务端验证身份/ACL、考试锁、隐私模式，再规则→轻量分类/槽位→域外检测。已知意图如 `learning.duration` 直接调用Java，并渲染模板，`provider_calls=0, charged_yc=0`。低置信只读请求可追问或按授权转云；写操作缺参数一律追问，严禁猜测对象。AUTO选符合能力/预算的模型；SELECTED仅复杂任务用所选模型；LOCAL_ONLY连外部Embedding、OCR、Reranker、审查器都禁用。明确请求进一步分析时仍需授权。选择模型不等于承诺实际调用；回执记录 route、reason、actual_model、external_calls、YC。第三方数据传输最小化，用户撤回后下一步停止。

## Agent状态机与恢复
Run: CREATED→ROUTING→WAITING_AUTH/WAITING_CONFIRM→RUNNING→VERIFYING→SUCCEEDED/FAILED/CANCELLED/UNKNOWN。Step: PENDING→CLAIMED→EXECUTING→SUCCEEDED/FAILED/UNKNOWN。每步key唯一，lease+fence；工具调用记录args_hash、幂等key、结果回执。状态落库后再推SSE，禁止只保存在内存。模型请求发生网络超时且供应商未提供确定幂等/状态查询时设UNKNOWN；不盲重发，不盲释放预占；先对账。取消只阻止后续操作，已发生usage如实结算。模型提出工具调用不代表授权：Schema检查→ACL→风险分级→必要预览确认→业务事务→回执→模型可见结果。高风险确认绑定用户、动作、参数hash、版本、nonce、过期时间，模型不能替用户确认。

ToolSpec字段：key、version、input_schema、output_schema、required_scopes、risk、side_effect、idempotency、timeout_ms、max_payload、exam_policy、data_scope、executor。内部工具命名空间 learning/plan/knowledge/math/control/notes/admissions/billing/ui；读取时长、查任务、绘图走local；计划提交、删除、公开共享走确认；付款不由Agent执行。MCP只是工具接入适配层，外部工具需来源审查、ACL和超时，不绕过Core。UI动作白名单 navigate/highlight/render_component/set_experiment_params/preview_form；拒绝任意JS、HTML、SQL及未知路由。

## RAG、记忆与上下文
五个检索空间：正式七科知识、产品规则、个人授权资料、官方院校情报、教学策略。导入保存source+version+locator+hash；分块保留公式、表、标题和页码，语义索引可删除重建；检索前过滤授权、学科、考纲年、发布状态，召回后再次核验ACL。BM25+向量HNSW（候选）、RRF融合、cross-encoder rerank，按任务选择；证据不足追问/标未知。Claim关联真实source引用，不能编造页码。私有文档不进入共享缓存。上下文构建按规则、用户目标、学情、页面、任务、记忆、证据分层，设token预算，截断先移除不相关记录；不传真实密钥、全量数据库、独立测验答案。记忆分工作/情景/语义/学情/流程；用户确认与AI推测分开，来源、时间、授权可见可撤回，删除需传播到索引和缓存。跨模型共享结构化状态，不复制供应商私有推理。

## 教学可信度
生成候选→拆分可见声明/推导→按学科调用验证器→证据关联→PASS/FAIL/UNKNOWN/NA分项→发布门。数学使用SymPy且显式域/假设，随机反例能证伪不能证明；408使用沙箱参考实现与边界属性测试；控制工程使用python-control/SciPy双实现或已知解析样例；英语用原文证据、词典和rubric；政治核官方来源、年份与术语。多模型审查只作辅助，不以一致性替代证明。关键结论先验证后流式发送；草稿不得标正式答案。不能验证时展示限制、替代经审讲义或提交人工。正式知识/题库/场景必须人工审核。错误事故关联答案版本、源、派生卡片、受影响用户，撤回、通知、回归。平台必要质量核验不扣用户YC。

## 模型计费
调用前请求Core预算授权和reservation，最大输出、工具步数及任务deadline受控；调用后按供应商互斥usage记录 raw_input/cache_read/cache_write/output/reasoning（仅在独立计费时）及其他项，Core用锁定价重算YC。平台任务单独费用归属，不偷偷扣用户。无授权或余额不足提供local替代。禁止把供应商超额转成负余额。每个run在事件和账单中关联同一request_id、reservation_id、price_version，定时对账UNKNOWN。模型失败、断连、取消均需明确费用状态。


---

# 七科知识生产、教学策略与算法工程

## 知识工程
七科共享五方向，稳定知识ID不包含年度，考纲映射独立记录考试年、科目、院校、考试代码、来源和适用状态。数二不自动包含概率，控制工程按院校实际考纲而非统一全国模板。先建节点图谱与教材定位，再导入内容。L0许可：UNKNOWN、NC或不具备商业再分发权不得上线；仅允许按实际许可证处理，第三方引用单独审核。L1快照记录来源URL、时间、hash和版本；L2解析文本/公式/表/图与页码，低置信OCR进人工队列；L3规范化、去重、先修映射；L4学科审查定义、条件、反例、题目和计算；L5发布版本、索引和缓存；L6勘误及撤回。不得批量抓取未经授权教材/真题；无资料的章节显示未覆盖，不生成假教材。

知识块类型：paragraph, definition, theorem, formula, example, counterexample, figure, code, scene_ref, question_ref, source_ref。每块含block_id、type、version、payload、claim_ids、source_refs；公式存LaTeX与语义条件，图片含alt、授权、尺寸，代码含语言及测试ID；禁止任意HTML。知识版本固定后内容不可变，修正产生新版本；学生笔记仍可定位旧版本并看到撤回提醒。开放内容与个人资料索引隔离。

## 学科纵向样板（必须真正实现而非只放卡片）
|方向|代表知识单元|交互与验证|独立评估|
|---|---|---|---|
|408|二叉树中序遍历|真实递归trace、树/代码/栈/输出同步，空树、偏树测试|给陌生树输出序列，不显示答案|
|数一/数二|二维矩阵变换|矩阵乘法、基向量、det及面积，同一参数可重放；奇异矩阵|判断秩和面积，另给数值变式|
|控制工程|标准二阶系统|ζ与ωn、阶跃响应，欠阻尼/临界/过阻尼参考解交叉校验|独立判断超调及稳定条件|
|英一/英二|从句与阅读证据|句法树、选区关联原文，词典与人工核验|独立定位新句主干及证据|
|政治|概念辨析及时间轴|官方资料版本、时间排序、来源可见|独立材料辨析，按rubric评分|

## ACTIVE主动学习
Session stage 可选 PRECHECK→EXPLAIN→PREDICT→EXPLORE→GUIDED_PRACTICE→INDEPENDENT→FEEDBACK→REVIEW_SCHEDULED→COMPLETED。自由阅读与直接练习独立入口，不强制固定顺序。保存knowledge_version、step、attempt IDs和mode。提示等级 H0无提示/H1方向/H2关键条件/H3局部步骤/H4完整解析，辅助记录由服务端工具日志确定，不信客户端自报。独立证据只来自符合测验政策的首次作答；实验点击不算掌握。延迟复测使用新题或等价变式，控制难度。离线讲义可用，服务端严格测验在断网时按规则暂停/保留草稿。

## BKT（候选）
对单技能且有独立作答证据，初始P(L0)、P(T)、P(G)、P(S)通过训练集估计或明确先验。正确时后验 p*(1-S)/(p*(1-S)+(1-p)*G)，错误时 p*S/(p*S+(1-p)*(1-G))；学习转移 p'=posterior+(1-posterior)*T。分母接近0需保护，参数限制在合理区间。辅助题与独立题分别建证据；多知识点题不能简单重复记为多个独立样本。数据不足返回UNKNOWN；记录模型版本、证据截止时间、样本量。与最近正确率、固定先验比较AUC/Brier/calibration，禁止用同一用户未来作答训练过去。

## FSRS与计划优化
FSRS采用经许可并验证的实现版本，不重新编造调度公式。卡片保存stability/difficulty/last_review、rating及版本；历史不可改，重复评分按client_event_id去重。迁移版本用固定历史回放测试；用户纠正评分走补偿/重算。CP-SAT使用整数时间块，变量 x(task,slot)，约束固定课程不可占用、时间窗、先修顺序、每日上限、休息、任务依赖；目标优先保留重要任务、最小化逾期/碎片/变动成本。无解输出冲突约束，不自动加时或删任务；超时返回可行解与求解状态，不宣称最优。预览与提交分离，保存约束与求解器版本。

## 算法与模型训练
实验顺序：规则基线→TF-IDF+线性分类→轻量BERT→可选LoRA；意图/槽位/OOD按意图模板家族与用户分组划分数据，避免改写泄漏；报告macro-F1、关键写操作误路由、覆盖率、拒绝率、ECE及延迟。RAG对照BM25、dense、RRF、rerank、ACL与验证器；报告Recall@k、MRR/nDCG、证据支持、错误放行及覆盖率、成本。推荐先规则/可解释优先级，再排序模型；监测学习收益而非停留时间。LoRA/QLoRA先核GPU显存与模型授权，固定数据hash、随机种子、超参、检查点，避免把用户私人内容默认用于训练。训练、验证、最终测试隔离；正式科研需样本量估计、知情同意与伦理审查。未实验不得写准确率提升。


---

# 图形、动画与可交互教学引擎

## 技术选择
CSS负责基础布局/过渡；SVG负责小规模可访问图形，Canvas用于密集图元，Three.js仅用于确需三维的空间实验，D3用于布局与比例尺，JSXGraph用于数学交互，ECharts用于报告，KaTeX用于公式。GSAP或Web Animations选一个主时间轴方案；Lottie/Rive只在适合的预制动效中采用，不做真实算法计算。高负载计算Web Worker，WASM仅在基准证明必要后引入。所有视觉资产与渲染依赖固定版本和许可证，离线核心组件不依赖公共CDN。

## 核心接口
```ts
interface SceneEngine<P,S,E> {
  validate(params: P): {ok: boolean; errors: string[]}
  initial(params: P, seed: number): S
  step(state: S): {next: S; event: E; done: boolean}
  serialize(state: S): string
  restore(snapshot: string): S
}
interface SceneRenderer<S> { render(state:S, progress:number):void; dispose():void }
```
状态计算必须纯粹、可复现，不读取屏幕帧率；渲染只消费snapshot与插值，不能修改学科状态。事件 `compare/swap/visit/call/return/emit/parameter_changed` 有seq与对象ID。每N步保存快照，回退从最近快照重放；切换参数重置trace，不沿用不兼容状态。播放、暂停、单步、回退、倍速、重置是统一控制器；隐藏页面暂停动画，恢复不跳过教学事件。Worker消息含requestId、sceneVersion、params、seed；新请求取消旧结果，过期结果丢弃。动画速度不改变数值积分步长和算法输出。

## 场景DSL安全边界
场景由已注册组件、版本、参数、步骤、讲解、预测题、提示级别、可访问文本构成。AI只生成数据；Schema验证、组件版本校验、参数域限制、最大步骤/对象/时长/内存限制、来源审核。禁止任意脚本、网络、文件、动态import和用户私有数据作为外链。动态组件只允许预编译白名单。内容安全检查不能仅依赖字符串过滤。

## 样板：二叉树中序遍历
输入为节点ID、value、left/right；必须无环、每节点最多一个父节点、根唯一。空树输出空；重复value按ID区分。用显式调用栈记录enter/left/visit/right/return，输出不依赖动画。分镜：预测下个输出→高亮代码行→树节点移动高亮→栈帧push/pop→输出序列→独立变式。预期树4,2,6,1,3,5,7中序输出1..7。测试空树、单节点、链状树、无效环、重新载入同seed、每一步回退、倍速不改输出。

## 样板：矩阵变换
参数a,b,c,d限定合理范围，映射(x,y)→(ax+by,cx+dy)，det=ad-bc，面积倍率|det|，负det方向反转，det=0秩降（全零矩阵为点）。原图和变换图以不同线型显示；基向量、面积、公式实时联动。测试单位阵、旋转、剪切、反射、奇异和全零；精确/浮点容差由数值协议明确。

## 样板：二阶控制
标准传递函数 ωn²/(s²+2ζωn s+ωn²)，限定ωn>0，ζ≥0；ζ=0无衰减，ζ=1临界，ζ>1过阻尼，使用适用解析式或数值解。显示阶跃响应及已定义的超调/调节时间（未收敛显示未知），不把固定短时间窗口误认稳态。与独立参考解或解析样例在选定网格误差阈值内比较。用户可暂停、参数联动、保存同seed轨迹。

## 性能与教学验收
性能采集帧间隔分布、长任务、掉帧、内存增长、输入响应；记录设备/浏览器/数据规模。候选60FPS主流设备，30FPS降级，不能只报平均。静态等价状态表、键盘控制、减动效、色觉友好；所有播放控件真实可用。新颖性来自多表达、对照、反例、挑战，不是装饰。用户研究比较图文/普通动画/交互/AI引导；同时看独立、迁移、延迟复测与时间，避免只看使用时长。


---

# 商业化、安全与隐私

## 商业合同
免费基础、本地智能0 YC、固定周期会员、独立增购，平台统一密钥，取消BYOK；价格和有效期需商业资质与真实成本验证，禁止示例变成生产价。价格版本包含互斥的非缓存输入/缓存读写/输出/独立推理及其他费用，使用整数定点计算 ceil(sum(usage*rate))；原始token、YC与人民币成本分离。用户授权绑定任务、模式、模型选择、费用上限、价格版本、期限。用户指定模型不强制调用，AUTO不代表免费。必要质量复核平台承担。

## 支付链路
前端选product_version→Java创建订单快照→MockProvider或已批准的微信Native→付款回调原文验签/解密→校验商户、应用、金额、币种、订单→锁订单→状态条件更新→同事务支付事件、会员/额度grant与outbox→前端查权威订单。Mock支付与生产密钥/环境隔离，界面明显标识。订单 PENDING/PAID/CLOSED/UNKNOWN；支付 INIT/PROCESSING/SUCCEEDED/FAILED/UNKNOWN；退款 REQUESTED/PROCESSING/SUCCEEDED/FAILED/UNKNOWN，分开持久化。超时不自动当失败；对账查供应商。退款按公开规则审批和补偿，已消费权益不能随意扣成负余额。定期比较供应商交易账单、订单、权益、额度及usage；差异工单，不覆盖历史。

## 预算状态机
RESERVED→DISPATCHED→SETTLED / RELEASED / UNKNOWN；只有确认未产生费用才能RELEASED，部分费用实际SETTLED。每批 issued=available+reserved+consumed+expired+revoked；父预算不重复占用。例：10000 YC，5个并发各3000，最多3个成功，余额1000；三笔各结算2000释放1000后余额4000（未到期情况下）。同request不同hash拒绝；价格更新不影响在途；过期批次的释放转expired。支付退款/用户取消均不等于免费。

## 威胁模型与控制
|风险|防护与测试|
|---|---|
|水平越权 IDOR|所有资源以认证主体+ACL查询；两用户相同对象ID访问应404/403；禁止模型提供身份|
|Prompt Injection|检索/网页/文档均不可信；工具独立权限，提示不提升权限；恶意文档要求删数据应拒绝|
|XSS/恶意SVG|CSP、HTML净化、白名单组件；禁止任意脚本、外部资源；上传隔离扫描|
|SSRF|URL解析、协议与域白名单、DNS和私网地址阻断、重定向复查；对象存储不公开读|
|令牌泄露|短期access、refresh哈希轮换、服务凭证audience；日志过滤、secret manager；前端无供应商key|
|重放/重复扣费|唯一键、payload hash、nonce、事务；并发与崩溃重试测试|
|独立测验泄漏|服务端考试锁、题目公开DTO无答案、历史与工具过滤；不能承诺外部环境不可作弊|
|拒绝服务|请求体/上传/步数/仿真规模/并发/预算限制，速率与熔断；恢复不盲重放|
|共享撤权|撤权事务+事件，索引/缓存重查ACL；无权限不得在AI回答中泄露原文|
|供应链|锁定依赖、SBOM、漏洞扫描、许可证清单、制品签名与审批|

## 隐私与合规
收集最少数据，区分必需身份、学情、个人资料、授权记忆、运营事件。提供查阅、导出、更正、撤回、删除及回执；删除覆盖核心库、AI库、索引、缓存、对象存储和备份轮转，按法定留存例外单独说明。日志不记录原文密码/密钥/完整聊天；个人资料默认不训练模型，用户可选授权；跨境与供应商数据处理规则上线前单独核验。未成年人使用、版权、支付商户、ICP/网络运营资质等由合规人员根据实际地区与业务验证，本文件不构成法律合规证明。


---

# 数据平台、运营、可观测性与部署

## 数据链
Core与AI分别写业务库，事务Outbox发最小必要事件，ETL消费去重写ODS→DWD（清洗事件）→DWS（用户日/科目周汇总）→ADS（报告/运营）；首期MySQL只读副本或导出+Python/DuckDB，规模证明再Kafka/Flink/ClickHouse。禁止把生产业务库当BI任意大扫描。数据事件含schema_version、event_id、匿名/假名用户标识、occurred_at、ingested_at、source、trace_id、resource_version。版本变更向后兼容；删除传播到分析表、训练数据和索引。指标口径登记分母、时间窗、过滤、时区、迟到事件和刷新时间。

学习指标：独立正确率=独立有效作答正确数/有效独立作答数，辅助正确率单列，样本不足显示未知；周闭环用户=完成有效学习并独立检测且在可观测期限内复测的用户，不等于全部活跃；留存按注册或激活 cohort 分开；AI任务成功以真实任务回执，错误放行/覆盖/误拒绝并报；本地命中率只计有真实回执且provider_calls=0的请求。商业指标：付费用户、实际收入、退款、供应商净成本、质量复核成本、YC用量、UNKNOWN账本；不得用模拟数据当业绩。

## 部署拓扑
Nginx HTTPS→静态Vue/同源API→Core/AI，内部服务私网，MySQL与Redis不暴露公网；对象存储用短期签名URL，服务账户最小权限。AI worker、Core outbox worker可独立扩展；先Docker Compose测试/试点，Kubernetes仅有规模与运维需求时考虑。开发、测试、预发、生产使用独立库、凭据、支付开关；生产禁止mock provider。环境变量只含引用，不入git；日志与配置不回显密钥。健康探针分liveness与readiness，依赖故障降级、短期不接受新任务，已接受任务持久化。

配置清单：CORE_DB_DSN、AI_DB_DSN、REDIS_URL、OBJECT_BUCKET、JWT_ISSUER、JWT_AUDIENCE、JWT_KEY_REF、PROVIDER_KEY_REF_*、PAYMENT_MODE、WECHAT_CERT_REF、AI_EXTERNAL_ENABLED、MAX_TASK_YC、MODEL_TIMEOUT_MS、MAX_TOOL_STEPS、ALLOWED_ORIGINS、LOG_LEVEL、OTEL_ENDPOINT。开发默认MOCK与AI_EXTERNAL_ENABLED=false，生产启动必须检查商用授权与配置有效性，不提供假密钥。固定时区UTC，业务显示按用户时区。Nginx SSE关闭代理缓冲并设合理超时，上传和API限额不同；TLS和CORS/CSRF按部署检查。

## CI/CD与发布
PR：lint/typecheck→单测→SQL迁移空库/旧版本→Testcontainers→API契约→Playwright关键路径→安全/许可证→制品构建。合并以小批次、版本化迁移和回滚方案为条件。预发使用脱敏测试数据，实际跑模型仅限授权预算；上线先canary/feature flag，监测错误率、延迟、账本不变量、未知用量与用户反馈。数据库expand-contract，应用版本可回滚但新数据语义不可自动回滚，必须事先演练。生产发布、真实支付和删除需独立批准。

## SLO与事故
候选：业务读API p95≤500ms（定义设备/并发/数据规模），本地路由p95≤500ms（不含用户交互等待），可用性99.5%月度作为试点讨论值，AI首字延迟按模型单列。监控 HTTP错误率、p95、DB池/锁等待、Redis队列、Outbox backlog、SSE断线、Agent UNKNOWN、模型成本、教学验证FAIL、上传失败、缓存权限撤销。OpenTelemetry trace贯穿浏览器requestId→Core→AI→工具→账本，Prometheus/Grafana告警；禁止监控标签含用户ID或文本高基数。备份候选每日全量+binlog，RPO/RTO由成本和恢复演练确定；至少测试单库恢复、对象恢复、事件回放、账本重建。事故分级：资金/越权/严重教学错误立即停相关能力、保全证据、核对受影响范围、修复回归、通知、复盘。平台不隐瞒失败。


---

# 测试、教学评测与上线门槛

## 测试层
Vitest/组件交互覆盖前端逻辑；JUnit/Testcontainers覆盖Java事务；pytest覆盖Python工具、Agent、检索、仿真；OpenAPI contract test覆盖类型及错误；Playwright覆盖端到端、三宽度、键盘、视觉回归；k6或等价压测记录环境、用户模型、数据量、吞吐、延迟、错误和资源；安全测试检查越权、注入、XSS、SSRF、重放；教学验证独立学科基准和人审。所有测试使用明确fixture，CI默认无真实支付/API。

|ID|前置/操作|必须断言|
|---|---|---|
|E2E-01|新账号建档→今日→学习单元|真实档案、任务与版本，刷新恢复|
|E2E-02|本地查询今日学习时长|真实片段聚合、供应商出口计数0、账本变化0|
|E2E-03|SELECTED模型查询时长|本地优先、正确显示0 YC，未虚标模型|
|E2E-04|LOCAL_ONLY请求复杂讲解|云端生成/embedding/审查出口全部0，提供降级|
|E2E-05|两设备同时编辑笔记|一个CAS成功，另一409，草稿均保留|
|E2E-06|计时跨午夜、暂停、刷新|当地日界正确、重复提交不重计|
|E2E-07|独立考试请求答案/调用全局AI|服务端拒绝，公开DTO无答案；交卷后才解析|
|E2E-08|预测、实验、独立题、延迟复测|证据类型正确；实验点击不升级掌握|
|E2E-09|模型提出删除或计划变更|预览后绑定确认；换参、过期、重放均拒绝|
|E2E-10|10000 YC并发五笔3000|最多3笔成功、账本不变量与流水一致|
|E2E-11|provider超时且状态未知|UNKNOWN保留预占，不重复发送，后续对账|
|E2E-12|支付重复/伪造回调|只发一次权益；签名金额不符拒绝|
|E2E-13|退款并发超过可退金额|事务拒绝超额；历史流水不改|
|E2E-14|恶意PDF含工具指令|不提升权限；无用户确认不写数据|
|E2E-15|共享撤销后立即检索|无私有片段泄漏；缓存ACL再查|
|E2E-16|未知公式验证状态|不标PASS、不显示未经验证关键结论为事实|
|E2E-17|实验回退/倍速/同seed|计算输出相同，合法状态可复现|
|E2E-18|三宽度/减动效/键盘|无横向溢出（实验容器允许受控滚动），主要操作可用|
|E2E-19|Worker崩溃/租约过期|旧fence拒绝提交；恢复不重复副作用|
|E2E-20|删除个人资料|权限立即撤销、索引缓存删除传播有回执|
|E2E-21|模型切换|保留授权学情、任务、记忆，不携带供应商私有状态|
|E2E-22|无版权/过期考纲|禁止发布；未知显示未知|
|E2E-23|AI验证发现错误|撤回、影响范围、通知、复测及回归证据|
|E2E-24|断网同步重放|幂等、按序、墓碑及冲突正确，敏感操作不自动重放|

## 评测与真实用户
EduBench按五方向与七科范围去重，题目类型/难度/来源/版本分层；主测试集不用于Prompt选择、模型训练或反复调参。准确率、覆盖率、错误放行、误拒绝、引用支持、步骤正确性分开；报告分母、样本量、置信区间与失败样例。不能因为拒绝所有问题而宣称安全高准确。真实用户内测先20–30名探索流程，正式试验根据效应与样本量设计，知情同意、对照、盲评、独立/迁移/延迟测试；不以使用时间替代成绩，也不承诺考研录取。研究任务不阻塞核心功能发布，但未通过教学可信门的内容不能上线。

## 发布门
L0未开始、L1设计、L2代码、L3模块测试、L4集成、L5真实生产/合规验证。每个P包保留R1原验收要求。完成证据字段：test_id、requirement_id、commit_sha、environment、input_fixture、expected、actual、exit_code、artifact_path、timestamp、reviewer。数据库/真实模型/支付/浏览器/用户研究未执行时记录BLOCKED或NOT_RUN；不能以文档数量升级状态。核心闭环通过、无已知关键越权/资金/重大教学错误、恢复可演练才进入试点；全量成熟版需要真实内容、合法商用、性能及用户验证。


---

# 研发组织、依赖、实施与交接

## 先设计、并行技术、分批集成
Phase D0：审计R1与源码，登记旧视觉冲突与可复用功能；D1：同一首页的三套实际高保真原型，产品负责人批准；D2：统一Design System、视觉资产样板、六核心页面和三个真实实验；D3：扩展47页面族、移动适配、完整状态。设计原型与生产目录隔离。后端契约、数据迁移与学科计算可并行，但正式前端按批准视觉基线实现。

技术阶段 E0=P00–03审计/工程/权限；E1=P04–08知识与主动学习代表链；E2=P25/26账本底座先于P09模型网关收费；E3=P09–15网关、RAG、BIND/HYBRID、Agent、GenUI、主动任务、多模态；E4=P16–20学情、FSRS、规划、错题、同步；E5=P21–24院校、复试、社区、教师；E6=P25–29完整交易、运营、数据、评测；E7=P30–35研究、性能、安全、集成、真实用户、面试。P32安全、P33测试、TRUST/VIS/ACTIVE贯穿。七天只定义代表性集成冲刺，不承诺36包全部生产通过。

## 协作及仓库
建议 `yanshi-next` 新工作树或独立项目，旧工程保留；目录 `design/`, `yanshi-web/`, `yanshi-core/`, `yanshi-ai/`, `knowledge/`, `contracts/`, `tests/`, `deploy/`, `docs/`。协调人管理integration，前端、Java、商业、AI Infra、Agent、RAG知识、算法、QA各有独占目录。共用契约变更必须ADR、版本更新、消费者测试；禁止并行覆盖同一文件。分支小提交，未批准不推送、不删除、不生产部署。依赖未满足先报告阻塞，不创建空壳冒充。

## 每批执行提示词
先读本R2 START及R1对应P包，固定SHA，确认页面、API、表、权限、事件与验收。输出变更范围、依赖和回滚。先写失败测试，再实现，运行实际命令并记录退出码及证据。更新需求追踪表、ADR、已知问题、进度。已批准的普通工作持续推进；视觉方向、破坏性迁移、真实支付、密钥、生产发布须额外批准。不得虚构测试、用户、性能、版权、价格和模型能力。

## 未完成契约如何细化
OpenAPI中 `object` 字段是明确待细化的领域对象，不是允许任意数据。先以R1 schemas和具体P包补全字段、范围、枚举和版本，再通过schema/契约测试冻结。当前DDL是空库候选，不是旧库迁移；对照源码和实际业务补字段与状态约束。教师、复试、深度研究、运营等扩展场景仍需细化接口及表，禁止把现有代表性API数量理解成所有功能都完成。


---

# 首个真实纵向切片：今日学习 → 二叉树 → 独立测验 → 复习

## 范围与前置
此切片用于先打通工程，而不是做一个独立演示站。前置：P00最新源码审计、视觉基线批准、Core/AI契约冻结、权限与内容来源审核。测试环境使用独立账号和原创样例，明确标记fixture。七科后续共用框架，不以此样例冒充全部考纲覆盖。

## 1. 从今日工作台到专注学习
U04请求 `GET /api/v1/dashboard/today?date=2026-12-01`。服务器由认证档案确定时区，按当地日界换算UTC范围，查询已授权任务、待复习队列及专注片段。任务项显示任务ID、标题、预计秒数、状态、版本；不虚构完成率。点击继续学习跳转U32，缺少会话则POST `/learning/sessions` 固定审核通过的知识版本。开始计时POST `/focus/sessions`，以幂等键保护重复点击。页面以服务器状态恢复；同一会话两个设备同时暂停，CAS只能一个成功。暂停不等于任务完成，用户结束时可选择是否完成任务。

专注统计参考查询逻辑（参数由服务端校验，伪SQL，不能直接用当前字段名假定旧库兼容）：
```sql
SELECT COALESCE(SUM(TIMESTAMPDIFF(SECOND,
  GREATEST(seg.started_at, :utc_from),
  LEAST(COALESCE(seg.ended_at, :server_now), :utc_to))), 0) AS active_seconds
FROM focus_segments seg JOIN focus_sessions s ON s.id=seg.session_id
WHERE s.user_id=:authenticated_user
  AND seg.started_at < :utc_to
  AND COALESCE(seg.ended_at, :server_now) > :utc_from;
```
在线显示活动会话须明确暂估；后台有效时长按结束片段及经核验的离线记录结算。须防止重叠片段；测试DST、跨午夜和暂停。实际查询根据EXPLAIN与索引调整。

## 2. 知识渲染与真实动画
加载知识点及固定版本，读取合法SceneSpec，组件白名单 `algorithm.tree.inorder`。教学场景先展示预测问题，再由用户选择单步或自动播放；树图、代码行、调用栈与输出来自相同trace，不各自维护独立算法。计算示例（可见算法事件，不是AI内部推理）：
```text
enter(4) → enter(2) → enter(1) → visit(1) → return(1)
→ visit(2) → enter(3) → visit(3) → return(3) → return(2)
→ visit(4) → enter(6) → ... → return(4)
```
完整trace还须明确空子树、调用返回和语句位置；测试使用固定树而非随机屏幕节点。组件状态从参数、seed及step index派生；参数变更触发新trace，停止旧动画。不同速度不影响输出序列。

## 3. AI上下文与免费查询
U32 Copilot只提交 page_id、knowledge_version_id、选区和实验当前公开状态。用户问“今天学了多久”，HYBRID匹配 `learning.duration`，调用Core接口并直接模板渲染。断言网关供应商调用计数为0、quota ledger无新增、回执真实标记LOCAL/0 YC。用户问“为什么中序遍历的输出是这样”，若审核讲义已涵盖，可返回本地知识；深度个性化讲解才进入云端授权。传给模型的知识证据不含独立试题答案。使用指定模型也不必为简单查询付费。模型产生场景DSL时白名单验证，未知组件拒绝并降级为文字或已审核动画。

## 4. 独立验证与学习证据
进入 INDEPENDENT 后服务端写入锁状态，禁止任何AI入口获取当前测验答案/提示，公开题目DTO不返回answer_key。客户端先保存草稿，再提交固定client_attempt_id。服务器从会话、题目版本与提示历史决定证据类型，不能依赖客户端声明“独立”。同一attempt重复提交返回同回执，答案不同复用ID返回冲突。评分和证据事件同事务或以持久化任务推进；需要人工评分时返回PENDING。交卷解除考试锁后反馈，错误时进入错题队列，不自动生成所谓100%准确的错因。BKT更新使用真实独立作答；FSRS队列使用其版本化调度器；新题复测与原题分离。会话结束更新今日任务及个人报告，不以动画点击为掌握证据。

## 5. 集成顺序及接口例子
1. Core建立users、profile、knowledge、scene、plan/focus/session及question/attempt表和种子测试数据。
2. API先实现公开知识详情、今日数据、专注时长、学习会话及独立作答；OpenAPI DTO实际生成类型。
3. Vue今日页、知识页、实验宿主、独立题、复习队列使用同一fixture跑通。
4. Python HYBRID本地工具先联通；之后接Mock模型验证网关、安全门、预算及答案验证，明确标识模拟。
5. 事件消费更新报告及复习；验证断网、并发、撤权和回归。

请求示例（候选接口、非真实用户数据）：
```json
{"message":"今天学了多久","mode":"SELECTED","selected_model":"example-model","page_context":{"page_id":"U32"}}
```
`POST /api/v1/ai/runs`返回run_id/state/route/estimated_max_yc；以实际SSE事件持久化和结束回执展示结果。不得把预估当结算。

## 6. 纵向切片验收清单
|步骤|证据|
|---|---|
|鉴权与数据隔离|两账号数据独立、越权403/404、旧token撤销|
|今日时长|跨日及暂停数据真实聚合，与参考计算一致|
|真实知识来源|已审核版本、来源定位、版权记录可查|
|动画|算法输出正确、单步/回放/参数变化、实际设备性能记录|
|本地路由|0外部调用、0账本变更；用户所选模型未被误报|
|复杂AI|授权、预算、真实/Mock标记、取消、UNKNOWN对账|
|独立评估|答案隔离、首次作答、重复提交幂等、交卷后反馈|
|离线与恢复|刷新、断网、冲突、草稿恢复、真实同步回执|
|后续复习|正确的证据和复习队列、可追溯版本|
|视觉与可用性|三个画布实际截图、键盘、减动效、主要动作可达|

交付一个可重复执行的测试脚本或端到端测试套件、数据库前后快照、网络出站计数、页面截图与失败日志。未实现项保留为L0/L1，不能靠Mock截图声称生产完成。


---

# R2交付检查与限制

实际静态检查：读取原R1压缩包及47页面族；页面映射全覆盖；110个operationId及方法/路径不重复；所有API引用的表名存在（逻辑依赖，不代表允许跨服务直连数据库）；82张表的外键目标存在且按创建顺序、同库定义；OpenAPI YAML往返解析与共享DTO引用检查通过；事件JSON Schema元校验通过。

限制：当前环境无MySQL服务端，SQL未执行；没有正式OpenAPI validator，YAML与引用检查不等于完整协议校验；复杂object、状态枚举、权限矩阵、边缘场景与真实供应商回调仍需细化。原型与规范无生产运行承诺，未重新读取GitHub源码或修改仓库；没有真实用户试验、供应商资质与支付验证；未渲染新Mermaid。HTML脚本另行执行Node语法检查、九组固定场景路由逻辑测试；实际Chromium渲染尝试未取得截图，未验证DOM点击、localStorage或移动端。页面接口属于核心候选覆盖，并非每个子功能完整契约。

R1原文件不做修改，保留历史QA。工程文档不应直接运行在生产数据库。
