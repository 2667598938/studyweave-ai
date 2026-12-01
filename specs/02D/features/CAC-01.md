# CAC-01 · 缓存与语义复用治理

状态：L1候选实施规范。依赖：RTE-01,CTX-01。所有发布前置依赖必须通过，不得用Mock冒充真实服务。

## 1. 目标与角色
学生、知识编辑、运营；复用明确可复用结果，降低延迟和外呼次数。

## 2. 功能边界
P0精确缓存限公开已审核静态知识、确定性计算；私密、考场、计费、写操作及动态数据不共享缓存。语义缓存先仅召回候选。

## 3. 交互主流程
计算cache key→授权检查→查缓存→核对内容版本/许可/TTL→命中本地返回；否则重新走路由；删除/撤回即时失效。

## 4. UI布局及状态
结果显示“已审核知识 · 本地复用 · 0 YC”；Owner显示命中、失效、错误命中抽样、版本及清理进度。

## 5. 前端组件与事件
CacheProvenanceCard(contentVersion,verifiedAt); CachePolicyPanel; InvalidationRequest；不显示其他用户query。

## 6. 后端服务
ExactCacheService→ContentVersionGuard→ACL；key HMAC绑定学科、语言、知识版本、教学模式、schema、参数规范化及策略；Redis缓存值引用不可变审核内容。

## 7. API
GET /owner/o12/cache/metrics; POST /owner/o12/cache/invalidation-requests；用户入口复用 /ai/runs

## 8. 数据实体
route_cache_entries,route_cache_invalidations；R2 retrieval_chunks；Redis短TTL

## 9. 业务规则与安全
每次命中重校验权威版本及权限，不能靠异步删除；撤回即拒绝；不缓存实时学习统计/余额；语义近似不作为答案直接返回，候选还需验证。

## 10. 算法及性能
精确参数hash，确定性实验含seed及算法版本；语义检索相似度仅召回，评价错误命中、覆盖、时延和成本。

## 11. 计费
有效本地命中0 YC；供应商prompt cache仍按02C缓存Token计费，两者不同。

## 12. 独立验收用例
- CAC-01-T01: 跨用户私有缓存拒绝。状态 NOT_RUN。
- CAC-01-T02: 撤回知识旧缓存拒绝。状态 NOT_RUN。
- CAC-01-T03: 参数或seed变化未命中。状态 NOT_RUN。
- CAC-01-T04: 考试态不能通过缓存获取答案。状态 NOT_RUN。
- CAC-01-T05: 语义近似不直接复用。状态 NOT_RUN。
- CAC-01-T06: 实时余额不缓存。状态 NOT_RUN。

## 13. 失败与恢复
每次命中重校验权威版本及权限，不能靠异步删除；撤回即拒绝；不缓存实时学习统计/余额；语义近似不作为答案直接返回，候选还需验证。 操作失败保持原授权边界，使用对应run/request/job ID查询权威状态；错误处理不得增加未授权外呼。

## 14. 数据与隐私
route_cache_entries,route_cache_invalidations；R2 retrieval_chunks；Redis短TTL；跨服务只传必要字段及引用，不向Owner展示学生原文；审计保留版本和reason code。

## 15. 视觉及无障碍验收
结果显示“已审核知识 · 本地复用 · 0 YC”；Owner显示命中、失效、错误命中抽样、版本及清理进度。 键盘可操作、焦点恢复、颜色之外有文字、错误可读；须在1440×900、1280×800、390×844实际渲染检查。

## 16. 开发与证据
按共享 INTEGRATION.md、API契约及DDL实现；提交时给出代码SHA、迁移日志、真实测试与截图。暂未编写生产代码或执行上述验收。
