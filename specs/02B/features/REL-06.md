# REL-06 · 恢复与重新开放

来源：O11-F05；R2 P09/P12/P25/P26/P32；02A共享契约。状态 L1 候选。

## 1 产品需求与边界
事故修复后重新校验所有依赖，避免一键恢复过期凭据或旧价。 不属于实际供应商接入或价格上线授权。
## 2 UI与UX
恢复向导：事故关闭证据、有效授权、凭据探测、最新价格、质量评测、影响范围、恢复灰度配置，显示每个条件。
## 3 前端实现
RecoveryWizard props(targetType,targetId,version,incidentId); emit submitted(changeId); 缺项禁用确认；独立审核者查看完整差异。
## 4 后端实现与事务
RecoveryService 区分供应商SUSPENDED→ENABLED与模型BLOCKED/DISABLED→CANARY；供应商恢复不自动恢复任何子模型，全部受影响模型需重新确认。以供应商epoch绑定模型revision，旧revision自动失效。
## 5 API契约
POST /owner/providers/{provider_id}/release/recover；POST /owner/models/{model_id}/release/recover。精确字段见 openapi.yaml；申请返回202不等于生效，执行/查询返回真实状态。
## 6 数据库与领域实体
provider_registry;model_release_controls;model_release_revisions;owner_change_requests;provider_credentials。字段/索引见增量SQL和02A/R2原DDL；跨库不建外键，使用事件与受认证API。
## 7 业务规则、算法和状态机
没有独立审核人则生产恢复保持阻塞；旧凭据撤销不可数据库回滚；不直接恢复ACTIVE。供应商单独启用只允许模型重新申请，不开放流量。
## 8 AI、算法与计费
管理动作使用确定性服务；无学生YC扣除。模型不得决定审核或改写发布状态；涉及在途费用沿原价格与原账本结算。灰度算法与许可按共享契约。
## 9 安全、异常与恢复
事故证据缺失、授权过期、价格失效、配置漂移→保持封禁；重复恢复审批不会重复切换。。独立权限、环境绑定、版本校验及脱敏审计见 INTEGRATION.md。
## 10 验收用例
- REL-06-T01：供应商恢复→旧模型epoch不匹配仍拒绝
- REL-06-T02：模型恢复→仅CANARY
- REL-06-T03：自审→403
- REL-06-T04：过期授权→阻断
- REL-06-T05：旧许可→拒绝

证据：实际HTTP响应、数据库断言、mock上游计数、账本差异、操作截图。均尚未执行真实服务验收。
