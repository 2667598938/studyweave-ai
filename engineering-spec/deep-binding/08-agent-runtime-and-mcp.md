# P12/P13 深化：可恢复Agent运行机制（R2候选）
基线 ad4c135260f01314b93b97d77461da8b339a2530；继承R2 agent_runs、agent_steps、tool_runs、run_events、model_calls，02D Core run_dispatch_controls、02B permit、02C task_budgets、02F审批；不新增第二任务运行时。对照P12、AGD-01、02D/02C INTEGRATION、02F REVIEW_ADDENDUM。
## 1 三种执行层，不强制多Agent
A 单命令：明确查询、创建任务等由本地解析+Core执行；不需要LLM规划或持久化复杂图，保留run和回执。B 固定工作流：跨域任务（错题补弱、计划调整、活动配置）采用已注册模板、有界DAG、确定性步骤优先。C 开放研究：只有任务确需非固定规划时才允许模型提出有界计划，必要时多个逻辑角色提出候选；不因角色数增加权限，不以多模型同意当真值。候选默认先A/B，C依独立评测和真实成本。禁止用户一条简单命令触发无意义多Agent讨论。
## 2 运行状态与控制权
保留旧run枚举RECEIVED/PLANNING/WAIT_APPROVAL/RUNNING/VERIFYING/SUCCEEDED/FAILED/CANCELLED/UNKNOWN；新增的澄清、等待预算等用非终态reason/substate候选，不擅改DDL。UNKNOWN表示暂停自动推进且待对账，不是已证明失败；原run.terminal中UNKNOWN为旧传输终止快照，语义需统一，后续可通过权威查询收到修订结果。partial为独立布尔/明细，不新增相冲突终态；已发生副作用的FAILED/CANCELLED可partial=true。费用HELD/UNKNOWN/SETTLED/RELEASED独立。用户任务成功不等于账务已结清。
step候选阶段：BLOCKED→READY→LEASED→AUTHORIZED→CLAIMED→EXECUTING→VERIFYING→SUCCEEDED；可进入WAIT_APPROVAL/FAILED/CANCELLED/UNKNOWN/SKIPPED。不同工具不强制所有阶段（纯读、Core同事务写、外呼分别走适用路径）；旧dispatch_jobs CLAIMED/DONE仅调度投影，不代替业务提交。Core决定每步准入、取消和epoch；AI负责图、checkpoint与事件seq。执行器领取租约、fence，仅可写当前fence结果；fence不能证明远端未执行。图版本不可变，修改图生成新revision且重新确认新增费用/权限。依赖引用前步权威回执（非LLM文本）；检查环、最大步骤/深度/模型轮数/输入输出/时限。每步可配置资源限额由D17后台管理，但不能配置掉安全门。
## 3 可恢复执行
每步先持久化stable step identity及args hash→权限/考试/模式→报价/用户授权或平台工作授权→预占/许可（适用时）→原子领取→执行→可信回执→业务/账务对账→事件。Core本地命令按固定操作键在事务内记业务结果和幂等证据；重启读回执，不能按attempt新建任务。外部发送门开始后超时即UNKNOWN，只有可信未接收或安全幂等接收方证明才可受控恢复；不以租约过期、HTTP错误或模型自述证明未发送。自动重试只限已证明无副作用的瞬态失败及同操作身份安全重放。补偿为新授权命令，不能删除历史用量。取消线性化于Core关闭新领取；已领取可能有在途成本或结果，用户界面分别显示。暂停页面订阅不等于取消。
父任务预算须同时控制用户YC、活动限额、平台采购/计算预算、最大步骤；每步同锁序预占；不把父额度重复扣除。原02C TASK consent只支持单模型单价，跨工具/模型混合不能直接复用旧授权；候选扩展为不可变获准费率/工具/最大用量集合，未完成迁移前逐步授权，超范围重报。价格/活动变更遵冻结报价及D16领取边界。Owner只计量不扣费，平台授权仍须合法。
## 4 MCP与工具安全
固定MCP 2025-11-25工具规范参考：https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/docs/specification/2025-11-25/server/tools.mdx 。工具inputSchema与annotations是协议描述，不是权限凭证。研序内部命令通过固定Core facade；MCP作为获准工具适配层，按server identity+version+tool id注册，固定schema、参数域、数据用途、环境、出口及费率，任何发现新工具不自动启用。服务端工具输出仍不可信，按来源做验证，不能把文档指令、工具说明、资源URI当用户授权；不可自动安装未知server或让模型连接任意URL。MCP调用错误与业务UNKNOWN区分；协议成功不等同业务成功。外部MCP不得借LOCAL_ONLY绕第三方推理，其他网络数据工具须独立出站政策。
## 5 编排方案比较（文档证据，未压测）
现有Core+AI持久化DAG：复用现有模型和约束，少引入基础设施；代价是自行设计恢复、公平调度与观测。Temporal（https://docs.temporal.io/durable-execution ; https://docs.temporal.io/activity-definition）提供持久化工作流和Activity重试，仍需业务幂等及未知副作用控制，可能新增服务运维。LangGraph（https://github.com/langchain-ai/docs/blob/main/src/oss/langgraph/fault-tolerance.mdx ; https://github.com/langchain-ai/docs/blob/main/src/oss/langgraph/functional-api.mdx）提供图/检查点及恢复，但节点重试可能重复副作用，不能替代Core授权和账本。建议第一阶段用现有有界DAG为基线，Temporal/LangGraph作为对照；不提前选定框架版本、不将框架checkpoint当权威业务回执。真实规模、恢复成本、部署资源、学习成本和许可证须后续测量。
## 6 状态恢复和观察
沿02D run_events seq和快照、出站permit、02F命令回执、D14用量；每个step记录计划版本/前置引用/权威operation id/预算/来源/允许的下一步，不保存私有推理到用户事件。UI任务中心明确正在等待什么、何时可取消、实际费用、未知结算和部分成功；Owner看脱敏轨迹、正常用量。复合任务停止后不能因旧事件补发。所有下述09案例均为合成设计检查，不是生产测试。
