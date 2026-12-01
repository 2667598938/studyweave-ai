# 事件与接口补充约定（候选）

统一 envelope：eventId (ULID)、eventType、schemaVersion=1、aggregateId、aggregateVersion (单调)、occurredAt UTC、traceId、payload。R2 Outbox/Inbox；事件重复允许，消费者按(eventId,consumer)去重；事件乱序不能回退epoch或指针。跨服务消息无正文或密钥。

| 事件 | payload最小字段 | 消费者 | 动作 |
|---|---|---|---|
| ParseRevisionReady (03B已有) | scopeHash,revisionId,manifestHash,sourceEpoch,version | Core | 复查READY head，登记候选set，不直接激活 |
| ChunkSetReady | chunkSetId,handoffId,handoffVersion,manifestHash,sourceEpoch | AI | 建构候选世代；重新查权威 |
| IndexGenerationActivated | namespaceId,generationKey,headVersion,namespaceEpoch,profileFingerprint | AI/03D | 加载指定generation，失效旧派生指针 |
| IndexScopeBlocked | namespaceId,namespaceEpoch,incidentRef,headVersion | AI/03D/03F | 拒绝旧快照并清理派生存储 |
| IndexCleanupRecorded | taskId,namespaceId,targetEpoch,storeKind,state,receiptHash | Core | 记录回执；不恢复权限 |

API路径 /v3/index 只面向Owner或具备对应私人库权限的用户（私人ACL尚阻断）；/internal/v3/index 强制mTLS+短期服务身份、run/job scope、签名能力。所有owner写操作审计；高风险动作实际执行通过02F，activate/rollback返回审批申请（不返回虚假成功）。审批动作绑定expectedVersion和目标manifest。02F-R1原枚举与补充要求仍需统一。任务领取/提交需数据库UTC及fence；UNKNOWN不能自动重放；外部Embedding调用必须有独立许可及账务回执。API的核心缺口：未实现profile CRUD审批命令、批次详细回执、job心跳、未知费用对账、人工原子组编辑及私人ACL生命周期，必须与后续服务整合，不把当前接口称为完整上线契约。

事件定义须注册到共享schema仓库并做序列化/幂等验证；本批未执行真实消息总线。内部快照中的filterRef为短期服务端授权集合引用，不能由客户端提供任意filter；验证服务按实际run身份生成。签名快照不替代权威再次查询。
