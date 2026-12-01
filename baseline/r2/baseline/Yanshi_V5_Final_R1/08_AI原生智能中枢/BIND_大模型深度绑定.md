# BIND · 大模型深度绑定与统一运行时
归属 P03/P09–15/P20/P25–26/P29/P32；P0。模型是可替换推理器，不是业务数据库或权限主体。

## 统一调用顺序
1. Web AI SDK注册page_id、resource_id、selected_content、session_id、view_version；客户端数据不可信，后端由会话确定主体，资源ACL与授权后加载事实。
2. Context Orchestrator按任务从产品、学科、个人、官方情报、教学策略检索空间选择最小必要上下文。优先保留系统安全、任务目标、工具声明；对旧历史摘要，按Token上限裁剪，记录丢弃原因。用户上传文本、检索结果及工具输出均为数据，不提升指令权限。
3. Prompt Registry组合身份、产品事实、教学策略、场景、用户授权数据、工具和输出格式；每版固定hash，灰度和回滚，不能靠Prompt实施授权。
4. Model Registry检查供应商合法状态、能力(工具/JSON/流式/视觉/语音)、版本、价格、地区、健康。用户指定模型不静默换高价；能力不足降级到仅答疑或明确授权替代。
5. Java按任务授权预算和本次上限原子预占；Python adapter调用；标准化流式事件与实际usage；异常进入UNKNOWN核实。模型的tool_calls只是建议。
6. Agent Runtime验证参数、身份、对象权限、risk、budget、教学模式、nonce、资源版本；调用Java业务API或确定性工具；将结果最小化后回传模型；超过步数、时间、预算立即暂停/终止。经过TRUST验证再发布关键教学结论。
7. 通过UI Action Registry下发白名单动作；客户端重复检查schema、视图版本，用户导航/关闭优先；操作结果回传，写状态由Java持久化。

## 产品认知注册与前端SDK
产品库与学科库分开。page_registry含page_id、route template、allowed_context_fields、capability_ids、policy_version；feature_catalog含上线状态和适用角色；tool_registry含input/output schema、owner、scope、risk、timeout、idempotency、budget、side_effect；组件注册表含版本、props_schema、actions、fallback。构建时从真实路由及OpenAPI生成候选，CI校验路由和工具引用存在，未上线不能被模型推荐为已可用。
前端 composable useAiContext：mount register，route change 更新，unmount清理；selected_content由用户选中，不自动上传完整笔记。UI动作 navigate/highlight/scroll_to/open_panel/render_component/set_experiment_params/preview_form/compare_versions/start_learning_session/show_confirmation；只能已注册路由或对象ID；禁止任意URL、HTML、DOM selector、脚本。过期view_version丢弃动作并提示重试。

## 工具权限与执行
|风险|例子|约束|
|---|---|---|
|R0|公开知识检索|来源许可、速率|
|R1|个人错题、账单查询|资源ACL、最小字段|
|R2|草稿、实验、练习|明确作用域、可撤销|
|R3|改计划、删除笔记、分享|preview + 用户确认 + CAS commit|
|R4|付款、退款、公开隐私|独立业务界面强授权，Agent仅草稿/解释|
|R5|密钥、任意SQL、跨用户|拒绝，无降级旁路|
确认绑定 user_id、action、resource_id、args_hash、resource_version、nonce、expires_at、policy_version；单次消费；参数变化必须重新预览。MCP适配器映射到同一Tool Registry，远端服务器受白名单、出口限制、工具能力审核；外部输出不可信。

## 持久化与恢复
agent_runs: RECEIVED/PLANNING/WAIT_APPROVAL/RUNNING/VERIFYING/SUCCEEDED/FAILED/CANCELLED/UNKNOWN。agent_steps持久化step_key、attempt、lease、heartbeat、input_hash、result_ref、price_version、checkpoint；唯一(run_id,step_key)，外部供应商请求ID单独存。租约过期仅接管未执行/确定可重试步骤，未知副作用先核实。取消不是退款保证；发送取消请求、记录实际usage、释放未用额度。多Agent共用运行时，任务DAG无环、最大步数和扇出、调用链预算；简单问答不启用多Agent。16个角色(总控、数学、408、控制、英语、政治、规划、学情、题库、知识、择校、复试、客服、运营、运维、审核)是逻辑策略而非16个独立部署。

## 统一协议与记忆
消息事件：run.started、text.delta(仅非关键可流式)、tool.requested、tool.completed、verification.completed、ui.component、approval.required、usage.settled、run.terminal；event_id单调、SSE断线Last-Event-ID恢复，客户端去重；关键公式/答案通过TRUST缓冲后显示。ModelProvider.generate/stream/capabilities/health/normalize_usage；供应商私有推理状态不跨模型复制。Memory保存工作、情景、语义、学情、程序性五类，事实/推断分离、source_id、expires_at、用户可查改删，删除传播至索引/缓存；切换供应商只传必要授权摘要，不传密钥、账本内部字段或他人数据。

## 示例：二重积分补弱
get_learning_evidence → knowledge.retrieve → math.region_experiment → quiz.prepare → plan.optimize → plan.preview → 用户确认 → plan.commit → review.schedule。若前测证据不足，先发诊断题而非猜测错因；若预算不够，提供低成本已审核静态内容；若计划版本变更，409重新预览。每一步记录trace_id、工具/Prompt版本、usage、审批证据和结果哈希。

## 强制验收
BIND-T01 同用户不同模型保留授权学情；T02 不同用户隔离；T03 客户端伪造page/resource无越权；T04 PDF中恶意指令不触发工具；T05 模型无工具能力时不执行高风险操作；T06 重复审批/过期/参数篡改均拒绝；T07 SSE断连不重复执行；T08 取消/超时/UNKNOWN不双扣；T09 用户指定模型不静默提价切换；T10 记忆删除后检索不再返回；T11 UI动作过期/任意JS拒绝；T12 触发任务预算、冷却和关闭有效。

## D13 增补：混合智能执行（优先于旧版所有请求走模型的描述）
统一自然语言入口先本地路由，必要时才云端推理。AUTO / SELECTED / LOCAL_ONLY 三模式；本地业务与算法0 YC；用户指定模型不意味着每次调用云端，明确请求模型分析仍需授权及预算。所有外部模型及辅助模型均受隐私和模式门控。收费调用必须先预占；所有工具必须经过ACL、教学模式与风险校验。详见 08_AI原生智能中枢/HYBRID_混合智能执行引擎.md；HYB-T01–T24 为新增验收。
