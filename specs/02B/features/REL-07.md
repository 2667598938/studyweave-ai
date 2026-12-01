# REL-07 · 授权到期与撤销治理

来源：O11-F06；R2 P09/P12/P25/P26/P32；02A共享契约。状态 L1 候选。

## 1 产品需求与边界
在商业授权失效时自动阻断调用，防止后台状态仍显示可用。 不属于实际供应商接入或价格上线授权。
## 2 UI与UX
授权中心按到期时间排序，显示有效起止、审查证据、地区、数据政策、提前提醒与撤销状态；模型发布页显示阻断原因。
## 3 前端实现
AuthorizationExpiryPanel props(providerId,authorizationId,version); emit revokeRequested(changeId); 时钟由服务端asOf提供；计时不依赖浏览器本地时间。
## 4 后端实现与事务
AuthorizationGuard 每次许可签发和领取均用数据库UTC检查当前active_authorization、APPROVED、END_USER_SERVICE、有效区间和用户服务地区；ExpiryScanner 提醒并将失效供应商置SUSPENDED；撤销经授权的安全人员可立即阻断。
## 5 API契约
GET /owner/providers/{provider_id}/release；POST /owner/providers/{provider_id}/release/revoke-authorization。精确字段见 openapi.yaml；申请返回202不等于生效，执行/查询返回真实状态。
## 6 数据库与领域实体
provider_registry;provider_authorizations;owner_change_requests;outbox。字段/索引见增量SQL和02A/R2原DDL；跨库不建外键，使用事件与受认证API。
## 7 业务规则、算法和状态机
有效时间 [valid_from,valid_until)；不依赖定时任务正确运行；授权范围UNKNOWN/DIRECT_ONLY不能开放学生服务；证据仅内部授权查看。
## 8 AI、算法与计费
管理动作使用确定性服务；无学生YC扣除。模型不得决定审核或改写发布状态；涉及在途费用沿原价格与原账本结算。灰度算法与许可按共享契约。
## 9 安全、异常与恢复
扫描延迟不影响领取门；授权变更后必须重新检查绑定版本；状态变更与审计原子提交，提醒事件可重投但通知去重。。独立权限、环境绑定、版本校验及脱敏审计见 INTEGRATION.md。
## 10 验收用例
- REL-07-T01：恰好到期→拒绝
- REL-07-T02：扫描服务宕机→仍拒绝
- REL-07-T03：地区不允许→拒绝
- REL-07-T04：授权撤销→所有子模型阻断
- REL-07-T05：授权续期→不自动恢复

证据：实际HTTP响应、数据库断言、mock上游计数、账本差异、操作截图。均尚未执行真实服务验收。
