# RET-08 · 检索评测与后台运营

状态：L1候选规格；不得视作生产完成。

## 1. 产品目标
对同一冻结语料和查询标注比较各路召回、融合、重排及证据门，保留失败证据。

## 2. 业务范围与边界
03H正式Benchmark之前只做小型作者标注实验。按题族与来源分割，标注grade 0/1/2；正样本排序指标与无充分证据的候选误接纳分别报告；不把小样本指标当生产质量。

## 3. 正常业务流程
AI EvaluationRunner执行相同授权语料、查询、topK和路由条件；Core登记实验配置与报告hash；真实供应商成本需要预算许可。；按 API 约定输出；最终结果以权威版本与记录为准。

## 4. UI布局
所有者质量页显示语料规模、查询数、策略版本、指标、错误案例和评测状态；支持科目过滤、可追溯查询详情、下载报告；未知指标显示未测。

## 5. UX交互
EvaluationMatrix、FailureInspector、ThresholdLab；阈值实验仅在开发/验证集调参，不改变冻结测试。

## 6. 前端组件与状态
EvaluationMatrix、FailureInspector、ThresholdLab；阈值实验仅在开发/验证集调参，不改变冻结测试。；明确 loading/empty/error/stale 四类界面。

## 7. Java Core职责
AI EvaluationRunner执行相同授权语料、查询、topK和路由条件

## 8. Python AI职责
AI EvaluationRunner执行相同授权语料、查询、topK和路由条件；Core登记实验配置与报告hash；真实供应商成本需要预算许可。

## 9. API契约
POST /v3/retrieval/evaluations；GET /v3/retrieval/evaluations/{id}；评测创建绑定corpus/qrels/policy hashes；报告不可变。

## 10. 数据库与字段
sw_retrieval_eval_runs；继承02E评测规范，正式运行应连接02E实验ID，不创建第二套质量资格权威。

## 11. 算法与参数
Recall@K充分证据比例，MRR@K首个充分证据倒数，nDCG@K graded gain=2^grade−1；无充分证据查询不进入排序宏平均，单列拒绝诊断。测量真实服务P95要固定并发、缓存、硬件和样本量；本批不报告服务延迟。

## 12. 计费与资源
离线本地0 YC，真实模型评测计平台费用。

## 13. 安全与隐私
评测数据独立存放，不用私人笔记做公共数据集；人工双审、冻结测试与权限探针纳入03H。

## 14. 异常恢复
无标注→UNKNOWN而非0；报告不完整不能用于生产；版本变化需重新评测。

## 15. 测试证据
完整逐查询结果、配置hash、测试日志及失败分析。

## 16. 验收标准
以下场景均为计划中的集成验收，参考逻辑测试另列：
- RET-08-AT01: 指标公式手算
- RET-08-AT02: 无充分答案排除宏平均
- RET-08-AT03: 标注ID存在
- RET-08-AT04: 查询集冻结
- RET-08-AT05: 重复运行一致
- RET-08-AT06: 小样本不发布质量资格
