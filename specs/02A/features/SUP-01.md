# SUP-01 · 登记供应商

**需求来源**：R3 Batch01 O11-F01；R2 P09/P12/P25/P26/P32相关约束。以下详细设计为本轮新增候选实施决策，不代表已实现。

## 1 产品目标与边界
所有者或AI运营登记一个平台签约供应商。只生成不可调度的草稿；不开放任意代理地址，不创建学生可见模型。

## 2 页面与交互（布局、反馈、状态）
供应商列表顶部「登记供应商」进入右侧宽480px抽屉。表单从上至下：供应商标识、显示名称、适配器类型、已审核端点配置ID。下方只显示环境和当前准入状态；主按钮「保存草稿」，不写「启用」。列表列为名称、适配器、商业授权、凭据状态、模型数量、更新时间。
视觉继承R3 OwnerShell：主内容最大可用宽度、自适应表格、蓝色主操作、危险动作红色且配文字，14px正文/12px辅助、48px表格行；窄屏抽屉全屏，表格允许横向滚动，明确焦点返回。加载、空、失败、权限不足、版本冲突均展示实际状态。

## 3 前端组件与状态
ProviderCreateDrawer：props {environment, endpointOptions}；emit submitted(providerId), close；ProviderList 使用 queryKey [env,provider,cursor,filter]。标识校验通过才提交，保存时锁定提交按钮，409保留输入并提示已有供应商；关闭脏表单需确认。

## 4 后端服务与事务
Core Controller→校验主体环境、adapter及endpoint profile→事务插入 registry 与审计、幂等记录。endpoint profile 只能引用运维审核后的固定 HTTPS host、端口及路径前缀；运行端禁跟随重定向，DNS及出口规则拒绝内网、metadata及未知域。供应商标识一旦创建不可修改；变更显示名称或适配器绑定另立后续功能。
服务入口：`ProviderRegistrationService`；权限：`owner.provider.create`。

## 5 接口与数据实体
`POST /owner/providers`，请求schema `CreateProvider`（见 contracts/openapi.yaml）。数据所有权 Core；涉及 `provider_registry`；AI运行记录见跨服务契约。字段及索引见SQL，不另建重复权威账本。

## 6 业务规则与状态约束
provider_key 在同一部署库唯一；adapter_key 与受版本控制的适配器注册表匹配；endpoint_profile_id 不接收任意 URL。创建返回 DRAFT，未填商业授权和凭据不算健康。

## 7 AI、算法与费用
供应商注册为本地管理操作，不调用云端模型，不扣学生YC；无AI工具执行权限。

## 8 权限、故障与恢复

## 共用契约（此功能强制引用）
- 读权限与对象环境校验先于数据访问；所有写入口从认证主体推导操作者，禁止请求体指定actor。生产部署与测试部署使用不同数据库、Vault身份及供应商账户；同一实例不混用环境。
- POST携带 Idempotency-Key（16–128字符）；变更请求使用 expected_version。相同key+相同规范化请求哈希返回原结果；异体返回409。已审批的payload、target、环境、版本、期限与hash绑定，申请者不得自审。
- 申请型返回202及change_id，非执行成功；执行型探测返回202及probe_id。读接口明确显示UNKNOWN/STALE，不把缺失值当0。
- 设计采用 R2/R3既有 approval/outbox/idempotency/audit；内部服务鉴权、任务租约、fencing、限流和安全日志不得省略。模型不得执行这些管理工具。


## 9 可执行验收场景
| 测试ID | Given/When | Then |
|---|---|---|
| SUP-01-T01 | 有效的三项标识和已登记端点 | 201，registry 仅一行，商业授权未核验；无网关请求 |
| SUP-01-T02 | 同标识不同幂等键并发创建 | 恰好一个201，另一个409，不产生第二条供应商 |
| SUP-01-T03 | 未登记端点或跨环境引用 | 422/403，数据库无新增记录，出口调用为0 |

验收证据：实际HTTP响应、测试数据库断言、脱敏审计、mock provider调用次数及账本差异。当前L1候选，所有上述业务测试均未执行。
