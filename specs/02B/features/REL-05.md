# REL-05 · 紧急停用模型或供应商

来源：O11-F05；R2 P09/P12/P25/P26/P32；02A共享契约。状态 L1 候选。

## 1 产品需求与边界
发生密钥泄漏、错误教学、供应商事故或安全风险时迅速阻断新增调用。 不属于实际供应商接入或价格上线授权。
## 2 UI与UX
独立红色操作入口，明确目标模型或整个供应商，理由、事件编号、影响范围；step-up认证后执行，显示已阻断新增、旧调用可能在途、撤销密钥需另处理。
## 3 前端实现
EmergencyStopDialog props(targetType,targetId,version); emit stopped(incidentId); 不提供批量恢复按钮，网络断开显示待核实，允许同幂等键查结果。
## 4 后端实现与事务
EmergencyStopService 在Core事务持供应商锁或模型发布锁，设置provider SUSPENDED或模型BLOCKED，增加epoch并写审计/outbox；紧急停止授权角色可先止损后复核。
## 5 API契约
POST /owner/models/{model_id}/release/emergency-stop；POST /owner/providers/{provider_id}/release/emergency-stop。精确字段见 openapi.yaml；申请返回202不等于生效，执行/查询返回真实状态。
## 6 数据库与领域实体
provider_registry;model_release_controls;model_release_revisions;model_dispatch_permits;owner_change_requests。字段/索引见增量SQL和02A/R2原DDL；跨库不建外键，使用事件与受认证API。
## 7 业务规则、算法和状态机
停止不依赖审批或价格/评测服务可用；不承诺撤回已交给上游的请求；供应商级门优先于模型级。仅可减少权限，不能借紧急入口恢复。
## 8 AI、算法与计费
管理动作使用确定性服务；无学生YC扣除。模型不得决定审核或改写发布状态；涉及在途费用沿原价格与原账本结算。灰度算法与许可按共享契约。
## 9 安全、异常与恢复
Core不可用时所有外呼fail-closed；出口隔离、Vault禁用属于独立事故处置；缓存延迟不影响Core领取门；安全事件需后续独立审阅。。独立权限、环境绑定、版本校验及脱敏审计见 INTEGRATION.md。
## 10 验收用例
- REL-05-T01：供应商停止→所有子模型领取拒绝
- REL-05-T02：紧急请求重复→同结果
- REL-05-T03：未获MFA→拒绝
- REL-05-T04：在途回调仍可结算
- REL-05-T05：缓存ACTIVE→不能绕过Core门

证据：实际HTTP响应、数据库断言、mock上游计数、账本差异、操作截图。均尚未执行真实服务验收。
