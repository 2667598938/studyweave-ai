# STR-01 · SSE流式通信、断线重连与背压

状态：L1候选实施规范。依赖：SCH-02,RES-02,02C。所有发布前置依赖必须通过，不得用Mock冒充真实服务。

## 1. 目标与角色
学生及Owner助手；可靠展示AI、实验、工具及计费事件。

## 2. 功能边界
SSE是传输，不代表模型重新执行；只向本run授权主体开放；不泄露模型私有推理。

## 3. 交互主流程
创建run→返回run_id→订阅SSE→持久化seq事件→客户端去重→断线Last-Event-ID补拉→终态快照；慢客户端断开重连。

## 4. UI布局及状态
回答区区分生成中、核验中、已核验片段、部分失败、费用对账；停止按钮及重连状态；屏幕阅读器节流宣读。

## 5. 前端组件与事件
RunStreamClient(runId,cursor,abortSignal); StreamMessage; VerificationBanner; UsageChip；事件按seq去重、检测gap，不能用浏览器EventSource任意传token。

## 6. 后端服务
RunEventWriter事务锁run或seq行，写run_events后广播；SSE endpoint认证、分页重放；客户端fetch流支持Authorization或同源HttpOnly会话；Nginx关闭该路由缓冲。

## 7. API
GET /ai/runs/{run_id}/events (复用, SSE); GET /ai/runs/{run_id}/snapshot; POST /ai/runs/{run_id}/cancel (复用)

## 8. 数据实体
run_events,agent_runs；agent_runs row lock for sequence allocation；消息正文按已有权限存储

## 9. 业务规则与安全
序列号单调，持久化先于发送；heartbeat无seq；保留期后返回cursor_expired并取snapshot；不执行模型重发；错误流结束不代表账本终结；未核验关键知识不直接流给用户。

## 10. 算法及性能
候选心跳15s、单连接缓冲128事件或256KiB、事件批量≤16KiB、保留7天；按实际SLO调整；慢消费者断开不丢权威事件。

## 11. 计费
断线重连免费；原调用按实际用量结算；UI最终YC仅来自02C ledger，不信任stream字节计数。

## 12. 独立验收用例
- STR-01-T01: 重复事件只展示一次。状态 NOT_RUN。
- STR-01-T02: 断线续传不新增调用。状态 NOT_RUN。
- STR-01-T03: 权限变更断开。状态 NOT_RUN。
- STR-01-T04: 超保留期取快照。状态 NOT_RUN。
- STR-01-T05: 慢客户端断开恢复。状态 NOT_RUN。
- STR-01-T06: 取消后费用未知正确呈现。状态 NOT_RUN。

## 13. 失败与恢复
序列号单调，持久化先于发送；heartbeat无seq；保留期后返回cursor_expired并取snapshot；不执行模型重发；错误流结束不代表账本终结；未核验关键知识不直接流给用户。 操作失败保持原授权边界，使用对应run/request/job ID查询权威状态；错误处理不得增加未授权外呼。

## 14. 数据与隐私
run_events,agent_runs；agent_runs row lock for sequence allocation；消息正文按已有权限存储；跨服务只传必要字段及引用，不向Owner展示学生原文；审计保留版本和reason code。

## 15. 视觉及无障碍验收
回答区区分生成中、核验中、已核验片段、部分失败、费用对账；停止按钮及重连状态；屏幕阅读器节流宣读。 键盘可操作、焦点恢复、颜色之外有文字、错误可读；须在1440×900、1280×800、390×844实际渲染检查。

## 16. 开发与证据
按共享 INTEGRATION.md、API契约及DDL实现；提交时给出代码SHA、迁移日志、真实测试与截图。暂未编写生产代码或执行上述验收。
