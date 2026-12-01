# MOD-02 · 模型能力探测

**需求来源**：R3 Batch01 O11-F02；R2 P09/P12/P25/P26/P32相关约束。以下详细设计为本轮新增候选实施决策，不代表已实现。

## 1 产品目标与边界
逐项验证模型是否支持基础文本、流式输出、结构化输出、工具调用和图片理解。未测能力保持UNKNOWN；此操作不代替准确率评测、价格验证或商业上架。

## 2 页面与交互（布局、反馈、状态）
模型详情能力矩阵行显示声明值、实测PASS/FAIL/UNKNOWN、探测时间、测试集版本、费用。选中要测试的能力，预览最大平台预算，启动后按项显示结果；没有全部通过标识，除非所有选中项实测通过。
视觉继承R3 OwnerShell：主内容最大可用宽度、自适应表格、蓝色主操作、危险动作红色且配文字，14px正文/12px辅助、48px表格行；窄屏抽屉全屏，表格允许横向滚动，明确焦点返回。加载、空、失败、权限不足、版本冲突均展示实际状态。

## 3 前端组件与状态
ModelProbePanel props {modelId,version,capabilities,platformBudgetId}；emit started(probeId)；CapabilityMatrix 仅展示记录的证据。流式中断、JSON不合法、错误工具参数分别显示失败；对不支持的输入类型允许NOT_SUPPORTED。

## 4 后端服务与事务
Core验证供应商授权覆盖测试、候选或active凭据PASS、预算上限、模型草稿绑定；Python逐项用固定合成测试：text检查最小输出；stream检查事件顺序和完成标记；json解析schema；tool返回结构化调用但不执行业务工具；vision使用授权测试图。每项独立计量，超预算立即停止后续探测。记录测试集hash、adapter版本、实际模型标识和凭据版本。
服务入口：`ModelCapabilityProbeService`；权限：`owner.model.probe`。

## 5 接口与数据实体
`POST /owner/models/{model_id}/probes`，请求schema `ModelProbeRequest`（见 contracts/openapi.yaml）。数据所有权 Core；涉及 `provider_probe_runs`；AI运行记录见跨服务契约。字段及索引见SQL，不另建重复权威账本。

## 6 业务规则与状态约束
能力证据必须与当前模型版本、adapter、endpoint、测试集一致；结果分PASS/FAIL/UNKNOWN/NOT_SUPPORTED，不能把供应商宣传内容标为PASS。模型状态仍DRAFT，发布门下一批实施。

## 7 AI、算法与费用
真实探测仅使用平台预算，学生YC不变；工具探测无业务副作用。

## 8 权限、故障与恢复

## 共用契约（此功能强制引用）
- 读权限与对象环境校验先于数据访问；所有写入口从认证主体推导操作者，禁止请求体指定actor。生产部署与测试部署使用不同数据库、Vault身份及供应商账户；同一实例不混用环境。
- POST携带 Idempotency-Key（16–128字符）；变更请求使用 expected_version。相同key+相同规范化请求哈希返回原结果；异体返回409。已审批的payload、target、环境、版本、期限与hash绑定，申请者不得自审。
- 申请型返回202及change_id，非执行成功；执行型探测返回202及probe_id。读接口明确显示UNKNOWN/STALE，不把缺失值当0。
- 设计采用 R2/R3既有 approval/outbox/idempotency/audit；内部服务鉴权、任务租约、fencing、限流和安全日志不得省略。模型不得执行这些管理工具。


## 9 可执行验收场景
| 测试ID | Given/When | Then |
|---|---|---|
| MOD-02-T01 | 五种能力在mock供应商均正常 | 每项有独立证据；模型仍DRAFT |
| MOD-02-T02 | 工具参数不符合schema或流式缺结束 | 对应项FAIL/UNKNOWN，不产生真实工具执行 |
| MOD-02-T03 | 预算不足或模型版本已变化 | 拒绝新探测或中止剩余项；旧记录保留但不当当前证据 |

验收证据：实际HTTP响应、测试数据库断言、脱敏审计、mock provider调用次数及账本差异。当前L1候选，所有上述业务测试均未执行。
