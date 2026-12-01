# 跨批整合：权威状态、索引世代与事务

## 1. 核对实际基线
- R2 AI `retrieval_chunks` 已有 owner_id/source_version_ref/chunk_no/content/checksum/visibility/index_state；原唯一键无法区分同一来源不同分块版本。保留表作为文本投影，候选迁移增加独立关联表；source_version_ref 采用不可变 chunk_set_id（26字符），不是源文件名。旧记录只读、不可自动升级为可信索引，03C新增写入走新路径，禁止双写两个权威库。
- 03B `parse_handoff_heads` 以 scope_hash 为唯一键，引用 revision_id、source_epoch、version、READY/BLOCKED。`parse_blocks` 具有 ordinal、locator、payload、review_state。只有经Core核验当前READY、源用途、source_epoch、parse revision和接受状态的块，才能申请生产索引。当前03B全部fixture未审核，隔离测试。03A的921概念候选不是教学正文，不向量化成正式知识。知识目录覆盖不受具体原文使用配置阻断。
- 03A `kg_source_snapshots`、`kg_rights_heads`、`kg_artifact_dependencies` 支持权威源检查及血缘；03G尚无完整私人资料版本和ACL epoch，因此生产私人检索阻断。02F-R1的调用许可及预算恢复缺口继续保留。
- Core持有分块集登记、源引用、索引构建任务、可服务世代和ACL/epoch；AI持有实际文本投影、证据映射、向量任务结果；Qdrant/本地向量文件只存派生向量及最小元数据。跨库标识非SQL外键，由签名manifest与受控回执核验。Core不得读取AI的任意私有表；AI不得写Core表。对象存储仅受控服务签发引用。

## 2. 身份与不可变范围
namespace = PUBLIC_SUBJECT / PRIVATE_OWNER / SANDBOX；PRIVATE_OWNER 的 owner_id必填，PUBLIC_SUBJECT owner_id为空且独立scope_key，SANDBOX独立环境与服务账号。R2 retrieval_chunks.visibility不得承担最终ACL判断。每个 chunk_set 固定 handoff id、handoff_version、parse revision、source_epoch、profile hash；每个point固定 chunk id、chunk set、generation、embedding profile fingerprint、scope partition。所有这些字段由服务签发，客户端不得任意声明。禁止公共/私人共享向量缓存或根据内容hash跨ACL复用。

## 3. 工作流
1. 收到 ParseRevisionReady 后，Core按事件id去重，读取当前权威头并登记chunk_set（DRAFT），冻结Block manifest、分块配置、owner scope。
2. AI领取Core签发任务；实际Token预算以固定tokenizer及编码模板计算。结构依赖、不可分原子单元超限、证据遗漏均记录issue；不得强制截断。AI提交 staged manifest（hash、数量、每块源定位与证据），Core验证来源、权限、fence、job版本、完整性和问题裁决。READY仅代表本阶段已验证，不代表教学事实已审核或正式发布。
3. Embedding profile 锁定模型权重/供应商revision、tokenizer、document/query模板、维度、归一化、dtype、距离。任何变化新fingerprint；旧向量不混入。每个build冻结目标chunk_set全集、版本及集合hash。批次幂等键=build_id+batch_no，输入hash冲突拒绝。外部Embedding走02C/02F专用许可（个人明确授权；公共生产平台预算），未知费用保留并禁止自动重放；首选本地。
4. AI upsert到非活动世代，验证点数、ID集合、维度、向量有限值、测试查询、评测报告和source epoch。Core核对冻结manifest与实际回执；未完成不得切换。提交权威head CAS + Outbox。Qdrant alias仅可做派生指针；服务请求选择Core发放的不可变generation，不相信alias最新值。
5. 查询取Core签发短期读取快照（principal、scope集合、active generation、源epoch及授权用途）；服务端生成Qdrant硬过滤，不接受客户端collection或owner；仅返回候选ID和分数。取文前Core批量验证真实源、handoff、活动头及ACL；组装上下文和外部模型发送前再次校验。权威不可达则fail closed，不从旧缓存绕过。已送出的字节无法保证撤回，限制线性化点及在途请求审计；不是跨库强原子事务。03D使用此读取门，03F实际引用前再校验。
6. 源撤回、个人删除或权限收紧：Core先权威阻断（epoch增加、头状态、Outbox），再异步删除点、文本投影、缓存、快照及对象引用，记录删除任务与失败。旧事件或旧worker不得恢复；失败不恢复服务。删除物理副本及备份保留窗口由03G细化。新世代重建和回滚均重验当前ACL/源，不允许恢复已撤回内容。回滚只指向验证通过且仍有效的历史generation。

## 4. 状态与并发
chunk_set DRAFT→BUILDING→REVIEW→READY；BLOCKED/FAILED/SUPERSEDED终止或新建版本。build QUEUED→RUNNING→VERIFYING→VERIFIED→ACTIVE/RETIRED；FAILED/BLOCKED/CANCELLED单独。job attempt 租约过期仅允许本地幂等工作重领；外呼未知不能自动重领。generation不可变，ACTIVE由Core头唯一指向；不是只靠state字符串。所有操作锁 Core：源/ACL权威→handoff→chunk_set→embedding profile（只读不可变）→namespace head→build→job/batch→outbox；不跨网络持锁，涉及旧02F账本须按其顺序独立授权，最终回执二次校验。不允许worker在索引commit前修改权威head。CAS失败保留孤儿世代待回收。

## 5. 生产门与缺口
- 不自动保证跨块条件、公式、图表、推导完整：需要显式原子依赖组、03B复合定位与学科审核。参考程序仅支持单块、短标题上下文、人工明确连续组；仅字符预算，真实tokenizer未接入。无法安全分割时报告而非丢弃。表格整块保留，复杂跨页和合并恢复待03B扩展。嵌套标题和多源父子树需正式实现。
- 参考程序是词法特征哈希+精确余弦，不是语义模型、HNSW或向量数据库，不据此声称检索准确率。真实神经Embedding、Qdrant、跨库一致性、MySQL/Redis、网络并发、权限撤回竞态与成本仍待测。
- 03D检索融合与rerank、03F证据核验、03G私人ACL和删除、03H正式质量基准、03I全量目录和03K教学生产仍未实施。候选索引/分块配置CRUD、作业人工裁决和审批动作需并入02F最终执行器；此批接口覆盖核心流程，不是完整生产接口。
