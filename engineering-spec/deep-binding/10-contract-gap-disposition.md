# R2 契约冲突与迁移归属
|ID|已核原始证据|缺口|候选处理/归属|
|---|---|---|---|
|C37|R2 04_API U05仅GET tasks、POST plans/preview/commit；03_DATABASE plan_tasks依附plan，缺数量/单位|独立待办和计划任务的身份|B02两方案，S5定数据/API及索引，不建第二任务库|
|C38|R2 focus_segments/focus_sessions、plan_tasks知识关联可空|时长分科及重叠口径|B01定义并集/未知/来源；S3学习证据与S5合同|
|C39|02C INTEGRATION 预占必须model price、provider cost、非LOCAL_ONLY；授权单模型单价|D14本地计费、D16优惠、多工具任务|共享账本，不假造provider/permit，S5统一价目、预算锁及预占|
|C40|P12 run状态与02D run.terminal UNKNOWN、billing.changed独立|UNKNOWN不能当失败、部分完成及对账|08分别记录业务、调度、费用及交付；S5事件状态兼容|
|C41|P13 UIEnvelope只含原字段；02D run_events与Core outbox不耦合|过期卡、跨页版本、D17配置|B03增强版本/回执，S2组件规范与S5事件契约|
|C42|02F REVIEW_ADDENDUM §5 platform_ai_authorization_targets绑定eval_bundle_versions|Owner助手/内容生产不能用虚假评测bundle获取授权|沿原阻断，S5通用执行配置或限定purpose；不绕开许可|
|C43|02D 02C与03F现有发布、价格、模式和缓存门|GenUI/多Agent/活动不能让旧授权继续泄题、收费|每步及交付再验；S5迁移后独立验收|
上述均为OPEN，C39与旧C27/C28关联，C42继承既有02F阻断并非新发现的生产故障。不是全仓逐行迁移。后续优先七科差异和学习科学，不继续增加大量意图；Agent/MCP评测及长期记忆专项仍需研究，正式合同迁移统一S5。
