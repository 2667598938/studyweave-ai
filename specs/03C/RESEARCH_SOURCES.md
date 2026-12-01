# 外部技术研究与选型

查询日期：2026-12-01。以下仅用于候选技术设计，未实际安装或性能验证。

- Sentence Transformers 官方 [Semantic Search](https://www.sbert.net/examples/sentence_transformer/applications/semantic-search/README.html)：非对称检索建议分别使用 query/document 编码入口；研序需固定两侧模板、tokenizer、权重、归一化、距离及输出维度，不能跨向量空间比较。
- Qdrant 官方 [Indexing](https://qdrant.tech/documentation/manage-data/indexing/)：HNSW与payload索引可结合；先建过滤字段索引，再构建向量图。研序采用Qdrant作为候选外部向量服务，Core仍是授权权威，不依赖索引结果作为权限凭据。
- Qdrant 官方 [Multitenancy](https://qdrant.tech/documentation/manage-data/multitenancy/) 与 [Choose a Multitenancy Design](https://qdrant.tech/documentation/deploy-and-scale/multitenant-search/)：分区或payload filter支持多租户，但所有访问必须携带服务端租户限制；研序初期公共与私人逻辑空间独立，私人ACL未实现前不得接入生产。
- pgvector 官方 [README](https://github.com/pgvector/pgvector/blob/master/README.md)：精确检索与近似检索的召回/延迟取舍，以及过滤后结果不足问题。保留对照方案，但不为向量查询额外引入第二个关系型主库。MySQL仍为业务权威。

方案对比：小语料可先用精确余弦基线（本批实际使用确定性词法哈希，不是语义模型）；规模扩大后优先评估Qdrant。pgvector适合已有PostgreSQL的体系，FAISS适合本地离线算法实验，均非本批生产选型结果。神经模型候选包括本地BGE-M3等中英Embedding；不预设质量、价格、显存、吞吐或授权状态，按03H对照实验决定。不开启外部Embedding默认开关。
