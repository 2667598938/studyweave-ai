# SUP-02 · 登记商业授权与数据政策

**需求来源**：R3 Batch01 O11-F06；R2 P09/P12/P25/P26/P32相关约束。以下详细设计为本轮新增候选实施决策，不代表已实现。

## 1 产品目标与边界
登记并独立复核商业转售/面向终端用户服务的允许范围、地区、有效期和数据传输条件。未知、过期或未审核的授权不能开放真实模型。

## 2 页面与交互（布局、反馈、状态）
供应商详情「商业授权」标签显示当前有效证据、授权范围、允许服务地区和数据处理摘要；编辑草稿使用两列字段，证据从审核过的私有对象存储选择，底部显示变更差异与申请按钮。明确提示「提交审核不等于获得许可」。
视觉继承R3 OwnerShell：主内容最大可用宽度、自适应表格、蓝色主操作、危险动作红色且配文字，14px正文/12px辅助、48px表格行；窄屏抽屉全屏，表格允许横向滚动，明确焦点返回。加载、空、失败、权限不足、版本冲突均展示实际状态。

## 3 前端组件与状态
AuthorizationEditor：props {providerId,version,currentAuthorization}；emit requestCreated(changeId)；日期用UTC ISO格式传输，界面按用户时区显示；禁止客户端预设商业许可为是，UNKNOWN显式选择；审核详情复用O02差异面板。

## 4 后端服务与事务
Core先核验证据对象归属及文件扫描状态；保存不可变授权候选，创建 owner_change_requests；申请与候选hash同事务。另一授权审查人复核文件内容、服务地区、数据处理限制，批准后CAS发布授权指针及Outbox。过期由网关执行准入时重新判断，不依赖定时任务。撤销/到期阻止新请求；在途保留真实用量，政策更新需重做能力及准入评估。
服务入口：`ProviderAuthorizationService`；权限：`owner.provider.authorization.request`。

## 5 接口与数据实体
`POST /owner/providers/{provider_id}/authorization-requests`，请求schema `AuthorizationRequest`（见 contracts/openapi.yaml）。数据所有权 Core；涉及 `provider_authorizations`；AI运行记录见跨服务契约。字段及索引见SQL，不另建重复权威账本。

## 6 业务规则与状态约束
authorization_scope=UNKNOWN/DIRECT_ONLY/END_USER_SERVICE；仅END_USER_SERVICE且review_state=APPROVED、valid_from<=now<valid_until、region匹配才满足学生调用商业条件。证据可读仅授权审查角色；禁止跨环境复制。

## 7 AI、算法与费用
证据人工审核；AI可生成不具审批权的摘要但不在本批实现，审核与本地查询不扣学生YC。

## 8 权限、故障与恢复

## 共用契约（此功能强制引用）
- 读权限与对象环境校验先于数据访问；所有写入口从认证主体推导操作者，禁止请求体指定actor。生产部署与测试部署使用不同数据库、Vault身份及供应商账户；同一实例不混用环境。
- POST携带 Idempotency-Key（16–128字符）；变更请求使用 expected_version。相同key+相同规范化请求哈希返回原结果；异体返回409。已审批的payload、target、环境、版本、期限与hash绑定，申请者不得自审。
- 申请型返回202及change_id，非执行成功；执行型探测返回202及probe_id。读接口明确显示UNKNOWN/STALE，不把缺失值当0。
- 设计采用 R2/R3既有 approval/outbox/idempotency/audit；内部服务鉴权、任务租约、fencing、限流和安全日志不得省略。模型不得执行这些管理工具。


## 9 可执行验收场景
| 测试ID | Given/When | Then |
|---|---|---|
| SUP-02-T01 | 授权范围明确且独立审核 | 202申请，审核后发布版本；未发布前学生准入仍拒绝 |
| SUP-02-T02 | 授权已过期或地区不匹配 | 新调用拒绝，即使Redis缓存仍显示旧授权 |
| SUP-02-T03 | 申请者自审、证据替换或版本冲突 | 403/409，原授权不变，审计无合同正文 |

验收证据：实际HTTP响应、测试数据库断言、脱敏审计、mock provider调用次数及账本差异。当前L1候选，所有上述业务测试均未执行。
