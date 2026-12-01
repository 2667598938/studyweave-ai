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
