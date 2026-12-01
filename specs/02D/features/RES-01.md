# RES-01 · 供应商熔断、健康检查及半开恢复

状态：L1候选实施规范。依赖：02A,02B,SCH-01。所有发布前置依赖必须通过，不得用Mock冒充真实服务。

## 1. 目标与角色
平台运营、AI网关；隔离异常供应商或模型，不将局部故障放大。

## 2. 功能边界
独立于02B发布状态；熔断只能收紧可用性，不能自行恢复已BLOCKED模型。

## 3. 交互主流程
统计可归因失败→达到窗口阈值OPEN→冷却→有限HALF_OPEN探测→成功关闭/失败重开；授权过期仍禁止。

## 4. UI布局及状态
Owner健康页展示Circuit状态、窗口分母、失败率、最后错误、下次探测时间；学生只显示服务暂不可用及可选路径。

## 5. 前端组件与事件
CircuitStatusPanel(scope,state,sampleSize); HealthTimeline; ProbeRequestDrawer；未知数据用“无样本”。

## 6. 后端服务
CircuitBreakerService；权威运行时状态存Core，失败样本从已认证回执聚合；许可issue/claim额外复查circuit；半开探测使用02A合成预算或后续平台许可，不用用户私密数据。

## 7. API
GET /owner/o12/circuits; POST /owner/o12/circuits/{circuit_id}/open; POST /owner/o12/circuits/{circuit_id}/probe-requests

## 8. 数据实体
route_circuit_states,route_circuit_observations；02A probe jobs、02B release controls

## 9. 业务规则与安全
CLOSED→OPEN→HALF_OPEN→CLOSED/OPEN；CAS version防并发探测；用户取消、参数校验、用户余额不足不计供应商失败；OPEN后阻止新领取；成功样本不足不自动关闭。

## 10. 算法及性能
候选窗口60s、min20、故障率50%、冷却30s、半开1个并发/3个连续成功；均待压测；429按来源单独统计，平台限流不算供应商失败。

## 11. 计费
探测使用平台预算且受授权范围；生产平台许可未完成则仅隔离测试。

## 12. 独立验收用例
- RES-01-T01: 低样本不熔断。状态 NOT_RUN。
- RES-01-T02: 达阈值开启。状态 NOT_RUN。
- RES-01-T03: 冷却前拒绝探测。状态 NOT_RUN。
- RES-01-T04: 半开仅有限探测。状态 NOT_RUN。
- RES-01-T05: 失败重开。状态 NOT_RUN。
- RES-01-T06: 已BLOCKED不能自动恢复。状态 NOT_RUN。

## 13. 失败与恢复
CLOSED→OPEN→HALF_OPEN→CLOSED/OPEN；CAS version防并发探测；用户取消、参数校验、用户余额不足不计供应商失败；OPEN后阻止新领取；成功样本不足不自动关闭。 操作失败保持原授权边界，使用对应run/request/job ID查询权威状态；错误处理不得增加未授权外呼。

## 14. 数据与隐私
route_circuit_states,route_circuit_observations；02A probe jobs、02B release controls；跨服务只传必要字段及引用，不向Owner展示学生原文；审计保留版本和reason code。

## 15. 视觉及无障碍验收
Owner健康页展示Circuit状态、窗口分母、失败率、最后错误、下次探测时间；学生只显示服务暂不可用及可选路径。 键盘可操作、焦点恢复、颜色之外有文字、错误可读；须在1440×900、1280×800、390×844实际渲染检查。

## 16. 开发与证据
按共享 INTEGRATION.md、API契约及DDL实现；提交时给出代码SHA、迁移日志、真实测试与截图。暂未编写生产代码或执行上述验收。
