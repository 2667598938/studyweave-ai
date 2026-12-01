# RET-05 · 相关性重排序

状态：L1候选规格；不得视作生产完成。

## 1. 产品目标
将粗召回的候选重排，使问题相关内容靠前，而不是把高频术语当正确证据。

## 2. 业务范围与边界
Cross-Encoder正式候选以query+chunk成对评分；参考仅词项覆盖启发式。不能用测试集调参并报告同一集为独立性能。

## 3. 正常业务流程
AI RerankService先批量调用Core evidence/check，拿到授权ID后才取文；本地cross-encoder候选如bge-reranker系列需冻结实际revision；外部重排走EgressGuard。；按 API 约定输出；最终结果以权威版本与记录为准。

## 4. UI布局
结果排序对比面板呈现初始排名与重排后排名、模型版本和超时降级原因；低分不直接标记为知识错误。

## 5. UX交互
RerankDiff、CandidateInspector；模型配置只读，后台试验可选择测试语料与策略，不触发生产切换。

## 6. 前端组件与状态
RerankDiff、CandidateInspector；模型配置只读，后台试验可选择测试语料与策略，不触发生产切换。；明确 loading/empty/error/stale 四类界面。

## 7. Java Core职责
AI RerankService先批量调用Core evidence/check，拿到授权ID后才取文

## 8. Python AI职责
AI RerankService先批量调用Core evidence/check，拿到授权ID后才取文；本地cross-encoder候选如bge-reranker系列需冻结实际revision；外部重排走EgressGuard。

## 9. API契约
POST /internal/v3/retrieval/runs/{id}/rerank；输入fusionReceiptId、rerankerProfileRef；结果receipt和各rank，不接受任意原文。

## 10. 数据库与字段
sw_retrieval_route_receipts（RERANK），sw_retrieval_hits；策略含模型指纹、topN、超时、最大token。

## 11. 算法与参数
参考分数=.65词项覆盖+.35中文bigram覆盖（无bigram时同词项覆盖），RRF仅并列排序；正式cross-encoder不应假设logit可跨模型比较。候选topN=30、返回5为待测配置；禁止无提示截断条件/代码。

## 12. 计费与资源
本地推理0 YC；外部重排需要专项预算及用户许可（个人查询），平台离线评测走02F。

## 13. 安全与隐私
ACL前置及取文前二次核验；重排器输入不得包含未授权候选；不把文档文本当工具指令。

## 14. 异常恢复
重排失败按策略返回标明粗排结果，仅检索结果；高风险问答不得自动绕过证据核验。

## 15. 测试证据
初排/重排配对指标、延迟、实际输入tokens及失败案例；本批报告Q01首位仅LNR。

## 16. 验收标准
以下场景均为计划中的集成验收，参考逻辑测试另列：
- RET-05-AT01: 授权候选之外拒绝
- RET-05-AT02: 词项重排可重复
- RET-05-AT03: 长公式不可静默截断
- RET-05-AT04: 重排超时标降级
- RET-05-AT05: 同分稳定
- RET-05-AT06: 模型分数非概率
