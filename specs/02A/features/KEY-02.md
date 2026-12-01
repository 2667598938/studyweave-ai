# KEY-02 · 验证候选凭据

**需求来源**：R3 Batch01 O11-F02;O11-F03；R2 P09/P12/P25/P26/P32相关约束。以下详细设计为本轮新增候选实施决策，不代表已实现。

## 1 产品目标与边界
在已审批的运维预算内测试候选凭据是否能够访问指定供应商；不证明商业授权或模型教学质量。

## 2 页面与交互（布局、反馈、状态）
列表行「验证凭据」打开轻量确认弹窗：端点标识、测试类型、平台费用上限、有效期；提交后显示队列状态、耗时和脱敏错误分类。失败可查看处理建议，但不自动无限重试。
视觉继承R3 OwnerShell：主内容最大可用宽度、自适应表格、蓝色主操作、危险动作红色且配文字，14px正文/12px辅助、48px表格行；窄屏抽屉全屏，表格允许横向滚动，明确焦点返回。加载、空、失败、权限不足、版本冲突均展示实际状态。

## 3 前端组件与状态
CredentialProbeDialog props {credentialId,version,platformBudgetId}；emit jobCreated(probeId)；ProbeTimeline 轮询GET probe，关闭抽屉可恢复；401供应商错误映射 AUTH_FAILED，不直接显示原始HTTP正文。

## 4 后端服务与事务
Core校验凭据候选、当前授权允许测试、端点准入、平台预算授权；创建探测任务及Outbox，Python worker以lease+fence领取，使用固定无用户数据的合成请求和最小输出上限。无供应商请求状态证据的超时标UNKNOWN，等待对账，不盲重发。验证通过仅对该凭据、adapter及endpoint版本有效。
服务入口：`CredentialProbeService`；权限：`owner.credential.probe`。

## 5 接口与数据实体
`POST /owner/credentials/{credential_id}/probes`，请求schema `CredentialProbeRequest`（见 contracts/openapi.yaml）。数据所有权 Core；涉及 `provider_probe_runs`；AI运行记录见跨服务契约。字段及索引见SQL，不另建重复权威账本。

## 6 业务规则与状态约束
结果状态 QUEUED/RUNNING/PASS/FAIL/UNKNOWN；记录 adapter_version、endpoint_profile_id、provider_request_id（可空）、error_code、usage_ref、finished_at，PASS必须来自真实受控探测证据；不记录原始密钥或响应。

## 7 AI、算法与费用
探测可能产生真实API费用，使用平台批准预算；不得扣学生YC，不允许LOCAL_ONLY用户路径触发探测。

## 8 权限、故障与恢复

## 共用契约（此功能强制引用）
- 读权限与对象环境校验先于数据访问；所有写入口从认证主体推导操作者，禁止请求体指定actor。生产部署与测试部署使用不同数据库、Vault身份及供应商账户；同一实例不混用环境。
- POST携带 Idempotency-Key（16–128字符）；变更请求使用 expected_version。相同key+相同规范化请求哈希返回原结果；异体返回409。已审批的payload、target、环境、版本、期限与hash绑定，申请者不得自审。
- 申请型返回202及change_id，非执行成功；执行型探测返回202及probe_id。读接口明确显示UNKNOWN/STALE，不把缺失值当0。
- 设计采用 R2/R3既有 approval/outbox/idempotency/audit；内部服务鉴权、任务租约、fencing、限流和安全日志不得省略。模型不得执行这些管理工具。


## 9 可执行验收场景
| 测试ID | Given/When | Then |
|---|---|---|
| KEY-02-T01 | 有效候选且预算足够，mock返回成功 | 只产生一个探测任务，状态PASS，学生YC变化0 |
| KEY-02-T02 | 供应商返回401 | FAIL/AUTH_FAILED，不重试，不开放凭据 |
| KEY-02-T03 | 超时但供应商可能已处理 | UNKNOWN，保留平台预占、无重复请求，待对账 |

验收证据：实际HTTP响应、测试数据库断言、脱敏审计、mock provider调用次数及账本差异。当前L1候选，所有上述业务测试均未执行。
