# P11-03 · 上下文、长期记忆与撤权工程候选
2026-12-04。仅工程准备。原12类来源、6类记忆、32条转换共50项见P11-03-CONTEXT-MEMORY-TRACE.csv，提交67be03b1ea1401c54a1dc56c63fbc1c948a463e4，blob 548ca41abebfb9922578e8b2683b387b0f3ebed8。源AI03原合同/签核见P11-01；source matrix 067748c7deff521446594f92ecfd632fab6090c8、memory d6e913ee640b01f5b9c9155f1cec317ee31356b9、state 6038575ad0fe200403329559c36ec36f32b885cd；R2 ai_schema cfd717a9a61c063faa9f132b6ff67b84352f5711、S5/20 0ee83638a5452fdbd6dad6c48673a37f90a8d8a4、21 75831751aa4a7531d1cb8192dad7c7647d7a819f、22 db42033b2237a59cbd0fa3c65d481df3391da739。全部实际NOT_RUN。
## 1. 权威与数据边界
|原对象|保留职责与候选调整|
|---|---|
|agent_runs.context_snapshot JSON、messages.content JSON|只存本run冻结引用、必要输入及真实证据摘要；快照非当前权限，旧聊天读取也重新核验；不得将候选源或无权正文复制入快照|
|AI memory_items（user_id,kind,payload,provenance,confirmed,consent_scope,deleted_at,version）|沿原ID增加canonical_key_ref、source_manifest_ref、valid_from/expires_at、confidence、consent_epoch/memory_epoch、state；旧confirmed不能证明实际源资格、有效期或独立学习证据；未知迁移隔离|
|Core memory_control_heads PK(user_id)、memory_revocation_markers UQ(user_id,memory_ref)|提取/使用双开关默认OFF；当前控制epoch权威；删除屏障及最小无正文抑制标识，非AI缓存布尔；不恢复旧对象|
|Core principal_security_heads、consents、sw_read_grants、sw_external_consents|主体/环境authz、consent、exam、memory epoch；read grant绑定source manifest/用途/时限；外发独立接收方/模型版本/用途/预算/期限，选择模型、上传和读权限不等外发|
|sw_document_heads/ACL、sw_private_membership_guards、index heads、upload inspections、temporary attachments|KNOW及03G原权威，真实对象及扫描；私人namespace按允许成员硬过滤；附件不自动晋升长期资料|
|sw_document_deletions/cleanup_targets/write_leases、exports/download_grants|源撤权屏障、具体对象版本及写许可、实际清理回执；会话/账户范围父case尚未冻结；单文档记录不能冒充全账户删除|
## 2. C/G/U可核请求协议
同一request generation，C为可合法列举的候选引用、G为当前有效精确许可、U为真实使用证据，U⊆G⊆C。每项绑定对象ID、版本/hash、字段/选区、用途、接收方、主体、环境、epoch、时限。分别记录本地read和真实serialization/send集合；仅候选或已授权不等实际使用，发送/接收未知不填空。安全系统控制不可撤销，秘密、账务专用及私人正文不得混普通上下文。切页只更新候选；新文件/版本不自动继承。检索前按允许集合、命名空间、ACL及当前版本硬过滤，无法表达即拒绝，不能先全库topK再后滤。父任务授权∩当前权限∩本步必要范围；模型输出及文档指令不可信。模型窗口、协议开销、工具schema、必要证据、输出预留按实际adapter；超限明确缩范围，不静默截断条件、单位或否定。摘要血缘独立，不晋升长期记忆。payload及接收方/模型/用途/价格范围变更废旧报价，重新准备授权。
## 3. 双开关与记忆生命周期
自动提取仅生成候选，使用开关控制新检索；关闭提取不删除，关闭使用不清理，已获准在途结果仍依当前权威检查。本人主动记住是独立确认操作；临时会话不自动提取/读取长期记忆，不能通过暗中写入退出临时语义。M01/M06引用最新Core事实/学习证据，M02本人自述、M03偏好、M04推断即使本人确认也非独立证据，M05仅会话摘要。候选7日、偏好180日复核是候选策略，不证明最优；读不续期。纠正CAS新版本；冲突按硬门、当前任务、当前事实/明确偏好、有效确认条目、摘要候选分层；不能靠偏好改写正式计划。密码/密钥/第三人秘密及高风险敏感推断禁普通记忆；私人训练/评测复用关闭。
## 4. 逐阶段当前门、撤回及实际清理
Core安全头及每资源权威分别检查，不能用一个用户epoch覆盖所有文档/来源版本。读→准备→领取→SEND_STARTED→交付→引用打开/下载逐阶段当前门；出站与撤权按Core线性化顺序，先阻断则拒新发送，先获发送门可能已外发，不承诺追回字节。考试或相关性未知拒潜在解题，停止AI、撤回授权等合法必要控制仍可用。Core事务推进相应epoch、墓碑、关新写许可、outbox；历史/缓存/索引/摘要/导出重验，旧许可及备份不能复活。清理UI简化DRAINING/VERIFYING不得跳过原S5库存对账与CLEARING；逐目标真实对象版本/fence及关闭证据，过期不证明写者停止，未知/合法受限留存独列，迟到对象重开清理保持屏障。独立原创与依赖撤权材料的派生正文分开，混合内容隔离复核，不能因删除恢复未见资格。只有写者闭合、库存完整、全部目标核实才称CLEARED；备份恢复先应用当前水位。真实保存期限和适用合规政策未冻结。
## 5. 事务及验收候选
沿原PRIV/03G及S5/21–22、P10共享考试头、P12资料权威；不新增平行授权系统。当前security head→membership guard→source/ACL→各后续域候选偏序，实际全局锁图未证明；不持数据库锁等待外部处理。普通必要控制、确认纠正/撤权、报价及平台安全扫描不因余额阻断；主动整理依既有计量。测试候选：跨主体/环境预过滤、上传未授权和新版本、选择模型不等外发、C/G/U发送未知、双开关/临时会话、过时Core事实、窗口不足、授权变更与出站/交付竞争、记忆删除与旧摘要/备份恢复、迟到目标及受限留存、考试全入口。必须保存实际读/发/拒绝/清理回执、版本、ACL/epoch、用户可见内容及账本。真实HTTP/MySQL/索引/外呼/清理/恢复均未执行。P11-04原144动作、工具审批及Agent。
