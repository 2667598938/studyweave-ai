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
