# 研究依据（设计参考，不是本项目效果证据）
- Robertson, S., Zaragoza, H. The Probabilistic Relevance Framework: BM25 and Beyond. Foundations and Trends in Information Retrieval, 3(4), 333–389, 2009. https://doi.org/10.1561/1500000019 。参考BM25饱和词频与文档长度归一化；本批使用明确的正IDF实现，不声称和任意全文引擎完全一致。
- Cormack, G. V., Clarke, C. L. A., Büttcher, S. Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods. SIGIR 2009, 758–759. https://doi.org/10.1145/1571941.1572114 。使用rank融合，避免不同原始score直接相加。原论文实验结论不能外推到本平台；本批RRF并未超过BM25。
- Sentence Transformers documentation, Retrieve & Re-Rank: https://www.sbert.net/examples/sentence_transformer/applications/retrieve_rerank/README.html 。两阶段检索候选与Cross-Encoder重排的候选工程路线；本批未实际安装/运行Cross-Encoder。
- Sentence Transformers documentation, Cross Encoder usage: https://www.sbert.net/docs/cross_encoder/usage/usage.html 。成对输入评分与重排成本；真实模型版本、授权、硬件和评测后确定。
