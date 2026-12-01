# REL-03 · 灰度晋级与正式上架

来源：O11-F04；R2 P09/P12/P25/P26/P32；02A共享契约。状态 L1 候选。

## 1 产品需求与边界
只有灰度质量、可靠性及成本均满足冻结阈值后，才允许向符合地区和权益的用户开放。 不属于实际供应商接入或价格上线授权。
## 2 UI与UX
晋级页双栏：左灰度证据及统计窗口，右变更前后范围、依赖版本与预计成本上限；明确区分已审批、传播中、生效、局部实例未同步。
## 3 前端实现
PromotionReview props(modelId,releaseVersion,evidenceDigest); emit requested(changeId); 选择正式范围后预览差异；遇409清除旧确认。
## 4 后端实现与事务
PromotionService 检查当前CANARY、观察窗口、最小样本量、指标门槛、严重事故、最新价格/凭据/授权、路由兼容性，重新审批并原子提交ACTIVE revision与Outbox。
## 5 API契约
POST /owner/models/{model_id}/release/promote。精确字段见 openapi.yaml；申请返回202不等于生效，执行/查询返回真实状态。
## 6 数据库与领域实体
model_release_controls;model_release_revisions;owner_change_requests;model_catalog。字段/索引见增量SQL和02A/R2原DDL；跨库不建外键，使用事件与受认证API。
## 7 业务规则、算法和状态机
没有完整质量及计费服务不可晋级；已审核阈值不由申请者临时修改；旧模型配置不能靠本地缓存获得新准入。
## 8 AI、算法与计费
管理动作使用确定性服务；无学生YC扣除。模型不得决定审核或改写发布状态；涉及在途费用沿原价格与原账本结算。灰度算法与许可按共享契约。
## 9 安全、异常与恢复
指标缺失、超阈值、授权到期→拒绝晋级；执行中断重新按已批准hash执行，不创建重复revision；同步滞后展示真实状态。。独立权限、环境绑定、版本校验及脱敏审计见 INTEGRATION.md。
## 10 验收用例
- REL-03-T01：合格灰度→批准后ACTIVE
- REL-03-T02：严重事故→阻断
- REL-03-T03：证据过时→409
- REL-03-T04：旧缓存仍CANARY→不可扩大权限
- REL-03-T05：重复执行→仅一条revision

证据：实际HTTP响应、数据库断言、mock上游计数、账本差异、操作截图。均尚未执行真实服务验收。
