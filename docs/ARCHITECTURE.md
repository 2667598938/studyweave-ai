# 总体技术架构

> 候选目标架构，并非当前运行拓扑。优先模块化单体 + 独立AI服务，不为简历无条件增加中间件。

```mermaid
flowchart TB
  UI[Vue3 / TS · 学生端、教师端、Owner Console] --> EDGE[Nginx / HTTPS / API]
  EDGE --> CORE[Java Core · Spring Boot]
  EDGE --> AI[Python AI · FastAPI]
  CORE --> DB[(MySQL Core)]
  CORE --> REDIS[(Redis · 限流 / 缓存 / Streams)]
  CORE --> OUT[Outbox / Inbox]
  AI --> AIDB[(MySQL AI)]
  AI --> ROUTE[Hybrid Router]
  ROUTE --> LOCAL[规则 / 学科计算 / 本地模型]
  ROUTE --> GATE[Core 权威准入 / 双重预算]
  GATE --> EGRESS[统一受控模型出口]
  EGRESS --> PROVIDERS[已接入模型供应商]
  AI --> RAG[RAG · 混合检索 / 图谱 / 记忆]
  RAG --> INDEX[(全文与向量索引)]
  CORE --> OBJ[(对象存储)]
  AI --> TRUST[教学验证 / Agent / GenUI]
  OUT --> AI
  CORE --> OBS[OpenTelemetry / Prometheus / Grafana]
  AI --> OBS
```

## 1. 前端
Vue3 + TypeScript + Vite + Pinia，IndexedDB/PWA离线候选。路由及组件分层，独立Design System。SVG/Canvas/Worker/KaTeX为基础，GSAP、JSXGraph、Three.js、ECharts按真实场景选用。实验计算与渲染分离，确定性trace、单步、回退、倍速、降级。GenUI只允许注册组件和受控动作，不允许模型执行任意JS。

## 2. Java Core
身份、权限、学习计划、计时、知识内容发布、测验、错题、权益、订单、额度、预算、审批、Outbox、数据同步。单一权威写入者；事务边界清晰，MySQL为权威，Redis仅作容量及缓存控制。额度预占、结算、释放及UNKNOWN对账；禁盲重试和超扣。业务幂等、CAS、版本、审计和事件。

## 3. Python AI
模型网关、上下文、工具注册、Agent状态机、RAG、记忆、教学可信引擎、学科计算与算法、LLMOps、知识处理Worker。02D运行时设计、02F统一出站与平台预算为跨模块依赖。公开资料知识生产与私人资料索引严格隔离；权限必须在检索及生成前再核验。

## 4. 数据与算法
MySQL分域权威、Redis、对象存储、向量与全文检索。分块与索引先做可复现基线；BM25、dense、RRF、reranker逐步验证。候选算法BKT、FSRS、CP-SAT、IRT、轻量意图分类及LoRA等；先进技术只有实证价值时启用。Kafka/Flink/ClickHouse/K8s等不是一期硬依赖。

## 5. 所有者后台
独立角色和路由，统一控制面覆盖24个初始模块。监控与分析不直接写入业务表；高风险变更走独立审批，紧急限制走同步权威阻断，恢复重新审核。所有者不能篡改历史账本、越权访问私有笔记或查看明文供应商密钥。

## 6. 质量与部署
GitHub Actions、JUnit、Testcontainers、Pytest、Playwright、k6候选；Docker Compose起步，监控、备份、恢复演练、回滚和安全审计。SQL、OpenAPI、事件版本需合并验证；不能将单批静态检查当作集成测试。生产数据、密钥、用户资料禁止提交Git。
