# RET-06 · 证据候选过滤与上下文组装

状态：L1候选规格；不得视作生产完成。

## 1. 产品目标
拒绝不相关候选和无充分答案问题，把原文证据和必要条件交给03F，而不是直接生成答案。

## 2. 业务范围与边界
候选相关≠证据充分；保留grade1部分支持与grade2充分支持的评测差异。知识原子组不拆开；父级扩展需重新授权并在预算内。

## 3. 正常业务流程
Core evidence/check和read-snapshot；AI ContextAssembler验证spans、chunk hash、原子组、当前源epoch与权限。准备上下文后外部发送前由02B/02F最后授权复核。；按 API 约定输出；最终结果以权威版本与记录为准。

## 4. UI布局
用户看到无充分资料时给出补充问题或查找其他已授权范围的入口；证据抽屉展示来源、版本、页码、可定位片段；不得显示假引用。

## 5. UX交互
EvidenceDrawer、InsufficientEvidence、ContextBudgetMeter；点击引用重新获取授权，不缓存私人片段到公共浏览器。

## 6. 前端组件与状态
EvidenceDrawer、InsufficientEvidence、ContextBudgetMeter；点击引用重新获取授权，不缓存私人片段到公共浏览器。；明确 loading/empty/error/stale 四类界面。

## 7. Java Core职责
Core evidence/check和read-snapshot

## 8. Python AI职责
Core evidence/check和read-snapshot；AI ContextAssembler验证spans、chunk hash、原子组、当前源epoch与权限。准备上下文后外部发送前由02B/02F最后授权复核。

## 9. API契约
POST /internal/v3/retrieval/runs/{id}/evidence；EvidenceRequest→EvidenceView；返回候选引用与状态，不授予生成许可；03F另行做claim-level验证。

## 10. 数据库与字段
sw_retrieval_evidence_sets及run_ref；存哈希、受控对象引用、决定原因；复用sw_chunk_spans和03A血缘。

## 11. 算法与参数
先相关性过滤、去重复，再按任务覆盖与预算组装；参考阈值.35只作为候选筛选。证据可得性、相关性、事实充分性、答案审核分四个状态。无匹配为INSUFFICIENT，权威故障为BLOCKED。

## 12. 计费与资源
本地0 YC，后续外部生成要独立报价/许可；不得把检索阈值当允许收费或发送私人资料的依据。

## 13. 安全与隐私
所有候选最终ACL、epoch和活动头重验；过期快照拒绝；不能从缓存回退到被撤回旧内容。

## 14. 异常恢复
部分支持→明确缺口；原子组超预算→拒绝或换合适方案；撤回时从证据集合移除并标旧结果不可用于生成。

## 15. 测试证据
无答案查询、部分支持、撤回竞态、来源定位、Token预算测试。

## 16. 验收标准
以下场景均为计划中的集成验收，参考逻辑测试另列：
- RET-06-AT01: 零相关拒绝
- RET-06-AT02: 只有部分支持不发布
- RET-06-AT03: 原子组超预算
- RET-06-AT04: 最终权威不可达
- RET-06-AT05: 撤回候选消失
- RET-06-AT06: 父块扩展重新授权
