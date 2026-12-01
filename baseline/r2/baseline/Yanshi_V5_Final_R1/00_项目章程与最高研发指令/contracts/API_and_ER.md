# 候选接口与数据实体

非最终OpenAPI，实际字段、鉴权与迁移需P00后签核。内部接口采用服务身份、最小权限与审计。统一错误400/401/403/404/409/422/429/503，含code、message、request_id；资金操作不得仅凭HTTP成功认定结算。

|方法|路径|语义|工作包|
|---|---|---|---|
|get|/knowledge/{id}|读取已授权知识版本|P04|
|post|/knowledge/{id}/publish|审核发布|P05|
|post|/attempts|提交独立作答|P08|
|post|/plans/preview|生成约束计划草稿|P18|
|post|/plans/{id}/commit|确认后CAS提交|P18|
|post|/sync/push|幂等同步写入|P20|
|get|/sync/pull|按cursor增量读取|P20|
|get|/models|已上线模型和价格版本|P09|
|post|/ai/runs|发起模型任务|P09|
|get|/ai/runs/{id}/events|SSE事件流|P09|
|post|/ai/runs/{id}/cancel|取消任务|P12|
|post|/agent/runs/{id}/approve|绑定参数的授权|P12|
|post|/internal/quota/reserve|原子预占|P26|
|post|/internal/quota/settle|实际结算|P26|
|post|/internal/quota/release|已核实释放|P26|
|get|/quota/balance|查看批次余额|P25|
|post|/orders|创建商品订单|P25|
|post|/payments/wechat/notify|验签回调|P25|
|post|/refunds|退款申请|P25|
|get|/admissions|院校官方情报|P21|

## 逻辑实体关键字段（非完整DDL）
|实体|字段|
|---|---|
|`users`|id, status, version|
|`knowledge_points`|id, subject_id|
|`knowledge_versions`|id, knowledge_id, version, review_status|
|`source_registry`|id, url, license, source_version|
|`learning_attempts`|id, user_id, question_version, assisted, correct|
|`mastery_states`|user_id, knowledge_id, model_version, evidence_cutoff|
|`plans`|id, user_id, version|
|`sync_ops`|user_id, client_op_id, base_version|
|`orders`|id, user_id, amount_minor, status|
|`payments`|id, order_id, provider_trade_id, status|
|`quota_grants`|id, user_id, issued, available, reserved, consumed, expired, revoked, expires_at|
|`quota_reservations`|id, request_id, price_version, status, max_yc|
|`quota_ledger`|id, reservation_id, grant_id, delta, kind, idempotency_key|
|`model_price_versions`|id, model_id, input_rate, output_rate, cache_rate|
|`model_calls`|id, request_id, model_id, usage_status|
|`agent_runs`|id, user_id, status, budget|
|`agent_steps`|id, run_id, step_key, lease_until, status|
|`approvals`|id, run_id, args_hash, nonce, expires_at|
|`outbox`|id, event_type, aggregate_id, payload, created_at|

唯一约束：sync_ops(user_id,client_op_id)、payments(provider_trade_id)、quota_reservations(request_id)、quota_ledger(idempotency_key)、agent_steps(run_id,step_key)、approvals(nonce)。所有用户资源服务端校验所有权。
