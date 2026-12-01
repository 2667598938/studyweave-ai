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
