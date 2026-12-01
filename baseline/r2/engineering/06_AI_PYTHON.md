# Python AI、Agent及混合智能执行

## 模块结构
```
yanshi-ai/app/
  api/                  # FastAPI routers, auth middleware
  gateway/              # provider adapters, capability, prices, usage
  hybrid/               # rules, slots, classifier, policy, dispatcher
  runtime/              # run state, steps, checkpoints, cancel, SSE
  tools/                # schemas, handlers, MCP adapter
  context/              # page context, consent, prompt registry
  rag/                  # BM25, embedding, RRF, reranker, citation
  memory/               # structured state, provenance, TTL, deletion
  teaching/             # learning strategy, hint, lesson composition
  trust/                # claim, verifier, evidence, release gate
  algorithms/           # BKT, FSRS adapter, CP-SAT, simulation
  evals/                # datasets, baselines, reproducibility
  persistence/          # SQLAlchemy, migrations, repositories
  workers/              # durable jobs, provider reconciliation
```
FastAPI/Pydantic候选；async IO只在真正异步的SDK/驱动中使用，CPU仿真、OCR、模型推理进入有界worker；禁止async route执行无限阻塞计算。Python仅写yanshi_ai，自身持久化模型调用与Agent状态，Java负责业务数据和额度权威。模型适配 `generate/stream/capabilities/normalize_usage/health`，不同供应商工具与reasoning字段独立处理，统一输出公开content、tool_call、usage、error、done。能力、版本和合法商用经逐个验证才上架；不承诺全部市场模型。

## 本地优先路由
输入含 message、page_context、mode、selected_model、authorization、max_yc。先服务端验证身份/ACL、考试锁、隐私模式，再规则→轻量分类/槽位→域外检测。已知意图如 `learning.duration` 直接调用Java，并渲染模板，`provider_calls=0, charged_yc=0`。低置信只读请求可追问或按授权转云；写操作缺参数一律追问，严禁猜测对象。AUTO选符合能力/预算的模型；SELECTED仅复杂任务用所选模型；LOCAL_ONLY连外部Embedding、OCR、Reranker、审查器都禁用。明确请求进一步分析时仍需授权。选择模型不等于承诺实际调用；回执记录 route、reason、actual_model、external_calls、YC。第三方数据传输最小化，用户撤回后下一步停止。

## Agent状态机与恢复
Run: CREATED→ROUTING→WAITING_AUTH/WAITING_CONFIRM→RUNNING→VERIFYING→SUCCEEDED/FAILED/CANCELLED/UNKNOWN。Step: PENDING→CLAIMED→EXECUTING→SUCCEEDED/FAILED/UNKNOWN。每步key唯一，lease+fence；工具调用记录args_hash、幂等key、结果回执。状态落库后再推SSE，禁止只保存在内存。模型请求发生网络超时且供应商未提供确定幂等/状态查询时设UNKNOWN；不盲重发，不盲释放预占；先对账。取消只阻止后续操作，已发生usage如实结算。模型提出工具调用不代表授权：Schema检查→ACL→风险分级→必要预览确认→业务事务→回执→模型可见结果。高风险确认绑定用户、动作、参数hash、版本、nonce、过期时间，模型不能替用户确认。

ToolSpec字段：key、version、input_schema、output_schema、required_scopes、risk、side_effect、idempotency、timeout_ms、max_payload、exam_policy、data_scope、executor。内部工具命名空间 learning/plan/knowledge/math/control/notes/admissions/billing/ui；读取时长、查任务、绘图走local；计划提交、删除、公开共享走确认；付款不由Agent执行。MCP只是工具接入适配层，外部工具需来源审查、ACL和超时，不绕过Core。UI动作白名单 navigate/highlight/render_component/set_experiment_params/preview_form；拒绝任意JS、HTML、SQL及未知路由。

## RAG、记忆与上下文
五个检索空间：正式七科知识、产品规则、个人授权资料、官方院校情报、教学策略。导入保存source+version+locator+hash；分块保留公式、表、标题和页码，语义索引可删除重建；检索前过滤授权、学科、考纲年、发布状态，召回后再次核验ACL。BM25+向量HNSW（候选）、RRF融合、cross-encoder rerank，按任务选择；证据不足追问/标未知。Claim关联真实source引用，不能编造页码。私有文档不进入共享缓存。上下文构建按规则、用户目标、学情、页面、任务、记忆、证据分层，设token预算，截断先移除不相关记录；不传真实密钥、全量数据库、独立测验答案。记忆分工作/情景/语义/学情/流程；用户确认与AI推测分开，来源、时间、授权可见可撤回，删除需传播到索引和缓存。跨模型共享结构化状态，不复制供应商私有推理。

## 教学可信度
生成候选→拆分可见声明/推导→按学科调用验证器→证据关联→PASS/FAIL/UNKNOWN/NA分项→发布门。数学使用SymPy且显式域/假设，随机反例能证伪不能证明；408使用沙箱参考实现与边界属性测试；控制工程使用python-control/SciPy双实现或已知解析样例；英语用原文证据、词典和rubric；政治核官方来源、年份与术语。多模型审查只作辅助，不以一致性替代证明。关键结论先验证后流式发送；草稿不得标正式答案。不能验证时展示限制、替代经审讲义或提交人工。正式知识/题库/场景必须人工审核。错误事故关联答案版本、源、派生卡片、受影响用户，撤回、通知、回归。平台必要质量核验不扣用户YC。

## 模型计费
调用前请求Core预算授权和reservation，最大输出、工具步数及任务deadline受控；调用后按供应商互斥usage记录 raw_input/cache_read/cache_write/output/reasoning（仅在独立计费时）及其他项，Core用锁定价重算YC。平台任务单独费用归属，不偷偷扣用户。无授权或余额不足提供local替代。禁止把供应商超额转成负余额。每个run在事件和账单中关联同一request_id、reservation_id、price_version，定时对账UNKNOWN。模型失败、断连、取消均需明确费用状态。
