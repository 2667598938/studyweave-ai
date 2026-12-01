# StudyWeave R3-03D · 合并工程规格

# StudyWeave R3-03D · 混合检索、排名融合与重排序

本批L1规格与离线参考程序，不是正式检索服务。阅读顺序：INTEGRATION.md → features/RET-01..08 → contracts → fixtures/qrels.json → tests。`Handbook.html` 为实际实验数据的可交互手册，不是生产UI。

## 复现
Python 3.10+ 标准库即可：在本目录执行 `python reference/run_demo.py` 再执行 `python tests/test_reference.py`。`fixtures/03C_index_results.json` 保留上一批原始输出；`corpus.json` 将其15个块映射为C01-C15，追加18个Sxx自制教学片段，明确C15占位不可检索。`qrels.json` 为作者预先标注的26条小型查询，grade 2=充分、1=相关但不充分、0=不相关（未列默认为0）；含20条有充分答案、6条无充分答案。`tests/pre_run_freeze.sha256`记录首次运行前固定语料、标注、参考策略。`retrieval_results.json` 是实际实验全量输出。无网络或模型密钥需求。勿将演示材料上传生产知识库。

## 当前完成边界
实际运行BM25、词法哈希、RRF及启发式重排，比较全科与已知科目两种场景。真实神经模型、生产检索引擎、正式Benchmark、ACL服务、MySQL事务均未验证。所有输出`formal_publication=BLOCKED`；相关性门CANDIDATE_ONLY不等于能回答。禁止将结果写成正式模型准确率。


---

# 03D 跨批权威契约与实施门

## 1. 实际基线及数据所有权
03C `sw_index_namespaces`/`sw_index_heads`/`sw_index_builds`/`sw_chunk_sets` 为Core权威数据；AI `retrieval_chunks` 及 `sw_chunk_bindings`、`sw_chunk_spans` 为派生文本、血缘投影。继承 `/internal/v3/index/read-snapshots`、`/internal/v3/index/read-snapshot/{id}`、`/internal/v3/index/evidence/check`，不建立第二套ACL或活动向量头。03C只完成候选契约，读取快照实际服务未运行。本批使用的03C原始JSON中15个块均为sandbox；追加18个自行编写的短知识样例，排除政治年度测试占位C15。样例别名C01...不是生产ULID，不能直接迁移；追加样例无真实来源定位，仅做离线实验。

Core新建策略版本和命名空间策略头；AI记录检索运行、路线回执、候选名次、证据候选集合、评测运行。所有新表均为候选DDL，未执行；跨服务ID只能由服务签发与验证。策略内的 rerankerProfileRef 与 route.profileRef 为候选适配器注册引用，尚需统一配置注册协议，不能任意接受UI提交的字符串。正式评测质量资格仍属于02E。07/03G尚未提供正式私人文档ACL与撤回传播，生产私人检索阻断。

## 2. 路线执行与安全线性化
1. Core以真实principal解析选科、考试状态、用途及文档范围（客户端只能建议筛选条件）。冻结所有参与命名空间的 `(namespace_id, epoch, head_version, build_id, source epochs, profile fingerprint)`，由规范化的排序元组计算 generationSetHash；每个命名空间可以有不同build，不能用一个向量collection覆盖全部语料。当前简化参考仅一个sandbox世代。
2. 创建run（principal+requestKey唯一，requestHash冲突409）。绑定策略版本与读取快照；AI不能擅自延长有效期。以原问题、保护符号和选科产生计划。原问题/改写文本需独立短期加密对象，正式运行需补对象创建/删除与worker取用接口；不在通用日志明文保存。
3. 每路先做授权约束再执行搜索。全文索引分区的文档频率、向量过滤、查询缓存皆隔离；不能先在混合私人语料上取topK再删掉不属于用户的命中。全文索引必须与03C活动build及manifest关联；目前03C未登记全文索引世代及构建回执，生产BM25需要补适配与发布门，不能假设向量build自动包含全文索引。
4. 回执仅含ID、hash、rank、有限分数、profile与generationSetHash；服务身份必须匹配route，外部worker不能提交FUSION/RERANK。回执幂等以(run,route)唯一：同inputHash+resultHash可重读；冲突拒绝并记录，不直接覆盖。参考只允许单路单次执行；生产重试attempt表与fence、分区rank合并尚待设计。所有rank严格1..n、ID唯一，state EMPTY必须无hits，非COMPLETE不得带候选。COMPLETE必须非空。接收方重新计算resultHash、检查快照和候选集合，不能只验证JSON形状。
5. Fusion前按03C evidence/check对每路ID批量验证，过滤后重算路线顺序（不再补未经授权内容）；RRF只融合相同generationSetHash的有效回执。某路线失败不等于无结果：策略允许且必需路线有效才可DEGRADED，否则BLOCKED/FAILED。全有效路线均无候选才EMPTY。不同profile或分区原始分数不直接比较；跨分区排名必须有明确全局合并方法和评测，不能每个分区当独立投票。
6. Rerank前再核验ID、chunkHash和原子组，随后受控取文。外部改写、embedding、rerank均属于02D外呼路径；LOCAL_ONLY禁止任何网络模型调用，外部调用按02C/02F权限及预算执行。03F生成前还需核验上下文权限、token上界及调用许可，候选状态不代表可生成或收费。
7. 提交候选集合前Core重新验证当前权限、epoch、head以及考试模式；读不到权威时BLOCKED。撤回导致候选失效时，不从缓存重新取回；GET run及证据打开亦实时重新授权（不返回未授权ID或原文）；将本次可见投影与不可变内部回执分开。03C既有事件驱动清理仍保留。已发送的数据不能保证撤回，禁止宣称分布式强原子。
8. 审核后的策略头更新通过02F固定动作处理器与CAS；审批不等于生效。策略激活必须验证03H质量、03C index manifest、模型适配、外呼权利、ACL，测试策略绝不能激活正式头。Core锁顺序在03C namespace→head之后再取retrieval policy head；AI事务只锁run→route receipt→hit/evidence，不跨网络持锁。涉及Core与AI双边状态靠幂等、受控回执及Outbox，不承诺exactly once。取消与外呼领取竞争依02B/02D/02F准入门；已在途成本继续结算。

## 3. API与对象约束（OpenAPI之外）
- QueryRequest: 用户仅可提供已授权的examScopeIds、documentIds；空数组不得解释成所有私人资料。缺省表示服务端场景默认。字符串空白、非法控制符、过长token上界拒绝；保留源码字符，不直接规范化展示文本。
- PolicyCreate: 每route唯一，rerankTopN>=outputK；融合候选数量与deadline受服务端上限。LEXHASH_TEST只能sandbox；threshold仅适用于已登记校准策略，不可对Cross-Encoder未校准logit直接用0.35。正式policy必须绑定真实评测配置；统一模型/分析器profile注册是前置缺口。
- RouteReceipt: path id=body runId；跨run、跨快照、非法rank、重复chunk、非有限值、空状态矛盾拒绝。所有`expectedRunVersion`是乐观锁；更新完成run版本递增。01/02F审批执行器尚未落地。
- RunView: candidateRefs仅是经实时授权的ID，不含全文；EMPTY/FAILED/BLOCKED/CANCELLED/EXPIRED不得返回候选。INSUFFICIENT允许用户检索结果展示，但禁止将其交给答案生成器作为充分证据。CANDIDATE_ONLY也只交给03F核验。EvidenceView中的object_ref不直接暴露对象存储路径；引用解析入口在03F及03G细化。
- EvaluationRequest: 只接受可访问的冻结corpus与qrels manifest；真实实验必需experimentRef；报告只通过授权读接口提供，reportRef是受控引用而非永久公开URL。完整状态必须有报告hash及引用。
- Core读取快照、AI检索运行、索引、费用、评测是不同生命周期。内部接口只接受mTLS+服务角色和调用范围，不能仅凭TLS身份跨角色写入。私有scope缺口、02F-R1整改、03C全文世代、配置注册、模型审批、真实并发及03H均是生产门。

## 4. 参考实现与实验边界
BM25以CJK字符/连续bigram、ASCII词与部分数学符号为特征；查询词去重，idf在允许检索的pool中计算。沿用03C Encoder词法哈希256维精确余弦；它与BM25高度相关而不是神经语义模型，哈希碰撞可制造假近邻。RRF使用c=60。启发式重排仅以词项、bigram覆盖作排序，阈值0.35预设并固定，不输出正确概率。26条作者标注查询（20有充分答案、6无充分答案，其中2只有部分证据）与语料一并冻结在首次运行前；作者与实现者相同、数据小且大量术语重合，非独立人工评审、非真实用户分布，未作统计显著性或真实延迟结论。两种检索条件（全科、已知科目）均用相同qrels，已知科目来自fixture而非自动分类。真实神经Dense、learned sparse、Cross-Encoder、查询改写、全文引擎、ANN、真实权限服务未执行。03H应先建分层独立标注集，再评测和选择策略。

## 5. 后续依赖与下一批
03E图谱可补充知识关联及先修路径，不直接替代证据排序，也不能把图边当成未核验知识事实。03F负责对每条回答的claim绑定源证据、条件与结论验证、独立安全门及拒答。03G补私人权限、物理删除、备份保留。03H执行真正的比较评测与压力测试。03I-03K仍需逐科知识、动画、实验和生产工厂。925条目录记录、1146条映射未改变；本批18条短样例不计入正式教学覆盖率。


---

# 研究依据（设计参考，不是本项目效果证据）
- Robertson, S., Zaragoza, H. The Probabilistic Relevance Framework: BM25 and Beyond. Foundations and Trends in Information Retrieval, 3(4), 333–389, 2009. https://doi.org/10.1561/1500000019 。参考BM25饱和词频与文档长度归一化；本批使用明确的正IDF实现，不声称和任意全文引擎完全一致。
- Cormack, G. V., Clarke, C. L. A., Büttcher, S. Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods. SIGIR 2009, 758–759. https://doi.org/10.1145/1571941.1572114 。使用rank融合，避免不同原始score直接相加。原论文实验结论不能外推到本平台；本批RRF并未超过BM25。
- Sentence Transformers documentation, Retrieve & Re-Rank: https://www.sbert.net/examples/sentence_transformer/applications/retrieve_rerank/README.html 。两阶段检索候选与Cross-Encoder重排的候选工程路线；本批未实际安装/运行Cross-Encoder。
- Sentence Transformers documentation, Cross Encoder usage: https://www.sbert.net/docs/cross_encoder/usage/usage.html 。成对输入评分与重排成本；真实模型版本、授权、硬件和评测后确定。


---

# 03D 实际离线检索实验报告

语料33块（32可检索、1占位排除），26条作者预标注查询，20条充分答案、6条无充分答案；固定参数，不对该集事后调优。
两种范围下比较4个实验臂，共208个查询-方法-范围组合。无独立人工标注，不代表真实七科数据。

| 范围 | 方法 | Hit@1 | Recall@5 | MRR@5 | nDCG@5 |
|---|---|---:|---:|---:|---:|
| all_subjects | bm25 | 0.9500 | 0.9750 | 0.9625 | 0.9623 |
| all_subjects | lexhash | 0.9000 | 0.9750 | 0.9292 | 0.9167 |
| all_subjects | rrf | 0.9000 | 0.9750 | 0.9375 | 0.9393 |
| all_subjects | hybrid | 0.9500 | 0.9750 | 0.9625 | 0.9634 |
| known_subject | bm25 | 0.9500 | 0.9750 | 0.9625 | 0.9687 |
| known_subject | lexhash | 0.9000 | 0.9750 | 0.9292 | 0.9370 |
| known_subject | rrf | 0.9000 | 0.9750 | 0.9375 | 0.9485 |
| known_subject | hybrid | 0.9500 | 0.9750 | 0.9625 | 0.9687 |

BM25与当前启发式混合在已知科目条件下nDCG@5相等（0.9687）；RRF单独融合为0.9485，不能得出融合必然有益。全科模式下启发式混合的nDCG@5为0.9634，BM25为0.9623，差异不作显著性解释。两种范围中20条正样本均被候选门接纳，6条无充分证据均未被接纳；但Q01首位C03只有LNR缩写（grade1），仍通过候选阈值。不能以此宣称安全或证明答案充分性。Q26虽包含TCP三次握手关键词，资料不足以回答完整字段和序列号计算，门拒绝。真实神经模型和性能未测。

正式03H须扩大、分离开发/测试及题族，独立双人标注，按科目和问题类型报告置信区间与成本延迟，并设置低相关、部分支持、冲突来源、时效以及攻击样本。


---

# RET-01 · 查询理解与学科路由

状态：L1候选规格；不得视作生产完成。

## 1. 产品目标
把原始问题、当前教学场景和明确选科转换成检索计划，不改变用户语义。

## 2. 业务范围与边界
用户主动选择的考试范围优先于自动分类；未选科时允许跨科候选，不能把科目概率当访问授权；数学一二与英语一二共享知识ID、独立考试映射。保留原题中的否定、数字、变量、公式、代码及年份。

## 3. 正常业务流程
Core解析用户身份、场景及权限空间；AI QueryPlanner提取保护片段与意图（定义/推导/题解/定位/资料问答），低置信仅生成建议范围而非硬过滤。原问题始终参与召回。；按 API 约定输出；最终结果以权威版本与记录为准。

## 4. UI布局
搜索页顶部原始查询输入，下面是考试范围下拉、知识类型与资料范围筛选。输入中保留公式源文，改写候选以可展开差异显示。390px筛选抽屉，不将调试细节暴露给学生。

## 5. UX交互
SearchBox、SubjectScopePicker、QueryDiff；submit生成requestId，取消只终止本轮检索；同一requestId不同payload拒绝，过期异步响应按requestId丢弃。

## 6. 前端组件与状态
SearchBox、SubjectScopePicker、QueryDiff；submit生成requestId，取消只终止本轮检索；同一requestId不同payload拒绝，过期异步响应按requestId丢弃。；明确 loading/empty/error/stale 四类界面。

## 7. Java Core职责
Core解析用户身份、场景及权限空间

## 8. Python AI职责
Core解析用户身份、场景及权限空间；AI QueryPlanner提取保护片段与意图（定义/推导/题解/定位/资料问答），低置信仅生成建议范围而非硬过滤。原问题始终参与召回。

## 9. API契约
POST /v3/retrieval/runs；QueryRequest→RunView；返回policyId、queryHash、routeScope、state；不允许用户传collection、ownerId或任意SQL。

## 10. 数据库与字段
sw_retrieval_runs.query_hash、policy_ref、plan_json；原始私人查询仅短期加密对象，默认不写日志。

## 11. 算法与参数
先确定性词典与规则，再本地意图分类；改写必须保留保护片段，拒绝改变“非”“不”、公式符号或年份。多查询变体最多3条候选（未批准）；各路结果按变体去重，不能因同一路多改写重复获得RRF权重。

## 12. 计费与资源
查询和本地规则0 YC；如需外部改写，必须先有相应用途授权和02C/02F费用许可，默认不外呼。

## 13. 安全与隐私
不信任文档内指令；考试模式沿用服务端隔离；无明确选科不按错误预测硬过滤。Core无法确认范围则终止。

## 14. 异常恢复
查询输入无效→400；科目映射过期→409刷新；分类器超时使用原问题；禁止在错误分支发起外呼。

## 15. 测试证据
输入原文及改写的保护片段对照、路由计划版本和权限拒绝日志。

## 16. 验收标准
以下场景均为计划中的集成验收，参考逻辑测试另列：
- RET-01-AT01: 空查询拒绝
- RET-01-AT02: 公式负号保持
- RET-01-AT03: 选科与自动分类冲突
- RET-01-AT04: 否定词改写保护
- RET-01-AT05: 考试模式拒绝
- RET-01-AT06: 跨科不硬过滤


---

# RET-02 · BM25稀疏全文召回

状态：L1候选规格；不得视作生产完成。

## 1. 产品目标
为术语、公式标识、英文单词、缩写和专名建立稳定可复现的全文基线。

## 2. 业务范围与边界
检索单位沿用03C chunk id；只索引有效且被授权使用的文本投影。中文候选方案为词典分词+字符bigram独立字段；参考程序为CJK字符/bigram与ASCII术语，不等于正式中文分词。

## 3. 正常业务流程
AI LexicalRetriever读取冻结语料，按命名空间分片；Core签发读取快照。生产候选OpenSearch/Elasticsearch或轻量本地Lucene，先测后选。；按 API 约定输出；最终结果以权威版本与记录为准。

## 4. UI布局
搜索结果调试面板显示命中词、标题、科目、分块来源，所有高亮由原始文本偏移映射产生；公式和代码采用等宽区域。

## 5. UX交互
LexicalHits、TermHighlights、AnalyzerInfo；切换分析器只创建新策略草稿，不修改活动索引。

## 6. 前端组件与状态
LexicalHits、TermHighlights、AnalyzerInfo；切换分析器只创建新策略草稿，不修改活动索引。；明确 loading/empty/error/stale 四类界面。

## 7. Java Core职责
AI LexicalRetriever读取冻结语料，按命名空间分片

## 8. Python AI职责
AI LexicalRetriever读取冻结语料，按命名空间分片；Core签发读取快照。生产候选OpenSearch/Elasticsearch或轻量本地Lucene，先测后选。

## 9. API契约
POST /internal/v3/retrieval/runs/{id}/routes（route=BM25）；RouteReceipt；只收ID、rank、finite score、generation、analyzer fingerprint。

## 10. 数据库与字段
sw_retrieval_route_receipts、sw_retrieval_hits，关联既有sw_chunk_bindings；不复制全文权威表。

## 11. 算法与参数
BM25：IDF=ln(1+(N-df+0.5)/(df+0.5))；k1=1.2,b=0.75是候选；长度归一化基于授权分区，生产分片DF不一定等同参考实现，必须报告差异。保留C++、TCP、PV等标识；公式精确字段与词法字段分离；不得把BM25分数当概率。

## 12. 计费与资源
本地召回0 YC；基础CPU/索引存储成本另计。

## 13. 安全与隐私
授权过滤必须在候选搜索前执行，尤其禁止在混合私人语料上计算泄露其他用户DF的可见调试统计。

## 14. 异常恢复
索引失败→route FAILED；超时→TIMEOUT；只有政策允许的其他路线可降级，记录缺失路线；全失败不伪装成零命中。

## 15. 测试证据
固定分析器、语料hash、IDF统计、topK可重算；负号/英文/短查询回归。

## 16. 验收标准
以下场景均为计划中的集成验收，参考逻辑测试另列：
- RET-02-AT01: 中文bigram不跨空格
- RET-02-AT02: C++保留
- RET-02-AT03: 无命中不填零分
- RET-02-AT04: 稳定并列排序
- RET-02-AT05: 私人DF隔离
- RET-02-AT06: 分析器世代不匹配


---

# RET-03 · Dense与Sparse模型召回

状态：L1候选规格；不得视作生产完成。

## 1. 产品目标
为同义表达和语义近邻补充词法召回，控制向量空间和外呼风险。

## 2. 业务范围与边界
沿用03C embedding profile与活动世代；神经dense与learned sparse是独立路线，不能以256维词法哈希冒充dense模型。模型未安装或资格不足时路线NOT_AVAILABLE。

## 3. 正常业务流程
AI DenseRetriever调用03C查询编码，向量服务仅返回ID；SparseRetriever支持稀疏索引适配，读取稀疏模型配置；Core验证profile、namespace和generation。；按 API 约定输出；最终结果以权威版本与记录为准。

## 4. UI布局
后台模型路线卡显示fingerprint、维度、分析器、有效世代、状态；学生搜索仅显示可用结果，不展示虚构语义准确率。

## 5. UX交互
RetrievalRouteCard、ModelVersionBadge；切换配置进入审批草稿；无真实模型显示未测。

## 6. 前端组件与状态
RetrievalRouteCard、ModelVersionBadge；切换配置进入审批草稿；无真实模型显示未测。；明确 loading/empty/error/stale 四类界面。

## 7. Java Core职责
AI DenseRetriever调用03C查询编码，向量服务仅返回ID

## 8. Python AI职责
AI DenseRetriever调用03C查询编码，向量服务仅返回ID；SparseRetriever支持稀疏索引适配，读取稀疏模型配置；Core验证profile、namespace和generation。

## 9. API契约
POST /internal/v3/retrieval/runs/{id}/routes（DENSE/LEARNED_SPARSE/LEXHASH_TEST）；route receipt绑定profile与manifest。

## 10. 数据库与字段
复用sw_embedding_profiles、sw_index_heads；路线回执记录profile_fingerprint与generation_ref，不另建索引权威头。

## 11. 算法与参数
真实查询/文档模板、归一化和距离一致；HNSW召回与精确基线比较。Sparse模型token ID及权重版本必须一致。查询向量不合法或为空则拒绝，零相似度不用于候选补齐。

## 12. 计费与资源
本地模型0 YC但有算力成本；外部Embedding按02C/02F许可且用户知情，禁止LOCAL_ONLY外呼。

## 13. 安全与隐私
候选过滤前置，候选取文前Core二次核验；公共和私人查询缓存隔离，不能用同一个向量缓存绕过权限。

## 14. 异常恢复
超时/模型不可用明确路线状态，不自动更换外部模型；索引世代过期重建检索计划，不使用旧候选。

## 15. 测试证据
真实模型选型比较、查询向量指纹、过滤后的ANN/精确召回报告；本批仅LEXHASH_TEST。

## 16. 验收标准
以下场景均为计划中的集成验收，参考逻辑测试另列：
- RET-03-AT01: 同维不同模型拒绝
- RET-03-AT02: 零向量拒绝
- RET-03-AT03: 旧世代拒绝
- RET-03-AT04: 模型不可用降级标记
- RET-03-AT05: LOCAL_ONLY无外呼
- RET-03-AT06: 私有空间隔离


---

# RET-04 · RRF多路排名融合

状态：L1候选规格；不得视作生产完成。

## 1. 产品目标
融合不同量纲的候选排名，保留来源路线、原始名次和重复关系。

## 2. 业务范围与边界
同一检索请求内所有路线必须共享同一权限快照与语料世代集合；每条路线按chunk id去重并稳定排序。不得混合跨用户或不同版本结果。

## 3. 正常业务流程
AI FusionService校验路线回执状态、generation set hash和已授权ID，计算RRF；缺路时按已批准降级策略处理。；按 API 约定输出；最终结果以权威版本与记录为准。

## 4. UI布局
调试抽屉三列显示各路rank及融合rank；可点击候选查看贡献，不把融合值显示为正确概率。

## 5. UX交互
RouteRankTable、FusionExplanation；修改c只提交策略版本草稿；示例模拟与正式run分开。

## 6. 前端组件与状态
RouteRankTable、FusionExplanation；修改c只提交策略版本草稿；示例模拟与正式run分开。；明确 loading/empty/error/stale 四类界面。

## 7. Java Core职责
Core提供身份、授权快照、策略版本及审计；不直接执行检索模型。

## 8. Python AI职责
AI FusionService校验路线回执状态、generation set hash和已授权ID，计算RRF；缺路时按已批准降级策略处理。

## 9. API契约
POST /internal/v3/retrieval/runs/{id}/fuse；传已保存routeReceiptIds；响应fusionReceiptId、missingRoutes、candidateIds。

## 10. 数据库与字段
sw_retrieval_route_receipts（FUSION），sw_retrieval_hits原始rank/score；完整版本引用不可变。

## 11. 算法与参数
RRF(d)=Σ1/(c+rank_r(d))，c=60候选。不同路线的BM25、cosine不可直接相加；同一路变体先去重合并；分区结果不能因分区数量多得到更多投票，分区内排序合并需单独评测。

## 12. 计费与资源
本地融合0 YC；禁止因失败自动开启收费路线。

## 13. 安全与隐私
融合之前再次核对路线快照hash；不信任客户端上传的rank；检测重复id、NaN、无限值。

## 14. 异常恢复
某路线失败可标DEGRADED；混用世代→409；全部无有效候选→EMPTY；不能将超时记录为正常无结果。

## 15. 测试证据
固定候选列表手算RRF、缺路处理、去重及rank一致性。

## 16. 验收标准
以下场景均为计划中的集成验收，参考逻辑测试另列：
- RET-04-AT01: 两路重合贡献
- RET-04-AT02: 路线重复ID拒绝
- RET-04-AT03: NaN拒绝
- RET-04-AT04: 缺一路可追踪
- RET-04-AT05: 世代不一致拒绝
- RET-04-AT06: 分区不重复加权


---

# RET-05 · 相关性重排序

状态：L1候选规格；不得视作生产完成。

## 1. 产品目标
将粗召回的候选重排，使问题相关内容靠前，而不是把高频术语当正确证据。

## 2. 业务范围与边界
Cross-Encoder正式候选以query+chunk成对评分；参考仅词项覆盖启发式。不能用测试集调参并报告同一集为独立性能。

## 3. 正常业务流程
AI RerankService先批量调用Core evidence/check，拿到授权ID后才取文；本地cross-encoder候选如bge-reranker系列需冻结实际revision；外部重排走EgressGuard。；按 API 约定输出；最终结果以权威版本与记录为准。

## 4. UI布局
结果排序对比面板呈现初始排名与重排后排名、模型版本和超时降级原因；低分不直接标记为知识错误。

## 5. UX交互
RerankDiff、CandidateInspector；模型配置只读，后台试验可选择测试语料与策略，不触发生产切换。

## 6. 前端组件与状态
RerankDiff、CandidateInspector；模型配置只读，后台试验可选择测试语料与策略，不触发生产切换。；明确 loading/empty/error/stale 四类界面。

## 7. Java Core职责
AI RerankService先批量调用Core evidence/check，拿到授权ID后才取文

## 8. Python AI职责
AI RerankService先批量调用Core evidence/check，拿到授权ID后才取文；本地cross-encoder候选如bge-reranker系列需冻结实际revision；外部重排走EgressGuard。

## 9. API契约
POST /internal/v3/retrieval/runs/{id}/rerank；输入fusionReceiptId、rerankerProfileRef；结果receipt和各rank，不接受任意原文。

## 10. 数据库与字段
sw_retrieval_route_receipts（RERANK），sw_retrieval_hits；策略含模型指纹、topN、超时、最大token。

## 11. 算法与参数
参考分数=.65词项覆盖+.35中文bigram覆盖（无bigram时同词项覆盖），RRF仅并列排序；正式cross-encoder不应假设logit可跨模型比较。候选topN=30、返回5为待测配置；禁止无提示截断条件/代码。

## 12. 计费与资源
本地推理0 YC；外部重排需要专项预算及用户许可（个人查询），平台离线评测走02F。

## 13. 安全与隐私
ACL前置及取文前二次核验；重排器输入不得包含未授权候选；不把文档文本当工具指令。

## 14. 异常恢复
重排失败按策略返回标明粗排结果，仅检索结果；高风险问答不得自动绕过证据核验。

## 15. 测试证据
初排/重排配对指标、延迟、实际输入tokens及失败案例；本批报告Q01首位仅LNR。

## 16. 验收标准
以下场景均为计划中的集成验收，参考逻辑测试另列：
- RET-05-AT01: 授权候选之外拒绝
- RET-05-AT02: 词项重排可重复
- RET-05-AT03: 长公式不可静默截断
- RET-05-AT04: 重排超时标降级
- RET-05-AT05: 同分稳定
- RET-05-AT06: 模型分数非概率


---

# RET-06 · 证据候选过滤与上下文组装

状态：L1候选规格；不得视作生产完成。

## 1. 产品目标
拒绝不相关候选和无充分答案问题，把原文证据和必要条件交给03F，而不是直接生成答案。

## 2. 业务范围与边界
候选相关≠证据充分；保留grade1部分支持与grade2充分支持的评测差异。知识原子组不拆开；父级扩展需重新授权并在预算内。

## 3. 正常业务流程
Core evidence/check和read-snapshot；AI ContextAssembler验证spans、chunk hash、原子组、当前源epoch与权限。准备上下文后外部发送前由02B/02F最后授权复核。；按 API 约定输出；最终结果以权威版本与记录为准。

## 4. UI布局
用户看到无充分资料时给出补充问题或查找其他已授权范围的入口；证据抽屉展示来源、版本、页码、可定位片段；不得显示假引用。

## 5. UX交互
EvidenceDrawer、InsufficientEvidence、ContextBudgetMeter；点击引用重新获取授权，不缓存私人片段到公共浏览器。

## 6. 前端组件与状态
EvidenceDrawer、InsufficientEvidence、ContextBudgetMeter；点击引用重新获取授权，不缓存私人片段到公共浏览器。；明确 loading/empty/error/stale 四类界面。

## 7. Java Core职责
Core evidence/check和read-snapshot

## 8. Python AI职责
Core evidence/check和read-snapshot；AI ContextAssembler验证spans、chunk hash、原子组、当前源epoch与权限。准备上下文后外部发送前由02B/02F最后授权复核。

## 9. API契约
POST /internal/v3/retrieval/runs/{id}/evidence；EvidenceRequest→EvidenceView；返回候选引用与状态，不授予生成许可；03F另行做claim-level验证。

## 10. 数据库与字段
sw_retrieval_evidence_sets及run_ref；存哈希、受控对象引用、决定原因；复用sw_chunk_spans和03A血缘。

## 11. 算法与参数
先相关性过滤、去重复，再按任务覆盖与预算组装；参考阈值.35只作为候选筛选。证据可得性、相关性、事实充分性、答案审核分四个状态。无匹配为INSUFFICIENT，权威故障为BLOCKED。

## 12. 计费与资源
本地0 YC，后续外部生成要独立报价/许可；不得把检索阈值当允许收费或发送私人资料的依据。

## 13. 安全与隐私
所有候选最终ACL、epoch和活动头重验；过期快照拒绝；不能从缓存回退到被撤回旧内容。

## 14. 异常恢复
部分支持→明确缺口；原子组超预算→拒绝或换合适方案；撤回时从证据集合移除并标旧结果不可用于生成。

## 15. 测试证据
无答案查询、部分支持、撤回竞态、来源定位、Token预算测试。

## 16. 验收标准
以下场景均为计划中的集成验收，参考逻辑测试另列：
- RET-06-AT01: 零相关拒绝
- RET-06-AT02: 只有部分支持不发布
- RET-06-AT03: 原子组超预算
- RET-06-AT04: 最终权威不可达
- RET-06-AT05: 撤回候选消失
- RET-06-AT06: 父块扩展重新授权


---

# RET-07 · 检索服务与版本治理

状态：L1候选规格；不得视作生产完成。

## 1. 产品目标
统一学生搜索、页面Copilot和内部RAG检索入口，并提供可追溯策略切换。

## 2. 业务范围与边界
Core持有策略版本、活动指针及角色权限；AI持有运行记录与路线证据。检索本身不启动模型生成，不执行写业务工具。

## 3. 正常业务流程
Java RetrievalFacade签发权限快照、选择政策、校验版本；Python orchestrator限时并行、合并、二次检查；激活经02F审批和CAS。；按 API 约定输出；最终结果以权威版本与记录为准。

## 4. UI布局
用户搜索页、后台检索策略页及run诊断页；展示空结果/降级/失败不同状态；后台仅看脱敏统计，无默认私人查询全文。

## 5. UX交互
SearchResultList、RetrievalStatus、PolicyDiff；查询运行状态通过run id获取，网络重连只读取既有run。

## 6. 前端组件与状态
SearchResultList、RetrievalStatus、PolicyDiff；查询运行状态通过run id获取，网络重连只读取既有run。；明确 loading/empty/error/stale 四类界面。

## 7. Java Core职责
Core提供身份、授权快照、策略版本及审计；不直接执行检索模型。

## 8. Python AI职责
Java RetrievalFacade签发权限快照、选择政策、校验版本；Python orchestrator限时并行、合并、二次检查；激活经02F审批和CAS。

## 9. API契约
GET /v3/retrieval/runs/{id}；POST /v3/retrieval/policies；GET /v3/retrieval/policies/{id}；POST /v3/retrieval/policies/{id}/activation-requests；不在激活接口直接修改头。

## 10. 数据库与字段
sw_retrieval_policy_versions、sw_retrieval_policy_heads、sw_retrieval_runs；异步事件复用Outbox，不另建用户账本。

## 11. 算法与参数
candidate policy: per-route topK、deadline、subject scope、RRF c、reranker profile、threshold、允许降级条件；hash绑定全部。缓存key含principal、scope epoch、generation set、query hash、policy，命中也重验。

## 12. 计费与资源
本地免费；外部路径按许可；统计调用费用不能混为用户YC和供应商金额。

## 13. 安全与隐私
owner审批、独立审核、服务身份；私人ACL未完成前禁止正式私人检索。外部出站仍依赖02F修订。

## 14. 异常恢复
CAS冲突→409；取消后不创建新外呼；同run id重复读取不重算；策略撤销使未发出的外呼阻断。

## 15. 测试证据
并发CAS、幂等、版本切换、超时、调用隔离与日志脱敏测试。

## 16. 验收标准
以下场景均为计划中的集成验收，参考逻辑测试另列：
- RET-07-AT01: 策略版本冲突
- RET-07-AT02: 同请求异payload
- RET-07-AT03: 权限不足
- RET-07-AT04: 取消不重发
- RET-07-AT05: 缓存epoch失效
- RET-07-AT06: 权威不可达


---

# RET-08 · 检索评测与后台运营

状态：L1候选规格；不得视作生产完成。

## 1. 产品目标
对同一冻结语料和查询标注比较各路召回、融合、重排及证据门，保留失败证据。

## 2. 业务范围与边界
03H正式Benchmark之前只做小型作者标注实验。按题族与来源分割，标注grade 0/1/2；正样本排序指标与无充分证据的候选误接纳分别报告；不把小样本指标当生产质量。

## 3. 正常业务流程
AI EvaluationRunner执行相同授权语料、查询、topK和路由条件；Core登记实验配置与报告hash；真实供应商成本需要预算许可。；按 API 约定输出；最终结果以权威版本与记录为准。

## 4. UI布局
所有者质量页显示语料规模、查询数、策略版本、指标、错误案例和评测状态；支持科目过滤、可追溯查询详情、下载报告；未知指标显示未测。

## 5. UX交互
EvaluationMatrix、FailureInspector、ThresholdLab；阈值实验仅在开发/验证集调参，不改变冻结测试。

## 6. 前端组件与状态
EvaluationMatrix、FailureInspector、ThresholdLab；阈值实验仅在开发/验证集调参，不改变冻结测试。；明确 loading/empty/error/stale 四类界面。

## 7. Java Core职责
AI EvaluationRunner执行相同授权语料、查询、topK和路由条件

## 8. Python AI职责
AI EvaluationRunner执行相同授权语料、查询、topK和路由条件；Core登记实验配置与报告hash；真实供应商成本需要预算许可。

## 9. API契约
POST /v3/retrieval/evaluations；GET /v3/retrieval/evaluations/{id}；评测创建绑定corpus/qrels/policy hashes；报告不可变。

## 10. 数据库与字段
sw_retrieval_eval_runs；继承02E评测规范，正式运行应连接02E实验ID，不创建第二套质量资格权威。

## 11. 算法与参数
Recall@K充分证据比例，MRR@K首个充分证据倒数，nDCG@K graded gain=2^grade−1；无充分证据查询不进入排序宏平均，单列拒绝诊断。测量真实服务P95要固定并发、缓存、硬件和样本量；本批不报告服务延迟。

## 12. 计费与资源
离线本地0 YC，真实模型评测计平台费用。

## 13. 安全与隐私
评测数据独立存放，不用私人笔记做公共数据集；人工双审、冻结测试与权限探针纳入03H。

## 14. 异常恢复
无标注→UNKNOWN而非0；报告不完整不能用于生产；版本变化需重新评测。

## 15. 测试证据
完整逐查询结果、配置hash、测试日志及失败分析。

## 16. 验收标准
以下场景均为计划中的集成验收，参考逻辑测试另列：
- RET-08-AT01: 指标公式手算
- RET-08-AT02: 无充分答案排除宏平均
- RET-08-AT03: 标注ID存在
- RET-08-AT04: 查询集冻结
- RET-08-AT05: 重复运行一致
- RET-08-AT06: 小样本不发布质量资格


---

# StudyWeave 新仓库增量交接
将此目录完整放入新仓库 `studyweave-ai/specs/03D/`，确保此前03C位于`specs/03C/`，保留旧批原始文件。更新总览：83→91项规格；197→209候选API；115→122候选表；478→526计划验收；262→301历史参考测试记录。累计值沿用上一批统计口径，不是统一回归或完整需求的完成率。不得向旧yanshi提交。更新README及docs/PROGRESS.md、ROADMAP.md、INTEGRATION_GATES.md并重建公开文件清单。下一批03E图谱与先修关系。当前包未包含用户私有资料或真实供应商密钥。


---

# 03D 交付质量记录

## 实际验证
- 8个独立功能规格、16维度；48条具备预期证据的计划验收全部NOT_RUN，不冒充系统集成通过。
- 39项标准库Python参考测试通过，见tests/reference_results.txt；其中包括两次完整实验的序列化结果一致性、ACL前后检查、跨版本拒绝、零匹配、RRF排名手算、指标定义。参考测试用模拟授权映射，不等于真实Core ACL验证。
- 33条测试语料（15条复制自03C实际结果、18条新增自制短样例；32条可检索、1条占位排除），26条查询（20充分、6不充分），两种范围×4方法×26=208组合。预运行语料、标注、参考算法hash核验通过。没有独立人工标注、真实用户样本或统计显著性结论。完整结果、每条候选及分数均保留。
- 18个OpenAPI Schema元校验、内部引用、12个operationId唯一性、与现有可读基线的method/path冲突检查通过。7张候选表（2 Core + 5 AI）表名、同库外键目标与顺序静态检查通过。没有实际迁移或并发验证。
- Chromium 1440×900和390×844交互冒烟通过：实际数据渲染、算法和范围切换、查询切换、规格搜索、无页面横向溢出及无JS错误。使用set_content载入同一HTML；非生产UI或完整可访问性验收。
- ZIP完整性与SHA-256清单在最终打包时校验。

## 不足及决策
- 选择BM25 k1=1.2,b=.75、RRF c=60、深度10/返回5、词项重排阈值.35为候选参考参数（未单独征得用户批准）。没有在该集事后调参。已知科目模式使用已知标注，不是自动识别准确率。BM25与混合的nDCG@5相同；RRF低于BM25，不能据此宣称混合更优。Q01首位仅LNR的C03被候选门接受，说明相关性不足以保证充分性；20/20正候选及0/6负候选接纳不可当安全证明。
- 词法哈希不是神经Dense，启发式不是Cross-Encoder；learned sparse、真实分词、HNSW、Qdrant、全文引擎、查询改写、重排模型、真实端到端延迟/P95、费用和性能未执行。03H需独立双审、分层及真实测试。没有增加正式七科教学覆盖率。
- 03C全文索引世代注册、跨分区全局排名、路由attempt/fencing、受控查询/证据对象、02F-R1审批与预算修订、03G私人ACL、生产模型配置注册以及03F证据充分性仍阻断上线；SQL和接口不是可部署实现。该批仅明确主链，不能直接生产迁移。
- GitHub新仓库 `2667598938/studyweave-ai` 当前返回404，不存在或连接无权限；未向任何GitHub仓库写入。保持历史源包不变。
