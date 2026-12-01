# 深度绑定 R2：四类代表性业务执行合同
2026-12-01；固定基线 ad4c135260f01314b93b97d77461da8b339a2530。核对R2 engineering/03_DATABASE、04_API、P12/P13、02C/02D INTEGRATION及02D events.schema、02F REVIEW_ADDENDUM、D14–D17。以下为逻辑合同候选，不是新增已经可调用的API、DDL或业务代码。
## 共同合同
用户自然语言或普通UI提交同一业务语义；Core认证会话决定主体、环境、权限和计费purpose。AI只提交候选参数，不得给自己签授权。命令上下文绑定 run_id、step_key、stable operation_id、request_hash、actor_ref、policy/epoch、expected resource versions、quote/consent、expires_at；服务端校验，不接受浏览器自报主体及账务状态。写命令的幂等身份在所有重试间稳定，attempt与fence另存，不把attempt当新业务命令。同键不同hash冲突。同一次执行的账务计量单位、业务回执及outbox绑定同一operation_id。返回 ACCEPTED（受理）、COMMITTED（业务提交）、REJECTED、UNKNOWN；费用状态独立。不能依据AI文字或HTTP 202宣称完成。
D14–D17：学生AI按发布费率，活动适用时可减免；Owner AI只计量不扣费，无用户钱包；平台实际成本独立。所有数值以02C整数YC/microYC与十进制字符串传输，授权上限不突破。旧模型专属价格/permit约束不直接用于本地工具；迁移未完成前不启用收费。安全控制不因余额阻断。普通非AI按钮是否收费待最终决策，按目前候选不扣。
## B01 数据查询 learning.duration.query
输入 date_range（半开区间，用户IANA时区解析）、subject_id?、metric=FOCUS_ACTIVE_SECONDS；禁止任意SQL或用户ID。原R2 focus_sessions/focus_segments和plan_tasks归属为候选权威，科目归属需要明确历史快照或关联（现表task仅knowledge_id可空，不能把缺关联一律归数学）。从本人获准片段裁剪至区间，再取重叠并集；暂停间隔不计，手动补记/离线暂估/服务端确认分别展示。跨科重叠无法分配时单列争议时间，不使分科之和冒充总并集。查询结果字段 metric/unit/value/coverage/as_of/source_refs/unclassified/uncertain；0、未知、部分覆盖分别表达。当前历史记录不足时不推断“有效学习率”。AI查询先公开费率及授权上限再执行；系统内部读取用于权限或报价不另扣用户查询费。计量证据来自查询服务而非模型；同一结果重放不重复扣费，重新发起查询可独立计费。UI图表直接消费结果；原记录明细需再次鉴权。
例（合成）：本地日期内确认片段09:00–09:30与09:20–09:45，另10:00–10:15，总并集60分钟而非70分钟。若其中09:20–09:45为未归类重叠，分类统计必须显示重叠待核。无真实学情数据。
## B02 创建任务 task.create
R2 GET /plans/{plan_id}/tasks、POST /plans、/plans/preview、/plans/{id}/commit 及plan_tasks已存在，但无独立创建任务命令。候选沿唯一plan_tasks身份扩展 origin=MANUAL/AI/PLAN_GENERATED，title，subject_ref?，knowledge_ref?，due_local_date?，due_time?，timezone，target_quantity?，unit?，estimated_duration_sec?，version，status；完成量是独立记录。历史plan_id依附、duration_sec非空、due_at索引和focus FK需要S5迁移。方案A：保留现有plan_tasks，明确每用户一个独立待办容器计划（无自动调度），新任务不隐式修改其他计划；方案B：统一任务主体、计划作为可选关联并迁移FK。优先研究A的兼容性，若污染计划模型则选B；不能隐式创建多个容器、伪造精确时刻或另建AI任务表。未指定时刻为全天任务，不将00:00作为用户要求的提醒时间。
自然语言“明天背100个词”→解析title/quantity/unit/date，科目不明确时待选（可空时保留未知）→任务与价格预览→授权确认→Core锁和事务创建→权威task ID/版本/事件/用量回执→任务卡片及今日/计划页重新查询。单项低风险免二次确认仍待白名单；默认预览。多项任务同一原子批命令，先全量校验、锁对象、全部创建或不创建；提醒等跨域动作另step，不承诺分布式原子。创建不自动启动计时/提醒或标掌握。业务成功但响应丢失查询原operation_id，不能重建。目标版本、内容、费率或授权范围变化须重新预览。
## B03 GenUI query result / action receipt
P13已有UIEnvelope，保持原component_id/schema_version/props/allowed_actions/run_id/fallback；候选增 envelope_id/revision、source_refs+version、generated_at/expires_at、config_manifest_ref、billing_receipt_ref、action_binding_ref。具体JSON Schema后续合并，不另造UI运行时。组件目录任务卡、表格、折线图、计划预览、实验控制；props仅受控数据，禁止任意JS/HTML/SQL、未经批准URL。图表数字直接来自权威结果（不从LLM文本抽数）；展示配置D17不改变结果。未知版本降级文本，动作缺失显示不可用。交互提交 action_id+envelope_id+用户输入，服务端按当前对象/ACL/考试状态重新验证，绑定预览hash及报价；打开组件/刷新同一结果不重复执行原命令。若交互本身是新AI操作，独立D14计费。历史聊天中的任务卡显示当时结果与当前状态，已取消/变更不被旧卡恢复；未提交草稿不被后台配置刷新覆盖。
沿02D SSE持久化seq/断线回放及03F整份教学可信门，任何教学结论未验证不得经卡片/图表提前泄漏；普通业务状态、费用和安全进度可以先展示。业务域outbox与AI run_events不是同一事务；按event_id去重，resource_version只接受更新，发现gap拉权威快照，禁止仅靠聊天本地store。事件不携带私人正文、密钥或完整授权名单。独立测验开始后重验在途交付与旧缓存。
## B04 Owner配置草稿与发布
自然语言“会员本地模型三天免费，首页展示活动”→D16活动草稿（O24）+基准及减免引用(O12)+必要商品权益版本(O16)+UI manifest(O19)→同一发布清单；明确环境、适用身份/模型版本、时区、上下限、活动资格、基础价格、文案和客户端兼容性。AI可查询与创建候选草稿，不自行批准。原02F独立审批/固定handler；低风险白名单或预授权仍候选。Owner后台AI实际模型Token、服务计量及等效量正常记录，charged_yc=0，不为Owner建立充值钱包。无供应商调用的配置草稿无需外部permit；平台外呼成本许可仍适用。
发布前所有引用版本及依赖就绪、影响预览、审批绑定hash，生效以Core权威版本和服务器时间；同一事务可更新同域头指针，跨域若不能原子提交使用预备版本和统一激活门，未齐备不能宣称活动生效。用户端显示与权威报价可能短暂不同；旧免费标签不能授权扣钱。停止/回滚创建新版本，已领取的优惠按冻结报价结算，不改历史订单或已发会员grant。配置下发只允许注册组件，禁止关闭权限、考试隔离、账本守恒或可信验证。若无第二审核人高风险发布保持待审，禁止虚构批准。具体低风险运营边界后续设计。
## 迁移
B01的科目与有效时长口径、B02独立任务实体、B03 envelope/事件、B04发布清单均待S5统一；与02C锁序、价目及D14/D16本地/活动预占冲突处不直接执行历史SQL。仅提供设计与合成算例，不运行数据库、API、真实AI或支付。
