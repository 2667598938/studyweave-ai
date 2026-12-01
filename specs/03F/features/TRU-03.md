# TRU-03 来源定位、引用准确性与充分性

## 1. 目标
来源定位、引用准确性与充分性是可信教学链的独立能力，服务可独立验证的学习，而非以生成量评价效果。

## 2. 范围与边界
来源有效不等于支持；支持不等于正确；所有required support通过才进入学科验证。

## 3. 用户与交互流程
按03C证据门受控取文，重新计算chunkHash/quoteHash；多段证据不伪造连续区间；联合条件必须齐全；冲突转人工。

## 4. UI布局
证据审查页：原文和候选结论并排、支持片段高亮，显示版本/有效日期，部分支持与冲突分别展示。

## 5. UX反馈
来源有效不等于支持；支持不等于正确；所有required support通过才进入学科验证。 对用户区分不可用、需补条件、待核验和错误；不得将失败当已完成。

## 6. 前端
EvidenceDrawer、QuoteSpan、ConflictBanner、CitationLink；查看源重新授权，禁止输出存储URL。

## 7. 服务
AI CitationResolver与SupportChecker；Core原文访问再授权；NLI仅辅助，固定任务可用审核过的精确support manifest。

## 8. API
GET /v3/teaching/deliveries/{id}/citations/{citationId}。详细请求/回执参见contracts/openapi.yaml；真实身份不由请求body自报。

## 9. 数据
sw_teaching_claim_evidence；复用03B parse_blocks、03C evidence/check、03D evidence_sets。

## 10. 事务与不变量
来源有效不等于支持；支持不等于正确；所有required support通过才进入学科验证。 冻结输入和回执；见INTEGRATION的锁序、幂等和权限线性化。

## 11. 算法与AI
使用Unicode CP半开区间，保留cell/公式结构，验证版本和原文定位；复杂跨页由03B补齐。

## 12. 成本及调用
外部蕴涵评审需独立授权；无权限时不返回证据ID或片段。

## 13. 安全
来源有效不等于支持；支持不等于正确；所有required support通过才进入学科验证。 未核验的资料和输出不能越权或直接作为已发布教学事实。

## 14. 异常恢复
按03C证据门受控取文，重新计算chunkHash/quoteHash；多段证据不伪造连续区间；联合条件必须齐全；冲突转人工。 超时不视作PASS；失败保留原因与版本，重新执行需符合幂等和授权条件。

## 15. 测试证据
参考程序只覆盖特定离线样例；以下验收均需正式服务集成。

## 16. 验收标准
- TRU-03-AT01：伪造quote → 原文逐字符不符拒绝。NOT_RUN。
- TRU-03-AT02：错hash → chunk/quote hash不一致拒绝。NOT_RUN。
- TRU-03-AT03：错epoch → 旧epoch阻断且不泄露标识。NOT_RUN。
- TRU-03-AT04：部分联合证据 → 任一required span缺失则UNKNOWN。NOT_RUN。
- TRU-03-AT05：冲突源 → 冲突不能凭检索分数决断，人工复核。NOT_RUN。
- TRU-03-AT06：越界定位 → CP区间或cell非法拒绝。NOT_RUN。
