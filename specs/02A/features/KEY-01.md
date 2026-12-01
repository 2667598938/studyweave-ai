# KEY-01 · 绑定新凭据引用

**需求来源**：R3 Batch01 O11-F03；R2 P09/P12/P25/P26/P32相关约束。以下详细设计为本轮新增候选实施决策，不代表已实现。

## 1 产品目标与边界
将平台专用密钥管理服务内已经安全导入的凭据绑定为候选版本。浏览器、业务库、聊天、Agent及日志均不得接触明文密钥。

## 2 页面与交互（布局、反馈、状态）
凭据标签以版本列表展示候选、已验证、使用中、退役等状态，只展示短内部ID、创建时间、最近验证时间。点击「绑定凭据」选择已登记的Vault引用别名，不显示实际secret路径或Key；提示先通过受控密钥管理工具导入。
视觉继承R3 OwnerShell：主内容最大可用宽度、自适应表格、蓝色主操作、危险动作红色且配文字，14px正文/12px辅助、48px表格行；窄屏抽屉全屏，表格允许横向滚动，明确焦点返回。加载、空、失败、权限不足、版本冲突均展示实际状态。

## 3 前端组件与状态
CredentialBindDrawer props {providerId,version,availableAliases}；emit requested(changeId)；禁止密码输入、复制Key、localStorage缓存。列表组件 CredentialStatusTable 仅渲染服务端掩码标识；无权用户没有选择器，服务端仍拒绝。

## 4 后端服务与事务
平台运维先在独立密钥管理工具按环境导入，生成不透明vault_alias_id；Core检查受信绑定服务的环境和provider归属元数据，申请经独立审批后写候选凭据行。保存失败不自动删除Vault对象，由孤儿扫描任务标记人工清理。Core无GetSecret权限。Python仅专用执行身份按有效别名短时读取，凭据不进入事件。
服务入口：`CredentialBindingService`；权限：`owner.credential.request`。

## 5 接口与数据实体
`POST /owner/providers/{provider_id}/credential-requests`，请求schema `CredentialRequest`（见 contracts/openapi.yaml）。数据所有权 Core；涉及 `provider_credentials`；AI运行记录见跨服务契约。字段及索引见SQL，不另建重复权威账本。

## 6 业务规则与状态约束
候选 credential_state=CANDIDATE，不等于可调用。唯一(provider_id,revision)及vault_alias_id；一个引用不可在环境之间复用。旧凭据保持不变。

## 7 AI、算法与费用
本地管理操作0学生YC；密钥不提供给LLM，也不允许管理AI调用绑定接口。

## 8 权限、故障与恢复

## 共用契约（此功能强制引用）
- 读权限与对象环境校验先于数据访问；所有写入口从认证主体推导操作者，禁止请求体指定actor。生产部署与测试部署使用不同数据库、Vault身份及供应商账户；同一实例不混用环境。
- POST携带 Idempotency-Key（16–128字符）；变更请求使用 expected_version。相同key+相同规范化请求哈希返回原结果；异体返回409。已审批的payload、target、环境、版本、期限与hash绑定，申请者不得自审。
- 申请型返回202及change_id，非执行成功；执行型探测返回202及probe_id。读接口明确显示UNKNOWN/STALE，不把缺失值当0。
- 设计采用 R2/R3既有 approval/outbox/idempotency/audit；内部服务鉴权、任务租约、fencing、限流和安全日志不得省略。模型不得执行这些管理工具。


## 9 可执行验收场景
| 测试ID | Given/When | Then |
|---|---|---|
| KEY-01-T01 | 绑定属于本环境的引用 | 申请通过后生成候选，无明文、无模型调用 |
| KEY-01-T02 | 引用属于其他供应商或环境 | 403，未产生凭据候选 |
| KEY-01-T03 | Vault元数据服务超时 | 503/UNKNOWN，按申请ID查询，禁止假定引用有效 |

验收证据：实际HTTP响应、测试数据库断言、脱敏审计、mock provider调用次数及账本差异。当前L1候选，所有上述业务测试均未执行。
