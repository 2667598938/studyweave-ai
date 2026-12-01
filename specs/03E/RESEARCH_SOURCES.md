# 研究依据

1. W3C SKOS Reference (2009), https://www.w3.org/TR/skos-reference/ ：概念标识、层级与对称关联的区分。研序仅借鉴语义边设计，不宣称实现SKOS/RDF推理或将exactMatch传递为自动合并。
2. NetworkX topological_sort, https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.dag.topological_sort.html ：拓扑排序只适用于DAG。本批用Python标准库与堆实现Kahn排序，未调用NetworkX；必要边才进入DAG校验。
3. Edge et al., From Local to Global: A Graph RAG Approach to Query-Focused Summarization, https://www.microsoft.com/en-us/research/publication/from-local-to-global-a-graph-rag-approach-to-query-focused-summarization/ ；GraphRAG Local Search https://microsoft.github.io/graphrag/query/local_search/ ：图结构可辅助定位相关实体和原始文本。本批只实施有界邻居扩展，不声称复现该论文或提高RAG效果。

上述为技术研究依据，不是本批124条具体学科关系的独立证明。实际边来自作者候选教学路线；逐边审查、来源和考纲核验后才能发布。
