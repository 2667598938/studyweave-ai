# KEY-04 · 撤销退役凭据

**需求来源**：R3 Batch01 O11-F03;O11-F05；R2 P09/P12/P25/P26/P32相关约束。以下详细设计为本轮新增候选实施决策，不代表已实现。

## 1 产品目标与边界
正常退役后撤销凭据在研时内的使用资格，并独立核对供应商侧密钥是否实际失效；不是删除历史账单。紧急泄漏处置走后续专门停用功能。

## 2 页面与交互（布局、反馈、状态）
退役凭据行显示「申请撤销」；详情显示在途数、UNKNOWN数、Vault引用状态和供应商撤销证据。当前active凭据按钮禁用并解释须先轮换；有在途或未知调用时阻止正常撤销。
视觉继承R3 OwnerShell：主内容最大可用宽度、自适应表格、蓝色主操作、危险动作红色且配文字，14px正文/12px辅助、48px表格行；窄屏抽屉全屏，表格允许横向滚动，明确焦点返回。加载、空、失败、权限不足、版本冲突均展示实际状态。

## 3 前端组件与状态
CredentialRevokeDialog props {credentialId,version,inflightCount,unknownCount}；emit requestCreated(changeId)；数量缺失显示未知而非0；再次确认原因。撤销进度同时显示平台禁用与供应商侧撤销两种状态。

## 4 后端服务与事务
Core锁定registry及credential，拒绝active、未知或未清算调用；审批后标REVOKE_PENDING并禁止任何新许可，发事件要求受控Vault执行者撤销绑定。供应商侧通过已审核的独立操作完成撤销，若无接口则人工上传非密钥证据。两边都确认后REVOKED；未知时保持REVOKE_PENDING，不自动假定成功。审计与call绑定永远不因撤销删除。
服务入口：`CredentialRevocationService`；权限：`owner.credential.revoke.request`。

## 5 接口与数据实体
`POST /owner/credentials/{credential_id}/revoke-requests`，请求schema `RevokeRequest`（见 contracts/openapi.yaml）。数据所有权 Core；涉及 `provider_credentials`；AI运行记录见跨服务契约。字段及索引见SQL，不另建重复权威账本。

## 6 业务规则与状态约束
REVOKED只能从REVOKE_PENDING进入且vault_disabled_at和upstream_revoked_at均有证据；已撤销引用不得再次绑定。真正的外部撤销可能不可逆，不可用状态回退冒充恢复。

## 7 AI、算法与费用
无模型调用；供应商凭据操作属于平台安全成本。

## 8 权限、故障与恢复

## 共用契约（此功能强制引用）
- 读权限与对象环境校验先于数据访问；所有写入口从认证主体推导操作者，禁止请求体指定actor。生产部署与测试部署使用不同数据库、Vault身份及供应商账户；同一实例不混用环境。
- POST携带 Idempotency-Key（16–128字符）；变更请求使用 expected_version。相同key+相同规范化请求哈希返回原结果；异体返回409。已审批的payload、target、环境、版本、期限与hash绑定，申请者不得自审。
- 申请型返回202及change_id，非执行成功；执行型探测返回202及probe_id。读接口明确显示UNKNOWN/STALE，不把缺失值当0。
- 设计采用 R2/R3既有 approval/outbox/idempotency/audit；内部服务鉴权、任务租约、fencing、限流和安全日志不得省略。模型不得执行这些管理工具。


## 9 可执行验收场景
| 测试ID | Given/When | Then |
|---|---|---|
| KEY-04-T01 | 无在途且双人审核、两侧均确认 | REVOKED且所有历史用量可查询 |
| KEY-04-T02 | 仍为active或存在未知结算 | 409，不触发外部撤销 |
| KEY-04-T03 | 上游撤销结果未知 | 停用仍生效，保持待核查，不显示已撤销 |

验收证据：实际HTTP响应、测试数据库断言、脱敏审计、mock provider调用次数及账本差异。当前L1候选，所有上述业务测试均未执行。
