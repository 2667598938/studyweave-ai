# USG-01 · 供应商用量归一化与证据

**状态：L1 候选详细设计；不是已实现软件。**

## 归属与权限
O12/O15；P09/P26/P29；internal.billing.usage

## 产品目标与功能边界
防止推理、缓存、输入输出字段包含关系导致双重计费；区分可信账单和模型自报。

## 视觉设计与布局
/owner/o12/usage-evidence；左侧脱敏原始字段摘要，右侧归一化行、计价单位、映射版本、异常原因；学生只看本次用量，不看供应商合同或其他人。

## 交互流程与UX
AI适配器接收最终usage→验证响应绑定request/provider_request_id→按签约映射归一化→保存证据hash→发送Core验证回执；不完整则UNKNOWN。

## 前端组件与状态契约
UsageBreakdown props normalizedItems, evidenceState, tariff; emits explain。EvidenceInspector 仅管理授权可用；0与缺失采用不同文案。

## 后端领域服务
UsageNormalizerRegistry 按provider+adapter+normalizer_version选择；Core UsageEvidenceVerifier 校验身份、payload、claim、价格版本、计量完整性与可计费上界。

## 数据库实体与数据所有权
AI model_calls.raw_usage 沿用；Core billing_usage_evidence、billing_usage_lines；只保留计费必要字段与hash，原始证据加密受限存储引用。

## API接口契约
POST /internal/billing/usage-evidence；GET /owner/o12/usage-evidence/{id}。

## 业务规则与算法
若input_total已含cache read/write则扣除后得uncached；若output_total包含reasoning则扣除reasoning后得visible；没有独立计价推理时不拆。不同供应商必须明确映射，禁止通用猜测。

## AI融合与执行边界
不得让LLM从文本回复猜测token；流式临时计数仅用于UI估算，最终usage未知则不结算。

## 计费与成本
用户YC按批准零售费率；采购按原币成本价；两套计算独立。额外搜索/图片计价以明确证据为准。

## 安全权限
内部证据不可由用户提交；证据hash冲突进入隔离；日志不记录用户提示词、音频原文或密钥。

## 异常与恢复
缺final usage、负数、字段重叠矛盾、版本不匹配、未知维度、流中断都进入UNKNOWN或证据冲突。

## 验收测试
含缓存/推理的总量拆分、独立推理、负数拒绝、缺字段拒绝、重复证据、冲突证据。

## 具体接口映射
- `POST /internal/billing/usage-evidence` — `c02_recordUsage`
- `GET /owner/o12/usage-evidence/{id}` — `c02_getEvidence`

## 实施与交付
依据 contracts/INTEGRATION.md 固定锁序、计量语义及状态；使用本功能对应的 OpenAPI schema、SQL及下列验收记录。开发时提交实际组件文件、领域服务、迁移、自动化测试、渲染截图和运行日志；没有运行证据不得提升L级。

## 验收用例明细（待真实执行）

| ID | 场景 | 输入/条件 | 期望结果 |
|---|---|---|---|
|USG-01-T01|包含式归一化|input100 cache20+10 output50 reasoning15|70/20/10/35/15|
|USG-01-T02|独立推理|fixture明确reasoning额外计费|不从已独立output扣除|
|USG-01-T03|缺final|stream断开且无最终usage|UNKNOWN保留预占|
|USG-01-T04|矛盾字段|cache总数大于input|拒绝验证|
|USG-01-T05|重放证据|同request同hash重复|返回原证据ID|
|USG-01-T06|冲突证据|不同final hash|对账，不改终态|
