# SCH-01 · 多级限流与Token Bucket

状态：L1候选实施规范。依赖：CTX-01,02C。所有发布前置依赖必须通过，不得用Mock冒充真实服务。

## 1. 目标与角色
平台运营、模型网关；限制每用户/模型/供应商请求和Token峰值。

## 2. 功能边界
请求速率、token上界速率、并发槽是不同约束；Redis为容量闸门非账本。

## 3. 交互主流程
确定模型和上界→检查用户/供应商/模型bucket→原子扣速率→请求并发槽→再走Core reserve/permit；失败返回等待建议。

## 4. UI布局及状态
Owner限流配置表列范围、RPM/TPM、burst、并发上限及配置版本；AI界面显示排队或重试时间，不自动换模型。

## 5. 前端组件与事件
LimitPolicyTable, BucketSimulator, RateLimitNotice；秒/分钟单位清晰，服务端返回retry_after_ms；禁止客户端自行循环刷新。

## 6. 后端服务
RateLimiter使用Redis Lua同一hash tag分片实现单次bucket组原子检查与扣减；全局用户跨分片限制由独立入口限流，不能声称全局原子；Redis不可用外部新调用fail-closed。

## 7. API
GET/POST /owner/o12/limit-policies; POST /owner/o12/limit-policies/{policy_id}/activation-requests; GET /owner/o12/scheduler/metrics

## 8. 数据实体
route_limit_policy_versions；route_policy_heads；Redis rate:{scope}:...；不增加余额表

## 9. 业务规则与安全
使用Redis TIME及整数微单位；时钟倒退不补token；容量不足不部分扣；限流消耗不因失败自动返还；并发通过唯一lease；策略改版不重置满桶。

## 10. 算法及性能
令牌桶 refill=min(cap,old+floor(elapsed*rate))；保留分数余量；retry_after=max(ceil(deficit/rate))；配置0视为停用，区分硬拒绝。

## 11. 计费
速率桶不是YC预占；排队/限流失败不得扣学生YC；已预占未领取须02C no_send释放。

## 12. 独立验收用例
- SCH-01-T01: 两桶一满一空不部分扣。状态 NOT_RUN。
- SCH-01-T02: 并发竞争不负数。状态 NOT_RUN。
- SCH-01-T03: 时钟倒退。状态 NOT_RUN。
- SCH-01-T04: Redis故障不外呼。状态 NOT_RUN。
- SCH-01-T05: 策略切换不瞬间补满。状态 NOT_RUN。
- SCH-01-T06: 超大请求拒绝。状态 NOT_RUN。

## 13. 失败与恢复
使用Redis TIME及整数微单位；时钟倒退不补token；容量不足不部分扣；限流消耗不因失败自动返还；并发通过唯一lease；策略改版不重置满桶。 操作失败保持原授权边界，使用对应run/request/job ID查询权威状态；错误处理不得增加未授权外呼。

## 14. 数据与隐私
route_limit_policy_versions；route_policy_heads；Redis rate:{scope}:...；不增加余额表；跨服务只传必要字段及引用，不向Owner展示学生原文；审计保留版本和reason code。

## 15. 视觉及无障碍验收
Owner限流配置表列范围、RPM/TPM、burst、并发上限及配置版本；AI界面显示排队或重试时间，不自动换模型。 键盘可操作、焦点恢复、颜色之外有文字、错误可读；须在1440×900、1280×800、390×844实际渲染检查。

## 16. 开发与证据
按共享 INTEGRATION.md、API契约及DDL实现；提交时给出代码SHA、迁移日志、真实测试与截图。暂未编写生产代码或执行上述验收。
