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
