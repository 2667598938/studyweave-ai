# P9-02 · 学科资产、导入、检索、发布工程候选
2026-12-04；非冻结合同、非运行验收。原52交接项逐行保留在P9-02-LEARN-HANDOFF-TRACE.csv，提交c0634162fd1568b535c959965ddf2990439af0cc，blob bf793fc1bca133b4efed5db5499ba919804c7606（15+12+12+13，均NOT_RUN）。
源：KNOWLEDGE-ASSET-OFFLINE-R1.md 1785672f688fbf98fae50fab4f88c3d05a64d48b；quality-gates.csv 9d6d77ff584bca89f960ecf0680ae0bfe875a5eb；R2 core_schema.sql 687ca265346686f236d31178a50ef6cffc52dbb2；03A core_additive.sql 03a00131f7c4d856d7a7db0f2e136a4835ff1c05；03C core_additive.sql 16413bd590afbb0f8211174bfc34069ea5d6f083、ai_additive.sql 3b35182ef67d70797d5415c10b17b20fd50a6754；S7/01、06、08、09按P8原锁。03B/03E/03F详细字段尚待全局整合，禁止仅凭表名认定冻结。
## 1. 物理权威与生命周期
|原实体|保留权威/约束|差异及阻断|
|---|---|---|
|knowledge_points（stable_code唯一、discipline、current_version_id）|稳定规范概念ID；关联十工作区及独立考试范围，不复制同义概念|单discipline不能完整表达数一/数二共享概念与408子学科，按映射扩展；原ID不改|
|knowledge_versions（knowledge_id,revision唯一；blocks JSON、content_hash、review_status、published_at）|不可变内容版本，块、公式、条件、引用与派生物绑定hash|published_at不等当前可访问；旧状态不能替代独立审核和当前权利|
|knowledge_sources（version,source,claim_key,locator唯一）|具体主张及定位；source_registry仍原快照引用|03A kg_source_snapshots.source_id唯一桥接原source_registry；不得新增无主快照或另一权利头|
|syllabus_mappings（subject,exam_year,institution,exam_code,knowledge唯一）|旧范围投影|03A kg_syllabus_releases以scope_hash,revision唯一、release_items以release,knowledge唯一，含program_scope；当前发布头唯一，旧映射不得双写为第二真相；未核的招生/初试年不能自动转换|
|kg_source_items/rights_revisions/rights_permissions/rights_heads|source identity_hash唯一；每source一权利头；用途ALLOW/DENY/UNKNOWN及epoch|FETCH/STORE/PARSE/INDEX/DISPLAY/QUOTE/DERIVE/EXTERNAL_AI/TRAIN/EXPORT/OFFLINE/PUBLISH逐项授权；UNKNOWN拒绝实际处理|
|kg_ingest_jobs/attempts/snapshots|领取fence、attempt历史；snapshot source_item+sha256唯一；READY需要scan PASS、review_change_id及reviewed_epoch|包级导入缺口不能通过直接发布旧知识版本绕过；旧worker不能凭lease过期推断无副作用|
|kg_artifact_manifests/dependencies|artifact_ref/hash、manifest_hash、review_id、snapshot/claim/purpose/locator、reviewed_epoch|本地文件清单不自动等同已审manifest；所有依赖用途核验|
|knowledge_edges|from,to,type唯一及源引用|旧边无范围/版本，03E图谱候选需兼容；先修无未经解释循环、相关关系可循环|
|sw_chunk_profiles/sets|profile版本、parse_revision/handoff_version、source_epoch、scope_hash、owner_id、namespace_kind|READY要求完整输出manifest/object、chunk_count/issue_count、issue=0；不能用token切片替代知识点|
|sw_chunk_bindings/spans/issues（AI库）|原retrieval_chunks引用，chunk_hash、context_hash、parent、parse block外部引用、码点范围、角色|不能把跨库注释引用当真实FK；Core权威版本核验与manifest回执，索引派生可删除重建|
|sw_embedding_profiles/index_namespaces/builds/heads|profile fingerprint、dimension/metric/tokenizer；namespace权限epoch；generation唯一；VERIFIED/ACTIVE必须point count及hash对账；每namespace一个头|PRIVATE_OWNER必须owner，PUBLIC_SUBJECT/SANDBOX不得混入个人数据；验证报告sandbox_only不得冒充正式发布|
|sw_index_jobs/validation_reports/cleanup_tasks|job_key/fence/回执；目标epoch及store_kind；ACKED必须receipt_hash|撤权后先拒新读、再清理向量/文本/cache/object/backup，不以任务ACK代替真正删除证明|
## 2. 本地包的候选验收顺序（不预设最终接口）
1. 本地章节包只读：manifest/逐文件SHA256、schema版本、scope/knowledge版本、source locator与用途、块/公式/图/媒体/实验/题目/质量证据及依赖。原料与分发产物分离；不接真实未授权原件。
2. O05受控暂存：认证及权限→大小/压缩层数/资源限额→拒绝绝对路径、穿越、符号链接、任意脚本或外部网络→字节摘要→内容扫描→结构检查；暂存不可公开访问。具体限额原治理与容量测试后冻结。
3. 差异预览：新增/更新/无变化/冲突/撤回候选；版本相同hash不同不得覆盖。按本地包身份/内容hash及原operation查询去重。同一语义不同包须检查知识稳定ID及关联；不以hash相同证明正确性。缺依赖阻受影响资源。
4. O05/O06/O07/O14/O15分别审来源/题/场景/索引/验证；O02按原高风险独审门。普通Owner无权直接跳过审核；报告真实缺口。正式发布复用原owner change、manifest与版本头，不另造发布写权。实际生效需服务端回读；不允许因审批完成自动标可读。
5. 检索：限定当前scope、当前可用版本、当前主体/用途/namespace；先权威过滤，再候选召回及有权限的父块/条件扩展，交付前重验。分片保留定义/条件/公式/代码/题干关联；不得把隐藏题解索引入普通搜索。未核来源不算覆盖。空结果与缺失区分。主动AI使用再按D14授权及结算；普通读/查询免费。
6. 撤回：先变更当前权威头/epoch阻新读、运行与发布，outbox通知下游失效；旧缓存/索引/离线包/AI草稿重验当前资格，按合法权利清理；旧学习锚点保留合法事实，不复活正文。知识/索引头不同事务以可信回执与重试收敛，不跨库持锁。
## 3. 旧API和命令边界
原R2 GET /knowledge/public、/knowledge/search、/knowledge/{knowledge_id}、/knowledge/{knowledge_id}/graph；POST /admin/knowledge/versions、/admin/knowledge/{knowledge_id}/publish。03A已登记source、rights revisions、effective rights、fetch policies、ingest create/claim/commit、snapshot scan/review、manifest register/check、rights check、syllabus draft/diff/publish/read、source suspend/impact/cleanup。03C已登记chunk-set create/read/issues；不能新建另一同义检索/发布执行器。先对账既有完整OpenAPI后才能冻结路径/字段，所有候选逻辑名不是已注册接口。旧publish须经当前3A权利、manifest、独审和版本CAS；旧search不能返回未授权块或未发布来源；未知原提交查回执，不直接重发。具体 HTTP 响应、兼容契约、ACL、错误及幂等码待全局S7合并。
旧事件knowledge.published/withdrawn有integer aggregate_version；03A/03C新封装需注册原producer、版本转换及consumer，不凭名称推定一致。发布与head/outbox同事务；撤权epoch与拒绝新读线性化；下游index consumer去重、拒旧及缺口读取权威。全局锁图未冻结；同scope/source按固定顺序锁，独立事务的索引generation使用CAS，不持Core锁等待外部嵌入。
## 4. 原G0–G11质量门逐条执行候选
G0：切换年度/院校/代码，缺官方原件显示待核、不给全科覆盖率；证据原文定位及范围头。G1：相同概念跨数一/数二和408综合标签映射不重复；证据稳定ID/独立范围及目标。G2：人为引入冲突定义/遗漏条件，阻发布；证据独审/引用。G3：算法/公式用独立判据、单位和反例，失败/未知隔离；证据fixture版本、输出与差异。G4：UTF8、TeX反斜杠、数学符号/矩阵/上下标、复制及导出往返；实际浏览器渲染+语义校对，不能用序列化通过替代显示。G5：孤立节点、反向边、必需先修环与合法相关环；证据版本化边及校验。G6：固定播放明确非计算；真正计算结果与视觉/文本同trace；证据输入hash、run_ref、逐帧语义及实际浏览器。G7：已曝光题/未审rubric/公开答案与独立题隔离；证据源题族、曝光及考试锁。G8：重复导入、异hash冲突、缺依赖、路径穿越、取消后迟到worker；证据暂存对象、fence及无公开可读。G9：批准未生效、撤回与旧缓存/回滚竞争；证据当前head/epoch/outbox及读回。G10：不同用途和主体隔离、拒绝外发不影响合法手工；证据当前权利/权限与真实无泄漏。G11：普通免费、主动AI实际计量及证据不由观看产生；证据账本、原答及独立评分。
原质量门CSV全部NOT_RUN；离线专题正文另有G0–G8摘要口径，不把两组编号混用。本表按独立CSV G0–G11追踪。真实MySQL/HTTP、解析/嵌入/ACL、权限与隐私故障注入、独审及教学质量未运行，S7-B01–10原门保持。
