# TRU-07 独立发布门与可信交互

## 1. 目标
独立发布门与可信交互是可信教学链的独立能力，服务可独立验证的学习，而非以生成量评价效果。

## 2. 范围与边界
PASS全且当前有效才RELEASED，FAIL拒绝、UNKNOWN拒识、BLOCKED不返回材料；sandbox不得生产发布。

## 3. 用户与交互流程
AI固定回执manifest；Core原子检查身份、考试、epoch、draftHash、obligationsHash、renderHash、全部check及资格，CAS发布；GET与citation重复授权。

## 4. UI布局
学生端仅显示经发布的答案卡、证据按钮和适用范围；校验中只有进度；不足显示补充条件，不显示失败草稿。

## 5. UX反馈
PASS全且当前有效才RELEASED，FAIL拒绝、UNKNOWN拒识、BLOCKED不返回材料；sandbox不得生产发布。 对用户区分不可用、需补条件、待核验和错误；不得将失败当已完成。

## 6. 前端
VerifiedAnswer、AnswerStatus、CitationDisclosure；禁止前端自行标记可信。

## 7. 服务
AI ReceiptAssembler；Core TeachingReleaseGate 与 ArtifactReader；02E质量资格；02F策略头审批。

## 8. API
POST /internal/v3/teaching/deliveries/{id}/decision；GET delivery；POST /v3/teaching/deliveries/{id}/cancel。详细请求/回执参见contracts/openapi.yaml；真实身份不由请求body自报。

## 9. 数据
sw_teaching_deliveries、sw_teaching_policy_versions/heads；验证绑定表。

## 10. 事务与不变量
PASS全且当前有效才RELEASED，FAIL拒绝、UNKNOWN拒识、BLOCKED不返回材料；sandbox不得生产发布。 冻结输入和回执；见INTEGRATION的锁序、幂等和权限线性化。

## 11. 算法与AI
不以模型一致性、置信度或检索分数代替学科验证；不能宣称任意输出100%正确。

## 12. 成本及调用
必需核验不设付费特权；已外呼的真实成本仍按原许可结算，未调用不虚记。

## 13. 安全
PASS全且当前有效才RELEASED，FAIL拒绝、UNKNOWN拒识、BLOCKED不返回材料；sandbox不得生产发布。 未核验的资料和输出不能越权或直接作为已发布教学事实。

## 14. 异常恢复
AI固定回执manifest；Core原子检查身份、考试、epoch、draftHash、obligationsHash、renderHash、全部check及资格，CAS发布；GET与citation重复授权。 超时不视作PASS；失败保留原因与版本，重新执行需符合幂等和授权条件。

## 15. 测试证据
参考程序只覆盖特定离线样例；以下验收均需正式服务集成。

## 16. 验收标准
- TRU-07-AT01：超时 → 超时回执UNKNOWN，不产生artifact。NOT_RUN。
- TRU-07-AT02：缺回执 → 少一项必须核验则ABSTAINED。NOT_RUN。
- TRU-07-AT03：回执hash错 → 签名或inputHash不一致拒绝。NOT_RUN。
- TRU-07-AT04：撤回竞态 → 撤回epoch变化发布CAS失败。NOT_RUN。
- TRU-07-AT05：旧policy → 旧或sandbox策略不得发布。NOT_RUN。
- TRU-07-AT06：重复提交 → 同一decision仅一次发布，无重复Outbox。NOT_RUN。
