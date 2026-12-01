# S5-D2 Agent、主动任务及跨页面同步
基线 7e05f2416f4013a248dfed0f00d2b52e4e69dd83，继承02D run_dispatch_controls/dispatch_jobs、R2 outbox/inbox/sync_heads/sync_changes、agent_runs/steps/run_events及S5 execution identity。不另造队列、账本或用户任务。
## 正交状态与稳定身份
业务operation：ACCEPTED/COMMITTED/REJECTED/UNKNOWN；运行run：RECEIVED/PLANNING/WAIT_APPROVAL/RUNNING/VERIFYING/SUCCEEDED/FAILED/CANCELLED/UNKNOWN；调度job：保留02D WAITING/LEASED/PREPARING/CLAIMED/DONE/UNKNOWN/CANCELLED/EXPIRED/FAILED；费用：NOT_RESERVED/HELD/UNKNOWN/SETTLED/RELEASED；交付：PENDING/DELIVERED/BLOCKED/UNKNOWN。UNKNOWN暂停自动推进，可经可信核验更正；不将其当永久终态。COMMITTED不被调度超时改成REJECTED。partial独立标志，依据已提交operation与未完成步骤，不依据LLM文本。
run→不可变DAG revision→stable step_key→operation_id（有业务副作用时）→execution_id（每公示计费单元）→job attempt/fence。retry只增加attempt/fence，不增加业务或计费身份；真正新语义必须新step_key及授权。Core核operation actor/intent/hash，沿既有idempotency_records同事务写业务回执、outbox和sync change；新增operation_receipts只为规范回执，不可另有写路径。原job.request_id唯一对应尝试，不当作稳定计费ID。Core关闭领取为取消线性化点，已领取或已发送保留真实成本和业务结果；旧worker不能凭fence证明外部未发送。已提交任务但提醒失败时只恢复未成功且可安全重放步骤；UNKNOWN先对账。
## 主动订阅
subscription按用户授权范围、时区、频控、安静时段、工具范围、费用上限、有效期版本化；ACTIVE/PAUSED/CANCELLED，PAUSED可经当前授权恢复，CANCELLED仅新订阅，不复活。occurrence unique(subscription_id,logical occurrence key)，事件用权威event_key，周期用固定schedule anchor及明确DST语义；同一周期编辑不重发，变更计划前先解释下一触发。状态 PENDING/CLAIMED/RUNNING/SUCCEEDED/FAILED/SKIPPED/CANCELLED/UNKNOWN。领取与取消在同一Core锁序检查epoch；运行前和通知交付前重验。无当前收费授权不执行收费步骤，免费活动结束不默默付费。Redis重领不代表远端无副作用，实例持久化后才ACK；失败恢复沿outbox/inbox。通知失败独立，不重建已提交任务。
## 同步三条通道
1 Core outbox：内部至少一次事件，event_key唯一；消费者inbox同事务去重和更新投影。事件版本变化拉权威对象。2 Core sync：用户维度sync_heads.sequence_no事务递增，sync_changes持久化，pull以授权cursor读取；事件只提示变化，不通过客户端事件执行命令。cursor绑定主体、环境、权限epoch和保留期。撤权后过滤旧payload，tombstone优先，必要时清除客户端缓存并重新bootstrap。3 AI SSE：run_events.seq在AI事务内按run锁增，保留02D Last-Event-ID，410重新拉snapshot；Core业务回执经认证事件/查询引用进入AI投影，不能靠run terminal修改Core事实。费用事件消费同一execution身份，v1/v2不重复结算。禁止跨库事务或宣称三个序号可直接比较。
页面统一以resource_id/version、operation receipt为依据；历史聊天任务卡显示当时结果和最新状态，旧组件修改时CAS冲突要求新预览。配置manifest变化不覆盖未提交草稿。GET读取、SSE重连、重复渲染不触发原收费操作。权限及考试状态必须在真实交付重验，旧缓存不提供绕行。GenUI沿原UIEnvelope扩展资源版本、回执引用和manifest，不下发任意脚本。
## 合同边界
原02D事件类型与旧run terminal UNKNOWN语义通过权威快照修订，不强制把所有本地命令塞进模型dispatch。完整数据库锁序、权限/考试/隐私和可信验证在E工作包统一。13、16、17只是候选数据字典与接口事件片段。
