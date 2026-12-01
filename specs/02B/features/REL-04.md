# REL-04 · 正常下架与在途任务排空

来源：O11-F05；R2 P09/P12/P25/P26/P32；02A共享契约。状态 L1 候选。

## 1 产品需求与边界
停止新增收费请求，同时保护已发起任务及历史账本。 不属于实际供应商接入或价格上线授权。
## 2 UI与UX
模型详情危险操作：影响预览显示排队/已领取/结果未知及计费快照；管理员填写原因，二次确认申请；执行进度显示已阻止新增、在途结算、排空完成。
## 3 前端实现
DrainDialog props(modelId,releaseVersion); emit requested(changeId); DrainStatusPanel 显示 counts 与 asOf，不以零值代替UNKNOWN。
## 4 后端实现与事务
ModelDrainService 审批通过后持锁设DRAINING、递增epoch、撤销未领取许可；DispatchPermitService 阻止新领取；已领取视为可能已发起，继续用原price_version结算。结算完成才进入DISABLED。
## 5 API契约
POST /owner/models/{model_id}/release/drain；GET /owner/models/{model_id}/release。精确字段见 openapi.yaml；申请返回202不等于生效，执行/查询返回真实状态。
## 6 数据库与领域实体
model_release_controls;model_release_revisions;model_dispatch_permits;quota_reservations;model_calls。字段/索引见增量SQL和02A/R2原DDL；跨库不建外键，使用事件与受认证API。
## 7 业务规则、算法和状态机
不删除聊天、模型目录或账本；不能以停用为理由自动释放UNKNOWN；不得静默切换高价模型。排空超时升级人工事故，而非强制清零。
## 8 AI、算法与计费
管理动作使用确定性服务；无学生YC扣除。模型不得决定审核或改写发布状态；涉及在途费用沿原价格与原账本结算。灰度算法与许可按共享契约。
## 9 安全、异常与恢复
未领取许可撤销后确认未外呼才释放；已领取超时UNKNOWN保留预占；统计故障阻止标记排空完成。。独立权限、环境绑定、版本校验及脱敏审计见 INTEGRATION.md。
## 10 验收用例
- REL-04-T01：下架后拒绝新领取
- REL-04-T02：旧许可未领取→撤销
- REL-04-T03：已领取后回调→按旧价格结算一次
- REL-04-T04：UNKNOWN→保持待对账
- REL-04-T05：重复排空→不重复释放

证据：实际HTTP响应、数据库断言、mock上游计数、账本差异、操作截图。均尚未执行真实服务验收。
