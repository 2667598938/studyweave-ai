# 03G R2 · 领域与接口详细设计（规范性研究基线）
日期2026-12-01；父提交 c8a84d17a0268cbb32ca0817a1468fe08623159d。输入：03G研究16/18/19/21、实际旧7表12操作、03C INTEGRATION及Core DDL、03F INTEGRATION、03G 08功能表。仅设计，不生成业务代码、不执行DDL，不宣称生产安全。本文与23/24为16的精化；冲突以本文明确决策为准，旧03G SQL/OpenAPI/参考代码均历史草案。下列实体名称是逻辑名，非最终迁移表名。

## 1. 权威模型及字段级合同
公共知识仍由03A的来源权利、artifact及知识版本权威发布。私人文档沿R2 documents身份与user_id；私人副本不经owner置空变公共。03C sw_index_namespaces、sw_index_heads、sw_index_builds、sw_index_build_sets、sw_chunk_sets原权威保留。每owner的private namespace采用唯一身份；多物理分片不增加业务权威。字段默认不可空，?为可空；ID采用现有ULID规则，UTC DATETIME(6)，hash为规范化字节的SHA256；下列字段是逻辑必需项而非已存在字段。
|逻辑实体|字段及键|责任、约束|
|---|---|---|
|UploadIntent|id, principal_id, kind NEW_DOC/REVISION/SESSION_ATTACHMENT, doc_id?, conversation_id?, expected_doc_version?, object_key, declared_size, byte_limit, expected_hash?, expires_at, state, request_key, payload_hash|Core；(principal_id,request_key)唯一；NEW_DOC无需documents；REVISION必须绑定本人现有doc；ATTACHMENT必须绑定真实会话；三类互斥|
|UploadInspection|intent_id, object_version, actual_size, actual_hash, detected_media_type, scan_verdict, scanner_fingerprint, receipt_hash, completed_at|同一intent仅允许一个最终被接受对象version；拒绝/过期对象进入隔离清理，不生成正式资料|
|DocumentHead|document_id, owner_id(由documents取得而非复制权威), active_revision_id?, version, acl_epoch, state EMPTY/ACTIVE/RESTRICTED/DELETING/DELETED|Core；文档身份不变；普通更新version+1不必改变acl_epoch；撤回/删除必须递增epoch；不能由客户端改owner|
|DocumentRevision|id, document_id, rev_no, original_object_ref, object_version, content_hash, actual_size, format, created_at, build_state, access_state|rev_no单文档唯一；BUILDING/READY是构建状态，ALLOWED/HISTORY_ONLY/RESTRICTED是访问状态；两者分离；已冻结原件不可变；普通升级旧版HISTORY_ONLY|
|RevisionBuildBinding|document_id, revision_id, parse_handoff_id, handoff_version, parse_revision_id, source_epoch, chunk_set_id, chunk_profile_id, chunk_manifest_hash, embedding_profile_id, binding_hash|复用03B/03C真实ID；同一revision可能有多个派生profile；激活指定一个完整绑定；不根据READY字符串猜测；build成员由sw_index_build_sets关联|
|PrivateMembershipGuard|namespace_id, membership_version, mutation_version|Core单一序列化入口；逻辑守卫记录（可复用既有权威行或新增一行，DDL审查后决定）；所有成员新增/激活/撤回/删除必须通过；不替代03C head|
|TemporaryAttachment|id, owner_id, conversation_id, object_ref, object_version, content_hash, parsed_ref?, expires_at, state, acl_epoch|独立临时身份，不创建documents、不进入PRIVATE_OWNER长期索引；MVP只支持受限原文/解析片段读取与短附件上下文；超限提示明确转长期；不自动长存|
|ReadGrant|id, principal_id, purpose, conversation_id?, task_ref?, exam_epoch, scope_hash, generation_set_hash?, source_manifest_ref, policy_version, expires_at|只保存服务端签发的短期授权引用；每成员绑定doc/rev/epoch或公共artifact/source epoch或附件/conversation/epoch；历史读取不要求活动索引，但仍需实时当前ACL及精确历史源许可|
|ExternalConsent|id, principal_id, receiver_id, model_revision, processor_purpose, permitted_source_manifest_hash, policy_version, max_budget_ref, expires_at, revoked_at?|必须与02B/02C/02D/02F批准和供应商资格同时成立；OCR、embedding、rerank与生成分用途；不能由同意记录推导供应商合规|
|DependencyLink|dependent_type, dependent_id, dependent_revision, source_type, source_id, source_revision, source_epoch, relation_kind, span_ref?, dependency_hash|复用03A公共artifact血缘，私人及学习资产可采用同语义投影；ORIGINAL_COPY/QUOTED_SPAN/DERIVED_CLAIM/SCORING_BASIS/INDEPENDENT_USER_WORK；最后一种仅标记保留决定，不得制造虚假源依赖；来源未知阻断待审|
|DeleteCase|id, subject_ref, principal_id, scope, barrier_epoch, accepted_at, inventory_revision, inventory_hash, phase, retention_policy_ref?, version|请求幂等；文档、会话或账户范围各有权威屏障；范围冻结；完成判断见23|
|CleanupTarget|id, case_id, identity_hash, store_kind, opaque_store_identity, version_or_generation, writer_fence, state, evidence_ref?, receipt_hash?, retention_until?|具体对象版本/向量点集合/备份集/缓存键；唯一(case_id,identity_hash)；包含派生临时副本；类别只是汇总；实际库存补记追加新版本清单|
|ExportJob / ExportMember|job_id, owner_id, manifest_hash, expires_at, state, object_ref?；成员(source_type,id,revision,epoch,purpose)|成员主键含revision；显式选择多历史版本才纳入；生成前、签发前、开始下载前重验；默认不含平台无权导出的公共全文|
|DownloadGrant|id, export_id, principal_id, manifest_hash, expires_at, consumed_at?, grant_hash|一次性授权为应用层交易；短期不等于单次，也不等于立即可撤销；受控下载代理不直接发可绕过Core的长期对象URL|
备注：用户标签、原文件名作为个人元数据，不参与对象路径或权限；索引检索日志默认仅脱敏ID/耗时，不保存正文。公共/私人或不同owner之间不共用可反推出内容存在的去重结果、缓存键、模型上下文。

## 2. 完整读用途与拒绝语义
CURRENT_TEACHING：必须当前活动版本及授权世代；HISTORICAL_VIEW：用户明确阅读具体历史版本，只允许本人或公共历史权利仍有效者，禁止将其送入新教学上下文；SESSION_CONTEXT：仅当前会话有效附件，禁止跨会话和持久化索引；EXPORT：冻结成员逐项检查导出权；EXTERNAL_PROCESSING：必须独立授权和接收方资格；PRIVACY_ACTION：本人删除/隐私请求独立于学习考试门，不返回资料正文。03F PUBLISH仍是答案发布，不是公共资料发布。
所有学习辅助用途检查真实考试状态；UNKNOWN拒绝。拒绝时不返回非本人ID、数量、文件名、评分或内容。前端可显示本人的已知撤回记录，但不暴露其他用户。普通升级允许历史展示，历史正文能否显示仍取决于当前权限、历史权利和撤回状态；不能沿用旧快照。
旧03G allow仅ACTIVE且固定READ/SEND等枚举，不覆盖新用途；历史参考测试不代表新设计已验证。

## 3. 资源型API设计（不冻结OpenAPI文件）
所有写请求使用Idempotency-Key、规范化payloadHash；同键同负载返回原资源，异负载409。客户端提供的scope、owner、exam、epoch、price等不是权威。分页用不可篡改cursor绑定principal和过滤器，结果仍实时授权。所有internal入口需mTLS+workload角色+任务绑定。
|操作与方法|输入核心|响应与异常|
|---|---|---|
|POST /v3/kb/upload-intents|kind, filename, size, mime, docId?/conversationId?, expectedVersion?|intentId, uploadGrant, expiresAt, state；413超限、409冲突|
|POST /v3/kb/upload-intents/{id}/complete|objectReceiptRef, claimedHash?|202检查任务；最终用实际字节与scan receipt，重复不创建第二doc|
|GET /v3/kb/documents|cursor, subject, status, query|本人DocSummary[], nextCursor；列表不返回原件URL|
|PATCH /v3/kb/documents/{id}/metadata|tags, subject, expectedVersion|新metadata版本；不更改ACL|
|GET /v3/kb/documents/{id}/revisions|cursor|可访问RevisionSummary[]、currentRevisionId|
|POST /v3/kb/documents/{id}/revision-comparisons|left/right revision|有权限才返回差异/未知片段；不是生成事实证明|
|POST /v3/kb/documents/{id}/activation-requests|revisionId, expectedDocVersion, expectedHeadVersion|202候选激活；Core验证完整manifest后提交，409需重新构建|
|POST /v3/kb/attachments/{id}/promotion-requests|confirmation, expectedAttachmentEpoch|202新持久身份；明确额外存储/解析；附件独立到期|
|DELETE /v3/kb/attachments/{id}|expectedVersion|202撤回与清理引用；不自动删除已独立创建的持久身份|
|POST /v3/kb/read-grants|purpose, selectedSources, conversationId?, taskRef?|grantRef, expiry, resolvedOwnSources；超范围拒绝，不静默扩大|
|POST /internal/v3/kb/authorize-batch|grantRef, requestedRefs, expectedPurpose|授权子集或拒绝（按任务政策）；不能用客户端传入allowlist作为事实|
|POST /v3/kb/external-consents|proposalRef, acceptance|consentRef或接收方未获资格；proposal冻结用途/来源/预算|
|DELETE /v3/kb/external-consents/{id}|expectedVersion|限制性撤回；已发送不能追回|
|GET /v3/kb/documents/{id}/deletion-preview|requestedScope|previewRef, manifestHash, impactGroups, expiresAt, docVersion|
|POST /v3/kb/documents/{id}/deletions|previewRef, manifestHash, expectedVersion, selectedIndependentAssets?|202删除case；清单变化409重新预览|
|GET /v3/kb/deletions/{id}|—|phase, ownImpact, targetStatusGroups, retentionInfo；未知不伪造百分比|
|POST /internal/v3/kb/deletions/{id}/receipts|targetRef, barrierEpoch, attempt, writerFence, evidenceRef, resultHash|同回执幂等；不同冲突隔离；不接受客户端自报CLEARED|
|POST /v3/kb/exports|selectedMembers, format, purpose|202 exportJob；含多个revision必须显式选择|
|GET /v3/kb/exports/{id}|—|state, expiresAt, memberSummary|
|POST /v3/kb/exports/{id}/download-grants|requestKey|受控短期grant；未授权、过期、撤回不签发|
|GET /v3/kb/downloads/{grantId}|—|代理流，先原子核销grant并复查权限；Range续传需新grant或明确会话协议|
|GET /v3/kb/public-catalog|subject, scopeRef, cursor|复用03A已发布artifact；候选目录显式标记，不返回未经核验正文|
|GET /owner/v3/kb/health|filters, cursor|仅任务聚合/脱敏事件；不提供私人内容读取API|
23个操作为R2设计清单，非已实现接口，也不是对旧12项机械累加。03F citation读取继续使用既有入口，只改内部授权用途。公库纠错复用03A/03F；恢复审批复用02F。HTTP错误结构 code,traceId,可公开message,retryable；本人可见冲突才返回版本，其他越权统一隐藏存在性。前端不得将202解释为已完成。

## 4. 工程验收与开发者约束
先实现权限权威与只读视图，再接上传和版本激活、检索、删除与导出，最后外发（资格未确认默认禁用）。每条接口验收至少包含正常、越权、陈旧版本、幂等、超时及隐私不泄露。历史DDL不应直接执行；最终迁移需整体对照R2/03A/03B/03C/03F表定义、外键和锁序。数据字典及API是设计阶段成果，不要求真实MySQL才能评审通过。
