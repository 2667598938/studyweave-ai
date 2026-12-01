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
