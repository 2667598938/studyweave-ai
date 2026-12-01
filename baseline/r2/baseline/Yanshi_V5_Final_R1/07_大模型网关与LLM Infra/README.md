# 07 · 大模型网关与LLM Infra

## 模型接入清单与生命周期
候选供应商：OpenAI/GPT、Anthropic/Claude、Google/Gemini、DeepSeek、Qwen、豆包、Kimi、GLM、MiniMax、Grok及合法自部署模型。只上线实际具备区域、商用、数据处理授权的版本；名单与价格不是当前事实。模型状态DRAFT→QUALIFIED→TESTING→ACTIVE→DEGRADED/DISABLED→RETIRED；记录能力、上下文、工具、多模态、SSE、输入/输出/缓存/推理价格版本、并发、限流、地区。密钥引用专用secret store，日志脱敏。
路由流程：用户锁定/自动→能力过滤→授权→预算→健康→评测质量→成本排序→预占→调用；不得静默换高价。接口适配器统一 `stream(request)`、`cancel()`、`normalize_usage()`、`health()`，usage未知需对账。SSE事件含run_id、seq、type、data、terminal；重连按last_event_id重放，取消需验证供应商结算。
