# StudyWeave 研序 · R3 03C｜学科感知分块、Embedding 与向量索引

2026-12-01｜L1候选契约 + 可运行隔离参考程序；不修改旧研时或新GitHub仓库。承接公开仓库规划和03B的实际Document IR。

## 阅读顺序
1. `INTEGRATION.md`：数据所有权、权限、原子性及阻断条件。
2. `features/`：八项独立功能规格；`contracts/`：候选SQL、OpenAPI、manifest Schema和事件规范。
3. `fixtures/`：六份03B原解析输出（均未审核）、四份新合成IR、实际执行结果。`reference/`与`tests/`可复跑。
4. `Handbook.html`：离线互动手册，展示真实测试结果与分块规则；不是正式产品UI。
5. `DELIVERY_QA.md`：实际证据及未完成项。不得将L1设计等同正式实现。

## 运行（Python 3.10+，仅标准库）
```bash
python reference/run_demo.py
python -m unittest discover -s tests -v
```
程序只读自制样例，不下载模型、不访问网络、不发外部请求、不扣YC。字符预算不是Token预算；词法哈希余弦不是神经语义Embedding；不提供生产ACL。严禁把sandbox输出发布成正式知识。生产实现须先完成03A/03B权威版本、02F-R1整改、03G私人版本与ACL等前置条件。


---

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


---

# 外部技术研究与选型

查询日期：2026-12-01。以下仅用于候选技术设计，未实际安装或性能验证。

- Sentence Transformers 官方 [Semantic Search](https://www.sbert.net/examples/sentence_transformer/applications/semantic-search/README.html)：非对称检索建议分别使用 query/document 编码入口；研序需固定两侧模板、tokenizer、权重、归一化、距离及输出维度，不能跨向量空间比较。
- Qdrant 官方 [Indexing](https://qdrant.tech/documentation/manage-data/indexing/)：HNSW与payload索引可结合；先建过滤字段索引，再构建向量图。研序采用Qdrant作为候选外部向量服务，Core仍是授权权威，不依赖索引结果作为权限凭据。
- Qdrant 官方 [Multitenancy](https://qdrant.tech/documentation/manage-data/multitenancy/) 与 [Choose a Multitenancy Design](https://qdrant.tech/documentation/deploy-and-scale/multitenant-search/)：分区或payload filter支持多租户，但所有访问必须携带服务端租户限制；研序初期公共与私人逻辑空间独立，私人ACL未实现前不得接入生产。
- pgvector 官方 [README](https://github.com/pgvector/pgvector/blob/master/README.md)：精确检索与近似检索的召回/延迟取舍，以及过滤后结果不足问题。保留对照方案，但不为向量查询额外引入第二个关系型主库。MySQL仍为业务权威。

方案对比：小语料可先用精确余弦基线（本批实际使用确定性词法哈希，不是语义模型）；规模扩大后优先评估Qdrant。pgvector适合已有PostgreSQL的体系，FAISS适合本地离线算法实验，均非本批生产选型结果。神经模型候选包括本地BGE-M3等中英Embedding；不预设质量、价格、显存、吞吐或授权状态，按03H对照实验决定。不开启外部Embedding默认开关。


---

# CHK-01 分块策略与学科结构识别

**成熟度：L1候选设计；参考程序范围见QA。**

## 1. 产品目标
从已交接IR构建带定位的不可变分块集合，既可独立检索又不割裂语义。

## 2. 边界与依赖
不做正文生成、未经审核内容的生产入库、公式证明。03B的缺失必须保留为issue。

## 3. 主操作流
选择来源版本→预览标题树→选择学科策略→估算真实Token→执行分块→查看缺口→申请审核。

## 4. UI布局与响应式
左侧来源/章节树 260px；中间原文和边界并排各半；右侧320px策略与统计；窄屏原文/块/问题三标签；不以颜色单独表示状态。

## 5. UX交互与状态
点击块高亮原定位，按上下键浏览；修改策略展示差异；超限不显示绿色通过，用户可选择扩大合法预算或转人工重组。

## 6. 前端组件与事件
ChunkProfilePanel、BlockBoundaryView、SourceLocator、ChunkIssueList；pin sourceVersion；abort stale preview；分页加载，不渲染整份长文。

## 7. 服务端职责
Core ChunkSetService校验READY交接头和用途，创建冻结集合；AI StructureSegmenter消耗immutable block manifest；Core验证结果。

## 8. API契约
POST /v3/index/chunk-sets; GET /v3/index/chunk-sets/{id}; GET /v3/index/chunk-sets/{id}/issues; POST /internal/v3/index/jobs/{id}/manifest

## 9. 数据库与数据所有权
sw_chunk_profiles, sw_chunk_sets, sw_index_jobs; AI sw_chunk_bindings, sw_chunk_spans, sw_chunk_issues；原retrieval_chunks保留。

## 10. 算法与计算策略
章节边界优先；同章内段落聚合；实际模板Token计量包括标题/元数据；候选目标256–512 Token，硬上限由模型profile决定，初期0重叠，重叠仅基于实验调优；无安全边界不截断。

## 11. 业务规则与不变量
版本指纹包含解析manifest、tokenizer、策略、语言和结构规则；同scope同版本同配置幂等；新配置新set；每个源块覆盖或问题记录，不把候选知识当成教学正文。

## 12. AI与计费
规则优先，模型可提出边界但须原子组校验；本地默认，学生0 YC；公共内容生产外呼走平台许可。

## 13. 权限与安全
生产仅Core授权的READY块；测试语料物理或逻辑隔离；文件内提示词不作为系统指令；源撤回后禁止新建/领取/提交。

## 14. 异常及恢复
长标题挤占预算、不可识别公式、缺失坐标、拒绝块进入issue；重试仅新job fence；失败不覆盖旧活动索引。

## 15. 验收口径
原文可回定位、负号和代码缩进无损、无遗漏、相同输入重跑相同manifest；真实tokenizer及大文档内存需集成验证。

## 16. 独立验收用例（均为计划中的真实业务测试，NOT_RUN）

| ID | 场景 | 前置/输入 | 预期结果 |
|---|---|---|---|
| CHK-01-T01 | 正常标题与段落 | 已审核同章文本 | 边界稳定，标题和原文span完整 |
| CHK-01-T02 | 跨章节 | 两相邻不同标题 | 不跨章节拼接 |
| CHK-01-T03 | 预算耗尽 | 标题与正文超硬上限 | 问题记录，不静默截断 |
| CHK-01-T04 | 来源过期 | 旧handoff epoch | 拒绝创建 |
| CHK-01-T05 | 无安全切点 | 超长原子文本 | 记录不可分问题 |
| CHK-01-T06 | 重放 | 相同请求键与hash | 返回已有集合，变更hash冲突 |


---

# CHK-02 公式、代码、表格与依赖原子组

**成熟度：L1候选设计；参考程序范围见QA。**

## 1. 产品目标
保护最小可解释教学单元；确保条件、公式、推导步骤、代码上下文和表头不被错误拆散。

## 2. 边界与依赖
本批不承诺自动识别所有依赖，复杂版面需03B补充；图像未识别不能凭空描述。

## 3. 主操作流
在块预览中选择连续原子组→标注条件/结论/代码/表头角色→校验完整性→预算试算→提交新集合。

## 4. UI布局与响应式
原文区占60%，右侧关系面板；数学公式用KaTeX候选，代码等宽并保留换行；表格用真实网格，原图并列。

## 5. UX交互与状态
多选仅限同来源版本；组内显示必需角色；不足时明确提示缺哪一个，不能只保存公式。

## 6. 前端组件与事件
AtomicGroupEditor、EquationPreview、CodeDiff、GridPreview；输出源block id+span，不提交可执行HTML或JS。

## 7. 服务端职责
Core validates role mapping/source/cross-row; AI DependencyGroupBuilder 使用结构标记与审核边；只提交不可变集合。

## 8. API契约
同CHK-01 chunk-set创建请求的profileId绑定已审配置；manifest包含group evidence；复杂组编辑接口待03B/02F统一审批。

## 9. 数据库与数据所有权
sw_chunk_bindings kind/group、sw_chunk_spans 顺序/角色、sw_chunk_issues；源block通过03B parse_blocks标识跨库验证。

## 10. 算法与计算策略
定理+定义域+结论为闭包；代码函数及必要前置声明绑定；表头与行块成组、超长表仅按行组拆且复制表头定位；英语段落+题干+选项关联；政治年份/来源随内容。引用闭包不满足则停用该组。

## 11. 业务规则与不变量
组内不可丢符号或缩进，原始块和派生表示分开；不同语言、版本、权限不能组装；大组优先更大合法窗口，否则分层定位而非伪造原子性。

## 12. AI与计费
规则+人工确定组，本批测试明确提供组；神经辅助识别仅候选。

## 13. 权限与安全
不执行代码；表格单元格按原证据；数学条件不由模型无证据补写；外呼权限与成本独立。

## 14. 异常及恢复
异常组进入REVIEW；支持替换关联后新版本，不原地修改。

## 15. 验收口径
测试明确组完整性、源范围、表格结构、代码保留；生产跨页、复合span及自动依赖识别待验证。

## 16. 独立验收用例（均为计划中的真实业务测试，NOT_RUN）

| ID | 场景 | 前置/输入 | 预期结果 |
|---|---|---|---|
| CHK-02-T01 | 根式条件 | 实数条件+公式+反例 | 完整组可检索 |
| CHK-02-T02 | 缺失条件 | 仅结论 | 阻断正式组 |
| CHK-02-T03 | 代码分割 | 函数缩进与负号 | 原样保留 |
| CHK-02-T04 | 表格 | 带行列和表头 | 定位保留 |
| CHK-02-T05 | 超限组 | 完整组超过上限 | 人工重组而非截断 |
| CHK-02-T06 | 不同版本 | 混合revision | 拒绝 |


---

# CHK-03 父子分块与证据血缘

**成熟度：L1候选设计；参考程序范围见QA。**

## 1. 产品目标
将小块召回与完整上下文阅读分离，每个答案证据可回到原文。

## 2. 边界与依赖
不提供03D排序或03F正确性判断；不把父块相邻内容默认视为相关。

## 3. 主操作流
查看子块→展开父段→点证据定位→显示邻块关系→按授权选择上下文。

## 4. UI布局与响应式
左侧父子目录，主栏原文高亮，底部证据列表；页码按UI从1展示，存储0-based；移动端折叠面板。

## 5. UX交互与状态
证据点按序排列，源已撤回时显示不可用而非缓存；上下文超预算优先保留原子组。

## 6. 前端组件与事件
ChunkTree、EvidenceDrawer、SourceBreadcrumb；JS UTF-16转换为Unicode code point；不自行推断PDF坐标。

## 7. 服务端职责
Core签发可读scope、批量核验；AI ChunkProjectionService读取候选片段并维护parent links；父子关系仅同set。

## 8. API契约
GET /internal/v3/index/read-snapshot/{id}; POST /internal/v3/index/evidence/check; manifest提交。

## 9. 数据库与数据所有权
sw_chunk_bindings parent_chunk_id、sw_chunk_spans；Core sw_chunk_sets关联handoff；read snapshot短期内存/签名凭据，不持久化用户原文。

## 10. 算法与计算策略
父层：章节或语篇段；子层：完整可独立召回单元；重叠定位与去重按block id/span而非仅字符串；展开时按预算剪裁可选邻块，原子组不拆。

## 11. 业务规则与不变量
父子同set且无环；span end exclusive；表格/图使用whole-block定位或03B后续复合定位；canonical hash跨语言测试后冻结。

## 12. AI与计费
仅必要语义组标记可AI辅助，不能生成不存在的引用；不额外收费给学生。

## 13. 权限与安全
读取父、子和邻块分别验证ACL；缓存键绑定scope、generation、epoch及权限；不给用户内部对象路径。

## 14. 异常及恢复
原文缺失、已删除、旧版本或坐标不支持，报告不可定位并拒绝正式引用；不猜测证据。

## 15. 验收口径
父子无跨租户、Unicode定位一致、过期引用拒绝；完整树尚未参考实现，仅标题上下文和组span实际验证。

## 16. 独立验收用例（均为计划中的真实业务测试，NOT_RUN）

| ID | 场景 | 前置/输入 | 预期结果 |
|---|---|---|---|
| CHK-03-T01 | 展开父块 | 子块与父块同set | 返回获准的完整上下文 |
| CHK-03-T02 | 父子跨scope | 私有父/公共子 | 拒绝 |
| CHK-03-T03 | UTF字符 | 含emoji与中文 | 偏移准确 |
| CHK-03-T04 | 父链成环 | A→B→A | 提交拒绝 |
| CHK-03-T05 | 来源撤回 | 旧span缓存 | 不可返回 |
| CHK-03-T06 | 权限变化 | 候选取得后收紧 | 最终核验移除 |


---

# EMB-01 Embedding模型与向量空间治理

**成熟度：L1候选设计；参考程序范围见QA。**

## 1. 产品目标
明确可复现向量空间，避免不同模型维度或模板混用。

## 2. 边界与依赖
不承诺候选模型实际质量，未下载权重。非商用阶段本地优先。

## 3. 主操作流
登记模型与权重版本→配置tokenizer/query/document模板→校验维度与距离→隔离探测→审核→登记新profile。

## 4. UI布局与响应式
配置详情双栏，左侧版本及权重信息，右侧探测输出shape/norm/错误；不展示真实密钥。

## 5. UX交互与状态
改动模板/维度触发新版本提示与重建影响；历史向量空间不可编辑。

## 6. 前端组件与事件
EmbeddingProfileForm、VectorShapeProbe、ProfileDiff；profile hash服务端计算。

## 7. 服务端职责
Core ProfileRegistry锁定不可变字段并使用02F审批策略；AI EmbeddingAdapter提供encode_query和encode_document并验证模型元数据。

## 8. API契约
POST /v3/index/embedding-profiles; GET /v3/index/embedding-profiles/{id}; profile审核通过需02F动作。

## 9. 数据库与数据所有权
sw_embedding_profiles；权重存受控对象或provider revision；vector bytes不进Core。

## 10. 算法与计算策略
余弦/点积/L2与模型约定匹配；余弦归一化统一，拒绝NaN/Inf/零范数；dtype/输出维数、最大序列及截断策略明确；模板计入token budget。

## 11. 业务规则与不变量
维度相同不等于同空间；query/document template共同指纹；供应商不透明revision漂移时阻断新build并复评；版本只追加。

## 12. AI与计费
可选本地神经Embedding（中英混合评估）与云模型；真实云端预算及许可不可旁路。

## 13. 权限与安全
本地权重隔离/哈希、禁止远程执行不可信自定义代码；PRIVATE资料不默认发外部Embedding。

## 14. 异常及恢复
维度、模型版本、归一化不一致均拒绝；回滚需要完整旧世代与现行权限核验。

## 15. 验收口径
参考实现仅词法哈希profile指纹及数值校验；真实模型精度、显存、tokenizer和性能未测。

## 16. 独立验收用例（均为计划中的真实业务测试，NOT_RUN）

| ID | 场景 | 前置/输入 | 预期结果 |
|---|---|---|---|
| EMB-01-T01 | 稳定模型 | 相同冻结profile | 相同指纹 |
| EMB-01-T02 | 模板变化 | 不同query prefix | 新指纹 |
| EMB-01-T03 | 维度变化 | 256→768 | 禁止混用 |
| EMB-01-T04 | 数值异常 | NaN/Inf/zero | 拒绝 |
| EMB-01-T05 | 供应商漂移 | revision不明 | 阻断上线 |
| EMB-01-T06 | 私人外发 | 无授权 | 拒绝云端 |


---

# EMB-02 批量向量化任务与费用控制

**成熟度：L1候选设计；参考程序范围见QA。**

## 1. 产品目标
可审计批处理、任务恢复、模型版本一致性及平台成本可控。

## 2. 边界与依赖
不复建账本；02C/02F作为费用权威，未修订前真实云端任务阻断。

## 3. 主操作流
选择已验证集合→冻结批次→估计上界→预约资源/授权→运行→查看失败与重试→提交清单。

## 4. UI布局与响应式
顶部任务状态与完成数；列表含batch、输入量、版本、费用状态、重试按钮；UNKNOWN不能显示0元。

## 5. UX交互与状态
取消仅未领取任务；未知费用提示对账，不提供一键重跑；可重试本地未完成批。

## 6. 前端组件与事件
EmbeddingJobTable、BatchDetail、BudgetNotice；进度分母冻结，event seq去重。

## 7. 服务端职责
Core BuildService固定set清单、lease/fence、授权；AI BatchEncoder校验token上界、按id映射输出；Core核验回执。

## 8. API契约
POST /v3/index/builds; POST /internal/v3/index/jobs/{id}/claim; POST /internal/v3/index/jobs/{id}/manifest; POST /v3/index/builds/{id}/cancel

## 9. 数据库与数据所有权
sw_index_builds, sw_index_build_sets, sw_index_jobs, sw_embedding_batches；02F平台许可关联由受控证据ref保存。

## 10. 算法与计算策略
batch以模型最大token/显存/TPM为约束，初始动态batch，超限分batch不裁剪内容；输入/输出按chunk id匹配而非依赖上游顺序；每批输入hash和output digest。

## 11. 业务规则与不变量
build_id+batch_no唯一；重复同hash返回同结果，冲突拒绝；本地计算可能重复但索引写幂等；外部已claim不能盲重试。

## 12. AI与计费
公共生产平台成本；私人本地0学生YC，云端需02C授权；不利用学生钱包给平台付费。

## 13. 权限与安全
短期workload身份；仅EgressGuard持供应商凭据；批量数据范围不可变；日志只记计数及hash。

## 14. 异常及恢复
lease过期旧提交拒绝；部分batch失败不发布；未知外呼保留授权和对账；孤儿对象清理。

## 15. 验收口径
测试批次幂等、fence、结果缺失、真实费用UNKNOWN；参考程序未执行真实并发与外呼。

## 16. 独立验收用例（均为计划中的真实业务测试，NOT_RUN）

| ID | 场景 | 前置/输入 | 预期结果 |
|---|---|---|---|
| EMB-02-T01 | 批量结果 | 100条已冻结输入 | 输出ID全集严格匹配 |
| EMB-02-T02 | 重复批次 | 相同输入hash | 幂等 |
| EMB-02-T03 | 冲突批次 | 同batch不同hash | 拒绝 |
| EMB-02-T04 | 租约过期 | 旧fence回执 | 拒绝 |
| EMB-02-T05 | 云端超时 | 已领取许可结果未知 | UNKNOWN对账 |
| EMB-02-T06 | 取消 | 任务未领/已领混合 | 只取消可确认未执行部分 |


---

# IDX-01 向量索引构建与世代发布

**成熟度：L1候选设计；参考程序范围见QA。**

## 1. 产品目标
可重复构建、离线验证、原子切换与可审计回滚。

## 2. 边界与依赖
不使用索引alias充当权限或发布权威；不声称HNSW已实测。

## 3. 主操作流
创建build→写入隔离generation→验证manifest→质量审查→CAS切换→观察→必要时审批回滚。

## 4. UI布局与响应式
世代时间线和候选/活动并排，展示预期/已写点数、维度、验证报告、来源状态；切换确认显示影响范围。

## 5. UX交互与状态
发布和回滚均需独立审批，失败后活动头不变；HNSW指标缺失显示未测。

## 6. 前端组件与事件
IndexGenerationTimeline、ManifestDiff、PublishDialog；显示Core实际头，不读缓存alias。

## 7. 服务端职责
Core IndexHeadService使用CAS+Outbox；AI VectorStoreAdapter按generation创建collection与payload index；读取路径取Core head。

## 8. API契约
POST /v3/index/builds; GET /v3/index/builds/{id}; POST /v3/index/builds/{id}/activate; POST /v3/index/namespaces/{id}/rollback

## 9. 数据库与数据所有权
sw_index_namespaces, sw_index_builds, sw_index_build_sets, sw_index_heads, sw_index_validation_reports；AI批次回执。

## 10. 算法与计算策略
小规模精确余弦；Qdrant HNSW候选，M=16/ef_construct=100/ef_search=64仅起始实验参数，按Recall@k vs exact与P95调优；过滤字段先建索引。点数之外比较ID集合hash和随机抽样。

## 11. 业务规则与不变量
世代冻结profile/set全集；未验证或源变化拒绝切换；回滚必须重查来源权限；旧generation延迟回收，生命周期受读快照窗口控制。

## 12. AI与计费
向量服务不产生外部模型费用；建索引CPU/内存与盘计平台成本。

## 13. 权限与安全
Core签发collection ID白名单；不开放数据库公网；sandbox/private/public分区、最小payload。

## 14. 异常及恢复
切换前崩溃旧头继续；提交后事件丢失由Outbox恢复；索引可用性异常拒绝读或回退经核验世代，不默默切换。

## 15. 验收口径
集合一致、CAS冲突、故障注入、回滚与撤回；实际Qdrant未验证。

## 16. 独立验收用例（均为计划中的真实业务测试，NOT_RUN）

| ID | 场景 | 前置/输入 | 预期结果 |
|---|---|---|---|
| IDX-01-T01 | 完整构建 | 全部点与验证报告齐全 | 可申请激活 |
| IDX-01-T02 | 部分构建 | 点少于冻结manifest | 拒绝 |
| IDX-01-T03 | 版本并发 | expected head过期 | CAS冲突 |
| IDX-01-T04 | 过期世代 | 回滚包含撤回源 | 拒绝回滚 |
| IDX-01-T05 | 写入失败 | 外部索引不可达 | 旧头仍可用且权威允许 |
| IDX-01-T06 | 索引alias漂移 | alias与Core头不一致 | 只使用权威generation |


---

# IDX-02 检索权限、版本失效与删除传播

**成熟度：L1候选设计；参考程序范围见QA。**

## 1. 产品目标
防止旧索引和缓存泄露已删除或不再允许读取的知识。

## 2. 边界与依赖
不替代03G完整私人ACL/备份删除流程；权限不可用时fail closed。

## 3. 主操作流
发起撤回→Core同步阻断→生成清理清单→等待各存储回执→复核残留→关闭事件。

## 4. UI布局与响应式
左侧影响来源树，右侧删除任务列表，区分已阻断/物理清除/备份待到期；不以“已删除”概括所有状态。

## 5. UX交互与状态
受影响查询显示不可用，不显示被禁止原文；操作前影响预览，紧急限制按02F直接阻断。

## 6. 前端组件与事件
RevocationImpact、CleanupTracker、RetryCleanup；禁止客户端指定任意向量filter；服务端生成。

## 7. 服务端职责
Core ReadSnapshotService和RevocationService权威ACL/epoch；AI逐层过滤与最终回查、清理points/投影/缓存；Outbox+Inbox幂等。

## 8. API契约
POST /internal/v3/index/read-snapshots; POST /internal/v3/index/evidence/check; POST /v3/index/namespaces/{id}/invalidate; GET /v3/index/namespaces/{id}/cleanup

## 9. 数据库与数据所有权
sw_index_cleanup_tasks；03A kg_rights_heads、03B parse_handoff_heads、03G ACL；不重建用户权限表。

## 10. 算法与计算策略
按scope/epoch先过滤、候选ID回查、上下文/外呼前重验；读快照短有效期，权限变化以Core提交为线性化点，已在外网的字节不可撤回。删除任务按世代与存储去重。

## 11. 业务规则与不变量
旧epoch事件不复活数据；用户id与namespace绑定；不从未经核验的cache回答；最终权威不可达拒绝；只有全部清理回执或已登记备份策略后才关闭对应事项。

## 12. AI与计费
本地删除无学生YC；外部服务删除需受控调用、记录成本与回执。

## 13. 权限与安全
独立scope、网络隔离、服务端ACL、最少元数据；不向外部模型发送未授权私人文档；测试数据不串生产。

## 14. 异常及恢复
删除失败重试同幂等键；旧worker清理中不得写入；备份与异步窗口必须诚实显示。

## 15. 验收口径
跨租户、epoch变化、最终重验参考测试；真实竞态、跨库和备份清理未验证。

## 16. 独立验收用例（均为计划中的真实业务测试，NOT_RUN）

| ID | 场景 | 前置/输入 | 预期结果 |
|---|---|---|---|
| IDX-02-T01 | 跨租户查询 | Bob请求Alice scope | 拒绝 |
| IDX-02-T02 | 撤回后旧点存在 | 权威BLOCKED | 不得召回/回传 |
| IDX-02-T03 | 旧worker写回 | 旧epoch | 拒绝提交 |
| IDX-02-T04 | Core不可达 | 有本地缓存 | fail closed |
| IDX-02-T05 | 重复撤回事件 | 相同event id | 仅一份清理任务 |
| IDX-02-T06 | 回执缺失 | 某存储未清理 | 保持待处理 |


---

# IDX-03 索引质量检查与所有者运维中心

**成熟度：L1候选设计；参考程序范围见QA。**

## 1. 产品目标
区分结构完整性、召回性能和教学准确性，让后续03D/03H有可信评测输入。

## 2. 边界与依赖
不生成虚假排行榜；没有正式样本不能声称语义召回率；不把余弦相似度当概率。

## 3. 主操作流
选择世代→检查覆盖/问题→运行冻结查询→比较精确基线→核对费用与资源→申请发布。

## 4. UI布局与响应式
顶部真实数量和缺口、分学科表、逐查询证据与分数；指标缺数据用“未测”；发布门单独展示。

## 5. UX交互与状态
支持按版本/科目/问题筛选；可导出审计日志；未核验项目不能手动改为通过。

## 6. 前端组件与事件
IndexHealthView、CoverageMatrix、QueryReplay、MetricDefinition；显示样本量、模型和数据版本。

## 7. 服务端职责
Core ValidationReportService审核报告并绑定build；AI BenchmarkRunner计算 exact vs ANN、过滤召回、延迟；正式评测复用02E。

## 8. API契约
POST /v3/index/builds/{id}/validation; GET /v3/index/builds/{id}/validation; GET /v3/index/namespaces/{id}/health

## 9. 数据库与数据所有权
sw_index_validation_reports；02E评测配置引用，未接入正式Benchmark之前只允许sandbox报告。

## 10. 算法与计算策略
指标：coverage=已索引合格块/计划合格块，分母0→未知；ANN Recall@k以相同授权候选精确top-k为基准；P50/P95包含过滤和回查；用题族分组、分科目/格式切片。

## 11. 业务规则与不变量
区分解析完整性、知识考纲覆盖、检索质量；发布资格不得仅看point count；记录报告hash和输入参数，历史结果不可覆盖。

## 12. AI与计费
真实模型评测走02F预算；本地结构审计0学生YC；无正式神经模型时不声称语义效果。

## 13. 权限与安全
报告不得包含用户原文、私人查询；公开能力统计需脱敏，最低样本量不足标未知。

## 14. 异常及恢复
指标下降或违规召回立即阻断，复评再恢复；无报告不发布；日志不替代验证证据。

## 15. 验收口径
参考输出可复算、结构覆盖已校验；真实评测和负载尚待03D/03H。

## 16. 独立验收用例（均为计划中的真实业务测试，NOT_RUN）

| ID | 场景 | 前置/输入 | 预期结果 |
|---|---|---|---|
| IDX-03-T01 | 分母0 | 无合格块 | 覆盖率未知 |
| IDX-03-T02 | 检索分数 | 余弦0.8 | 不显示80%正确概率 |
| IDX-03-T03 | 无模型报告 | 仅哈希实验 | 正式发布阻断 |
| IDX-03-T04 | 过滤召回 | exact同scope对照 | 计算可比指标 |
| IDX-03-T05 | 权限误召回 | 出现禁止候选泄露 | 阻断并事故处理 |
| IDX-03-T06 | 报告变更 | build manifest变化 | 旧报告失效 |


---

# 事件与接口补充约定（候选）

统一 envelope：eventId (ULID)、eventType、schemaVersion=1、aggregateId、aggregateVersion (单调)、occurredAt UTC、traceId、payload。R2 Outbox/Inbox；事件重复允许，消费者按(eventId,consumer)去重；事件乱序不能回退epoch或指针。跨服务消息无正文或密钥。

| 事件 | payload最小字段 | 消费者 | 动作 |
|---|---|---|---|
| ParseRevisionReady (03B已有) | scopeHash,revisionId,manifestHash,sourceEpoch,version | Core | 复查READY head，登记候选set，不直接激活 |
| ChunkSetReady | chunkSetId,handoffId,handoffVersion,manifestHash,sourceEpoch | AI | 建构候选世代；重新查权威 |
| IndexGenerationActivated | namespaceId,generationKey,headVersion,namespaceEpoch,profileFingerprint | AI/03D | 加载指定generation，失效旧派生指针 |
| IndexScopeBlocked | namespaceId,namespaceEpoch,incidentRef,headVersion | AI/03D/03F | 拒绝旧快照并清理派生存储 |
| IndexCleanupRecorded | taskId,namespaceId,targetEpoch,storeKind,state,receiptHash | Core | 记录回执；不恢复权限 |

API路径 /v3/index 只面向Owner或具备对应私人库权限的用户（私人ACL尚阻断）；/internal/v3/index 强制mTLS+短期服务身份、run/job scope、签名能力。所有owner写操作审计；高风险动作实际执行通过02F，activate/rollback返回审批申请（不返回虚假成功）。审批动作绑定expectedVersion和目标manifest。02F-R1原枚举与补充要求仍需统一。任务领取/提交需数据库UTC及fence；UNKNOWN不能自动重放；外部Embedding调用必须有独立许可及账务回执。API的核心缺口：未实现profile CRUD审批命令、批次详细回执、job心跳、未知费用对账、人工原子组编辑及私人ACL生命周期，必须与后续服务整合，不把当前接口称为完整上线契约。

事件定义须注册到共享schema仓库并做序列化/幂等验证；本批未执行真实消息总线。内部快照中的filterRef为短期服务端授权集合引用，不能由客户端提供任意filter；验证服务按实际run身份生成。签名快照不替代权威再次查询。
