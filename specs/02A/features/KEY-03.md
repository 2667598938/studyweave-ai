# KEY-03 · 激活新凭据与轮换旧凭据

**需求来源**：R3 Batch01 O11-F03；R2 P09/P12/P25/P26/P32相关约束。以下详细设计为本轮新增候选实施决策，不代表已实现。

## 1 产品目标与边界
在不中断在途调用的前提下更换凭据。新请求使用新的已验证凭据，旧凭据只允许历史在途调用结算；本批不开放新供应商生产流量。

## 2 页面与交互（布局、反馈、状态）
轮换向导显示旧版本→新版本、最近探测证据、受影响模型数量、在途调用数量（未知时显示未知）、目标配置版本。第二步预览差异，填写原因，提交独立审批；执行期间显示DRAINING及各节点确认。
视觉继承R3 OwnerShell：主内容最大可用宽度、自适应表格、蓝色主操作、危险动作红色且配文字，14px正文/12px辅助、48px表格行；窄屏抽屉全屏，表格允许横向滚动，明确焦点返回。加载、空、失败、权限不足、版本冲突均展示实际状态。

## 3 前端组件与状态
RotationWizard props {providerId,version,eligibleCandidates}；emit requestCreated(changeId)；PreviewPanel 保存服务端返回的目标version/hash，不信任客户端计算；提交409提示重新预览，申请后链接O02。

## 4 后端服务与事务
Core执行器锁定registry行并复验审批hash、版本、授权、探测证据与时效；同事务切换active_credential_id、新凭据ACTIVE、旧凭据DRAINING并写Outbox。Python收到版本事件后刷新；每次外呼前必须按权威版本获取短时准入许可，旧配置缓存不能授权新调用。已开始调用保留call→credential映射与价格快照。若分发失败显示DEGRADED，禁新调用直到重同步；禁止自动回退到已撤销凭据。
服务入口：`CredentialRotationService`；权限：`owner.credential.rotate.request`。

## 5 接口与数据实体
`POST /owner/providers/{provider_id}/rotation-requests`，请求schema `RotationRequest`（见 contracts/openapi.yaml）。数据所有权 Core；涉及 `provider_registry;provider_credentials`；AI运行记录见跨服务契约。字段及索引见SQL，不另建重复权威账本。

## 6 业务规则与状态约束
同provider至多一个active pointer；候选必须PASS且探测绑定当前端点/adapter版本。使用 Core CAS 和事务行锁，不使用Redis作为权威；新旧凭据和审批同一操作关联，分发确认不等于在途请求归零。

## 7 AI、算法与费用
不使用LLM决策；可选的灰度合成验证消耗平台预算，已产生用户调用按原价格结算。

## 8 权限、故障与恢复

## 共用契约（此功能强制引用）
- 读权限与对象环境校验先于数据访问；所有写入口从认证主体推导操作者，禁止请求体指定actor。生产部署与测试部署使用不同数据库、Vault身份及供应商账户；同一实例不混用环境。
- POST携带 Idempotency-Key（16–128字符）；变更请求使用 expected_version。相同key+相同规范化请求哈希返回原结果；异体返回409。已审批的payload、target、环境、版本、期限与hash绑定，申请者不得自审。
- 申请型返回202及change_id，非执行成功；执行型探测返回202及probe_id。读接口明确显示UNKNOWN/STALE，不把缺失值当0。
- 设计采用 R2/R3既有 approval/outbox/idempotency/audit；内部服务鉴权、任务租约、fencing、限流和安全日志不得省略。模型不得执行这些管理工具。


## 9 可执行验收场景
| 测试ID | Given/When | Then |
|---|---|---|
| KEY-03-T01 | 经审核激活已验证候选 | active指针唯一；旧凭据DRAINING；新许可仅绑定新版本 |
| KEY-03-T02 | 同一版本两次轮换申请并发执行 | 一条成功，另一条409/stale；无双active |
| KEY-03-T03 | 事件重复/延迟或节点离线 | 幂等应用单调版本；旧节点拒绝新请求；原在途可结算 |

验收证据：实际HTTP响应、测试数据库断言、脱敏审计、mock provider调用次数及账本差异。当前L1候选，所有上述业务测试均未执行。
