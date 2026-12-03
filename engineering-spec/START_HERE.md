# D0/P4 当前生效 · Muse正式开发首切片交接
[D0/P4最终交接](../project-management/preparation/P4-MUSE-FINAL-HANDOFF.md)优先于下文历史。仅Muse A0原范围预检及实施，保留原门禁。

## 历史记录（以下旧状态不作为现行执行授权）
# 现行工程准备入口 · Muse单线
[Owner指令](../project-management/D0-MUSE-SINGLE-TRACK-20261204.md)优先于旧双轨；[Muse入口](../handoff/MUSE-START-HERE.md)。先收敛现有工程合同，不新增产品功能。

## 先前历史（保留，不作为现行执行授权）
# 当前正式工程入口 · 2026-12-04
[D0限定准入](../project-management/D0-DEVELOPMENT-ADMISSION.md)、[Owner授权](../project-management/D0-OWNER-RESUME-20261204.md)优先。停止扩展，只A0可领取并先预检；S7等门保持，逐切片冻结。旧计划是历史参考。

## 历史原文（保留）
# 研序 Engineering Specification Repository
基线 f71dd0d195a509ab62a4d73a2eb81cf8c5c060d4；2026-12-01。现阶段仅前期研究、产品与技术设计，不开发正式软件、不部署、不无限搜集题库。保留全部历史R1/R2/R3编号及材料。
统一入口：00-research-charter.md；01-requirements.csv（36原需求）；02-page-register.csv（47页面族）；04-workstream-register.csv（40专项）；05-owner-register.csv（24后台模块）；06-conflict-register.md；07-core-journey-design.md；08-research-roadmap.md。03-feature-register.csv已归并02A–03G共13批115条候选功能记录，保留原追踪表及关联线索；逐功能REQ语义映射待复核。映射为候选，逐项语义复核及合同冻结尚未完成。原PRD、来源路径及历史状态保留。R1为baseline/r2/baseline/Yanshi_V5_Final_R1，R2为baseline/r2/engineering；02A等为specs内专题。
研究验收按需求、决策、交互、契约语义与异常路径评审，不以生产实现为前置门。实际原型、参考验证、生产实施独立记账；不把模拟数据或历史测试当生产证据。

现行研究增量：[S1 全量产品需求](S1/START_HERE.md)（67能力族、144操作组，结构关联已核）；[S2 视觉与交互首批](S2/START_HERE.md)（候选设计系统、首批内存原型、脚本逻辑检查；真实UI验收未完成）。

现行优先：[全局语义审计与AI原生架构](global-audit/START_HERE.md)。暂停零散原型扩张，先解决业务架构、导航、教学差异与技术可行性。

**D14现行计费决策**：[统一智能计量与计费](global-audit/09-unified-ai-metering.md)。本地AI不是免费；Owner后台AI只计量不扣费。历史计费文档保留追踪，冲突处以D14优先。

**D15会员及Token商业模式**：[统一商品、周期发放及充值规则](global-audit/10-membership-token-commerce.md)。Owner仍只计量不扣费，实际支付暂缓。

当前重点：[AI深度绑定专项](deep-binding/START_HERE.md)：144历史操作组候选映射、D14/D15扩展、注册/上下文/路由、旧计费修订及NLU评测方案。

动态运营补充：[D16 活动与用户端实时配置](global-audit/11-dynamic-operations-and-campaigns.md)，保留D14/D15基础收费，活动可减免；未发布真实活动。

**D17顶层原则**：[Owner Control Plane](global-audit/12-owner-control-plane-principle.md)，全域规则配置化、授权发布与版本治理；后续所有规格遵循。 [24模块配置映射](global-audit/13-owner-configuration-crosswalk.csv)。

当前研究：[七科教学与学习科学](learning-science/START_HERE.md)，共享引擎与独立考试范围、主动学习、证据、算法候选及效果验证。

[知识内容与交互引擎](content-engine/START_HERE.md)：场景匹配、计算与渲染、内容工厂、Owner运营及合成验证。

[横向智能与技术可行性](horizontal-intelligence/START_HERE.md)：记忆、主动智能、多模态、部署容量及降级；下一步完整页面设计与统一工程契约。

[全产品页面与交互设计](S2/full-product/START_HERE.md)：35用户/教师页面族、24 Owner模块、144历史操作组映射与新增能力；后续S5统一契约。

[S5统一工程契约](S5/START_HERE.md)：50冲突分派、账务与配置发布逻辑迁移；后续物理DDL/API/事件统一。

[S6剩余商业与服务合同](S6/START_HERE.md)：会员续期退款、院校复试、教师社区客服、隐私与经营分析；候选政策及验收。

[S7全仓核心契约审计](S7/START_HERE.md)：API/SQL/事件/候选实体与144动作索引、路径裁决及上线阻断。

## 当前优先级变更
[逐功能产品评审与签核](product-freeze/START_HERE.md)：用户要求先逐项确定产品功能、流程、实现与缺口并征求意见。暂停S7继续合并，先完成产品功能定稿。已有S0–S7研究保留；未批准内容不视为产品冻结。

## R9 双主线现行管理入口
[产品与工程双主线](../project-management/RESEARCH-TRACKS.md) · [R9原始研究](../project-management/rounds/20261202-R9.md) · [当前项目状态](../project-management/PROJECT-STATUS.md) · [豆包入口](../handoff/DOUBAO-START-HERE.md) · [实施队列](../project-management/IMPLEMENTATION-QUEUE.json)。历史条目不覆盖，签核与现行管理表优先；仅AUTH-A0隔离工程获实施授权。

## 当前全局暂停（2026-12-02）
[纯产品研究模式](../project-management/PRODUCT-RESEARCH-MODE.md)优先于此前双轨及A0实施条款；所有实施任务暂停，旧授权及证据保留。仅产品研究，恢复需明确Owner授权。

## 产品研究现行入口
[NOTIF05/06签核及原件](product-freeze/START_HERE.md)，[项目状态](../project-management/PROJECT-STATUS.md)，[纯产品研究模式](../project-management/PRODUCT-RESEARCH-MODE.md)。NOTIF07继续研究，实施任务全部暂停。

## NOTIF07签核及现行研究进度
[产品索引](product-freeze/START_HERE.md)：NOTIF07正式批准，ACCOUNT06专题7/9；继续NOTIF08。全部实施任务仍暂停。

## NOTIF08签核及现行研究进度
[产品索引](product-freeze/START_HERE.md)：NOTIF08正式批准，ACCOUNT06专题8/9；继续NOTIF09与整体签核准备。全部实施任务仍暂停。

## 现行产品整体签核进度
[ACCOUNT06正式签核](product-freeze/reviews/ACCOUNT-06-final-signoff.md)：专题9/9，整体5/67。[产品活动登记](product-freeze/01-review-register.csv)已同步此前ACCOUNT04/05及本轮ACCOUNT06独立签核；历史登记见归档。继续ACCOUNT03整体签核收尾；全局暂停实施优先。

## 账户服务整体签核完成
[ACCOUNT03正式签核](product-freeze/reviews/ACCOUNT-03-final-signoff.md) · [产品活动登记](product-freeze/01-review-register.csv)。账户6/6，整体6/67；GATED及全部安全门保留。下一项公开入口及引导研究，U01/U03关联LEARN01/PLAN01，不增加能力族。开发全局暂停。

## 公开首页及引导正式专题签核
[原件及签核](product-freeze/reviews/PUBLIC-ONBOARDING-owner-signoff.md)；考试年份可自定义。关联LEARN01/PLAN01，整体仍6/67，下一项PLAN01；全部实施暂停。

## PLAN01整体产品正式签核
[签核](product-freeze/reviews/PLAN-01-final-signoff.md) · [活动登记](product-freeze/01-review-register.csv)。整体7/67，备考工作台1/6；继续PLAN02。开发全局暂停。

## PLAN02整体产品正式签核
[签核](product-freeze/reviews/PLAN-02-final-signoff.md) · [活动登记](product-freeze/01-review-register.csv)。整体8/67，备考工作台2/6；继续PLAN03。开发全局暂停。

## PLAN03整体产品正式签核
[签核](product-freeze/reviews/PLAN-03-final-signoff.md) · [活动登记](product-freeze/01-review-register.csv)。整体9/67，备考工作台3/6；继续PLAN04。开发全局暂停。

## PLAN04整体产品正式签核
[签核](product-freeze/reviews/PLAN-04-final-signoff.md) · [活动登记](product-freeze/01-review-register.csv)。整体10/67，备考工作台4/6；继续PLAN05。开发全局暂停。

## PLAN05整体产品正式签核
[签核](product-freeze/reviews/PLAN-05-final-signoff.md) · [活动登记](product-freeze/01-review-register.csv)。整体11/67，备考工作台5/6；继续PLAN06功能与交互研究。开发全局暂停。

## PLAN06整体产品正式签核
[签核](product-freeze/reviews/PLAN-06-final-signoff.md) · [活动登记](product-freeze/01-review-register.csv)。整体12/67，备考工作台6/6；下一步六族一致性审查及可视化深化，随后LEARN01。开发全局暂停。

## PLAN-CROSS及LEARN01正式签核
[正式签核](product-freeze/reviews/LEARN-01-final-signoff.md) · [活动登记](product-freeze/01-review-register.csv)。整体13/67；继续LEARN02，深化知识来源与生产。全部实施暂停。

## 知识获取及LEARN02正式签核
[签核](product-freeze/reviews/LEARN-02-final-signoff.md) · [活动登记](product-freeze/01-review-register.csv)。整体14/67；继续LEARN03主动学习会话。全部实施暂停。

## LEARN03正式签核
[签核](product-freeze/reviews/LEARN-03-final-signoff.md) · [活动登记](product-freeze/01-review-register.csv)。整体15/67；继续LEARN04动画与真实计算实验；全部实施暂停。

## LEARN04正式签核
[签核](product-freeze/reviews/LEARN-04-final-signoff.md) · [活动登记](product-freeze/01-review-register.csv)。整体16/67；继续LEARN05及408分类深化；全部实施暂停。

## LEARN05及408分类正式签核
[签核](product-freeze/reviews/LEARN-05-final-signoff.md) · [活动登记](product-freeze/01-review-register.csv)。整体17/67；继续LEARN06与本地知识资产专题；全部实施暂停。

## LEARN06及离线知识资产正式签核
[签核](product-freeze/reviews/LEARN-06-final-signoff.md) · [活动登记](product-freeze/01-review-register.csv)。整体18/67；继续七科逐章资产目录、视觉与精度标准、LEARN-CROSS，随后PRACTICE01；全部实施暂停。
