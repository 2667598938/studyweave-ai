# TRUST · 教学可信度引擎与内容质量治理
归属 P04–08/P10/P12–13/P19/P29/P32–34；P0。可信度是验证范围，不是模型自报概率。不能保证开放问答100%正确。

## 八层治理
来源登记→结构化知识基线→权限/年度过滤的混合RAG→候选答案→确定性工具→独立审查→发布决策→纠错回归。来源等级S官方、A权威教材、B可信授权课程、C开源笔记、D AI草稿、E未知；分开记录内容正确性与版权许可。教材约定冲突保留条件与版本。考纲、政治时政及院校情报必须带年份、来源快照与适用范围，不用模型记忆冒充当前官方信息。

## 关键声明验证与输出
候选回答解析为 claims[]：claim_id、text、type(definition/formula/computation/step/citation/pedagogy)、knowledge_version、assumptions、evidence_refs、required_checks。证据引用绑定文档版本和段落位置；检索前ACL、检索后ACL再验；声明与证据支持度可用NLI辅助，不替代审核。步骤记录input_expr、rule_id、output_expr、domain、conditions，核验变换前后及前提，不获取模型私有推理。验证结果每维 PASS/FAIL/UNKNOWN/NOT_APPLICABLE，带验证器版本、输入哈希、证据、覆盖范围。不能以随机点相等证明全域恒等，不能以多个LLM一致证明正确。
决策：已知错误/来源冲突阻断，有限次数重生成并重验；必要验证UNKNOWN时明确条件、提供已审核相关知识或请补充题目，不发布确定性结论；开放式英语/政治用rubric和证据、标注辅助评价，公开课程需人工审。关键答案缓冲验证后显示，非关键进度/说明可以流式。V4人工/V3程序/V2来源/V1模型/V0未知只是证据类别，UI分维显示而非单一排名。

## 学科验证矩阵
|学科|工具与规则|最小反例/测试|
|---|---|---|
|数学|SymPy符号计算，变量假设、定义域、极限方向；SciPy数值交叉；矩阵秩、概率归一；必要人工证明|sqrt(x²)=abs(x)；除以零、分段边界、洛必达前提、积分常数|
|408|参考算法、属性测试、已知状态机、隔离代码沙箱、复杂度解释|空输入、重复键、溢出、栈空、Cache冲突、TCP简化模型边界|
|控制|python-control/SciPy、解析解、极点/稳定性、时频一致性；明确连续/离散、单位|ζ=0/1/大于1；不稳定系统、奇异矩阵、步长误差、饱和|
|英语|原文证据定位、词典/语料许可、句法标注、评分量表|多义词、否定、代词指代、多个合理译法，人工复核|
|政治|官方原文与年度考纲、时间线、理论概念适用、材料引用|过期时政、错年错引、混用教材约定；人工审核主观评分|
Z3、Lean、PRM、形式化证明仅进阶研究，不宣称自动证明全部考题。沙箱无网络、只读文件系统、资源/时间/输出限制、独立非特权执行，非法代码安全终止。

## 发布与纠错
DRAFT→VALIDATING→REVIEWING→APPROVED→PUBLISHED→DEPRECATED/WITHDRAWN；审核拒绝回DRAFT并保留版本；发布事务写版本与outbox，索引只读已发布有效版本。所有审核含 reviewer、scope、source_version、check_results、timestamp。发现错误冻结版本、记录事故等级、定位依赖知识/题目/卡片/AI答案/受影响用户，人工确认后撤回或修复、通知及安排必要复测，不无声篡改学习证据。用户报告保留原答案版本并允许申诉。服务恢复时检查缓存/索引失效；历史引用显示已撤回。

## 评测与发布门槛
Yanshi-EduBench按考试类型、难度、题型、错误前提、推导、引用、OCR、考纲映射分层；候选5000条(408 1000/数一800/数二600/控制600/英一600/英二600/政治800)，共享题去重，非已建数据。先小规模审核样本，独立测试集不参与Prompt调优或训练，记录来源许可。比较原模型、Prompt、RAG、RAG+工具、多模型审查、完整验证；辅助渐隐用真实学习者实验。报告n、置信区间、拒答覆盖、答案/步骤/引用正确率、错误放行率=错误候选被发布/错误候选总数、误拒绝率=正确候选被拒/正确候选总数、延迟、成本；必要按风险报告coverage-risk曲线。候选目标客观基础99%、计算98%、步骤98%、引用99%（必须用独立样本验证，不作为保证），正式知识来源及审核记录全覆盖；已知严重错误回归不得放行。阈值不能通过拒绝全部回答达成。

## 验证路由与成本
已审核基础知识直接引用/单模型；标准计算使用确定性工具；复杂推导按需多模型独立解答与证据；正式公开内容完整验证+人审。平台承担必要质量复核和自身错误修正，用户主动要求额外研究按公开预算授权。限制重试、总调用和验证时延；超时标UNKNOWN，不能假PASS。

## 数据/API
verification_runs(id,answer_version,policy_version,status,trace_id), claims(id,run_id,type,assumptions,evidence_refs), check_results(claim_id,validator_version,status,scope,artifact_ref), content_reviews(version_id,reviewer,decision), incidents(id,source_version,severity,status), impact_refs(incident_id,resource_id)。Java拥有审核发布/工单，Python拥有候选检查产物。GET /answers/{id}/verification返回可公开证据摘要；POST /feedback/content-errors提交错误；后台POST /content/{version}/withdraw需审核权限。原始调试记录脱敏。

## 强制验收
TRUST-T01 错公式反例拦截；T02 正确答案但错误中间步骤拦截；T03 假引用/不支持引用/错考纲拒绝；T04 未知验证不变PASS；T05 多模型一致但工具反例优先；T06 审核版本与发布版本一致；T07 错误撤回传播索引与缓存；T08 受影响用户通知及重测保留历史；T09 验证前不流出关键错误；T10 独立样本报告覆盖与误拒绝；T11 供应商超时安全降级；T12 公开内容许可缺失不可发布。
