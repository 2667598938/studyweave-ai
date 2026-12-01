# 09 · Agent、MCP与生成式UI

## 工具调用安全协议
所有工具声明输入输出JSON Schema、风险、权限、超时、幂等、预算、审计。只读搜索/计算低风险；创建草稿可撤销；计划提交、删除、公开分享、资金类高风险明确确认；资金操作必须走正式支付流程，不允许模型自动购买。确认绑定user_id、resource_id、version、canonical_args_hash、expires_at、nonce；消费nonce与业务事务原子。若模型输出指令与文档冲突，文档仅为不可信数据。MCP服务同一授权门。Agent不能直接SQL写库或执行任意代码。
## 示例：用户请求调整明日计划
读取授权计划与错题证据→CP-SAT生成候选→独立校验→显示前后差异、耗时和费用→用户明确确认→Java CAS提交→Outbox事件→审计。若旧版本已变化返回409，重算并重新确认。无明确确认只保留草稿；不将问号/含糊答复当同意。
## 生成式UI示例
```json
{"schema_version":"1.0","component_id":"control.step_response","props":{"zeta":0.5,"omega_n":2},"allowed_actions":["change_parameter","reset"],"run_id":"demo","fallback":"标准二阶系统响应说明"}
```
静态注册的Vue组件执行本地纯计算，涉及写入或再次付费的动作需服务器校验。
