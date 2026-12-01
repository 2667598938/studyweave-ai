# MOD-01 · 登记模型草稿

**需求来源**：R3 Batch01 O11-F01；R2 P09/P12/P25/P26/P32相关约束。以下详细设计为本轮新增候选实施决策，不代表已实现。

## 1 产品目标与边界
在供应商下建立可追溯的模型草稿，区别平台公开展示名和供应商实际模型标识。此操作不会出现在学生模型市场。

## 2 页面与交互（布局、反馈、状态）
供应商详情「模型」标签点击「新增模型」，表单含平台模型键、公开名称、供应商精确模型ID、版本标签、声明上下文窗口。右侧提示能力尚未实测、价格未审核。
视觉继承R3 OwnerShell：主内容最大可用宽度、自适应表格、蓝色主操作、危险动作红色且配文字，14px正文/12px辅助、48px表格行；窄屏抽屉全屏，表格允许横向滚动，明确焦点返回。加载、空、失败、权限不足、版本冲突均展示实际状态。

## 3 前端组件与状态
ModelCreateDrawer props {providerId,version}；emit created(modelId)；模型键格式、窗口正整数验证；重复标识展示已存在对象，不默默覆盖。模型列表显示声明能力与已验证能力两列。

## 4 后端服务与事务
Core事务复用R2 model_catalog：写DRAFT与空已验证capabilities；provider_model_bindings记录provider_id、upstream_model_id、display_name、upstream_revision、declared_context_window。供应商provider_key限40字符以兼容既有catalog.provider；全局model_key唯一。旧/admin/models直接更新路由须阻止绕过审批和发布门。
服务入口：`ModelRegistrationService`；权限：`owner.model.create`。

## 5 接口与数据实体
`POST /owner/providers/{provider_id}/models`，请求schema `CreateModel`（见 contracts/openapi.yaml）。数据所有权 Core；涉及 `model_catalog;provider_model_bindings`；AI运行记录见跨服务契约。字段及索引见SQL，不另建重复权威账本。

## 6 业务规则与状态约束
一个model_id绑定一个供应商；同(provider_id,upstream_model_id,upstream_revision)唯一；模型标识不可变，升级新建版本而非覆盖历史请求。DRAFT不得成为学生可选模型。

## 7 AI、算法与费用
登记模型不发外部请求，0学生YC；AI管理助手可提出草稿但无执行权限。

## 8 权限、故障与恢复

## 共用契约（此功能强制引用）
- 读权限与对象环境校验先于数据访问；所有写入口从认证主体推导操作者，禁止请求体指定actor。生产部署与测试部署使用不同数据库、Vault身份及供应商账户；同一实例不混用环境。
- POST携带 Idempotency-Key（16–128字符）；变更请求使用 expected_version。相同key+相同规范化请求哈希返回原结果；异体返回409。已审批的payload、target、环境、版本、期限与hash绑定，申请者不得自审。
- 申请型返回202及change_id，非执行成功；执行型探测返回202及probe_id。读接口明确显示UNKNOWN/STALE，不把缺失值当0。
- 设计采用 R2/R3既有 approval/outbox/idempotency/audit；内部服务鉴权、任务租约、fencing、限流和安全日志不得省略。模型不得执行这些管理工具。


## 9 可执行验收场景
| 测试ID | Given/When | Then |
|---|---|---|
| MOD-01-T01 | 新模型有效 | 201，catalog与binding同事务提交且状态DRAFT |
| MOD-01-T02 | catalog重复或binding重复 | 409，事务回滚无孤儿行 |
| MOD-01-T03 | 调用学生 /models | 不返回DRAFT；直接指定该ID同样拒绝 |

验收证据：实际HTTP响应、测试数据库断言、脱敏审计、mock provider调用次数及账本差异。当前L1候选，所有上述业务测试均未执行。
