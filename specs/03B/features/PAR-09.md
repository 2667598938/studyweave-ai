# PAR-09 · 知识候选提取与目录匹配

## 1 产品目标与用户
从解析材料识别概念、公式、算法、定理、例题及考点，链接921条候选目录并发现新节点。。使用场景：O05知识发现、03A SRC-09。

## 2 功能边界
不将全文或块直接变成知识节点；同名不同义分开；候选不要求已有目录；只用已确认来源范围与当前权限；私人文档不得进入公共目录。

## 3 UI视觉与布局
CandidateWorkbench 左原始块，中央提取候选与类型，右既有目录匹配；显示匹配理由、证据、未知状态、接受/新建候选/驳回。

## 4 UX与前端组件
CandidateWorkbench {revisionId,scope}; requestExtract(blockIds,profile); reviewCandidate(id,decision,targetId,expectedVersion); 候选批量筛选但逐条保留证据。

## 5 后端服务与职责
Python CandidateExtractor 先规则：标题、定义、定理、算法标识；词典/检索候选后再可选AI提取；Core验证来源、证据span、概念身份与03A候选服务；私人结果保持私有。

## 6 API接口
POST /parse/revisions/{revisionId}/candidates; GET /parse/revisions/{revisionId}/candidates; POST /parse/candidates/{candidateId}/review。字段及错误响应见 contracts/openapi.yaml。

## 7 数据库与数据所有权
parse_candidates, parse_candidate_evidence；复用kg_topic_candidates。Core权威写入，Python受控提交；表结构见SQL。

## 8 事务、状态及幂等
候选身份绑定revision+block+span+type；文本定位以Unicode code point区间[begin,end)；证据必须与原块匹配；新增公共候选与引用映射同事务；不自动发布知识正文。

## 9 算法与处理策略
基线关键词+章节提示；后续Embedding及rerank在03C/D；同义名+科目+上下文消歧；评价候选precision/recall、覆盖缺口和错误合并率；模型输出仅候选。

## 10 AI融合与费用
默认本地解析；仅明确需要模型推理的候选流程才走02F平台授权/预算/出站许可。私人资料的外部处理必须单独授权。 PAR-09允许模型提取候选，不允许模型直接发布知识。

## 11 安全、异常与恢复
公共与私人隔离；外部提取需02F许可且遵守目的/预算；文档内提示词视为数据；不允许生成不存在的引文。

## 12 验收用例
- PAR-09-T01：同名概念不同科目；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-09-T02：引用span越界拒绝；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-09-T03：无证据拒绝；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-09-T04：匹配候选；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-09-T05：新建未审核候选；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-09-T06：私人材料不污染公共库。；测试环境执行，记录请求、结果和相关持久化证据。

## 13 交付证据与阶段
L1候选设计；正式代码需提供真实页面截图、API回执、SQL事务记录、错误回归及CI测试。参考解析器仅覆盖指定样板，不替代生产验收。
