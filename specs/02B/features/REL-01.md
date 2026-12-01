# REL-01 · 上架前检查与发布申请

来源：O11-F04；R2 P09/P12/P25/P26/P32；02A共享契约。状态 L1 候选。

## 1 产品需求与边界
让草稿模型在授权、能力、价格、质量、凭据和运行治理证据完整时才进入受控发布。 不属于实际供应商接入或价格上线授权。
## 2 UI与UX
模型详情/发布中心；上方显示模型标识、版本、当前状态；中央逐条检查清单（来源/有效期/版本/阻断原因），右侧显示费用和使用范围；底部提交申请。
## 3 前端实现
ReleaseChecklist props(modelId,modelVersion); emit refresh; ReleaseRequestDrawer props(preflightId,expectedVersion); emit submitted(changeId)。检查状态 idle/loading/blocked/ready/stale/error；提交前刷新，不能依赖旧绿色标记。
## 4 后端实现与事务
ReleasePreflightService 读取权威版本与证据；ReleaseApplicationService 将预检摘要hash、目标CANARY/ACTIVE、明确能力范围、受众、有效期绑定审批。生产首次发布必须CANARY；批准不是立即上线，执行器重新校验。
## 5 API契约
GET /owner/models/{model_id}/release/preflight；POST /owner/models/{model_id}/release/requests。精确字段见 openapi.yaml；申请返回202不等于生效，执行/查询返回真实状态。
## 6 数据库与领域实体
model_release_controls;model_release_revisions;owner_change_requests;provider_registry;provider_probe_runs;model_price_versions。字段/索引见增量SQL和02A/R2原DDL；跨库不建外键，使用事件与受认证API。
## 7 业务规则、算法和状态机
没有正式价格审核、质量门、预算/限流、独立审批或有效授权/凭据，阻断；仅合成测试环境可用测试替身。预检不产生模型外呼。
## 8 AI、算法与计费
管理动作使用确定性服务；无学生YC扣除。模型不得决定审核或改写发布状态；涉及在途费用沿原价格与原账本结算。灰度算法与许可按共享契约。
## 9 安全、异常与恢复
检查列表列出每个缺项，不用总分掩盖硬失败。授权过期或价格变更使申请过时；读失败返回UNKNOWN，禁止提交。。独立权限、环境绑定、版本校验及脱敏审计见 INTEGRATION.md。
## 10 验收用例
- REL-01-T01：首次发布且所有证据有效→仅允许CANARY申请
- REL-01-T02：缺价或质量证据→422且无申请执行
- REL-01-T03：申请后证据变更→审批执行拒绝
- REL-01-T04：重复申请→同一change_id
- REL-01-T05：直接学生调用DRAFT→拒绝

证据：实际HTTP响应、数据库断言、mock上游计数、账本差异、操作截图。均尚未执行真实服务验收。
