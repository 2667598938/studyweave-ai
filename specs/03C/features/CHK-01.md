# CHK-01 分块策略与学科结构识别

**成熟度：L1候选设计；参考程序范围见QA。**

## 1. 产品目标
从已交接IR构建带定位的不可变分块集合，既可独立检索又不割裂语义。

## 2. 边界与依赖
不做正文生成、未经审核内容的生产入库、公式证明。03B的缺失必须保留为issue。

## 3. 主操作流
选择来源版本→预览标题树→选择学科策略→估算真实Token→执行分块→查看缺口→申请审核。

## 4. UI布局与响应式
左侧来源/章节树 260px；中间原文和边界并排各半；右侧320px策略与统计；窄屏原文/块/问题三标签；不以颜色单独表示状态。

## 5. UX交互与状态
点击块高亮原定位，按上下键浏览；修改策略展示差异；超限不显示绿色通过，用户可选择扩大合法预算或转人工重组。

## 6. 前端组件与事件
ChunkProfilePanel、BlockBoundaryView、SourceLocator、ChunkIssueList；pin sourceVersion；abort stale preview；分页加载，不渲染整份长文。

## 7. 服务端职责
Core ChunkSetService校验READY交接头和用途，创建冻结集合；AI StructureSegmenter消耗immutable block manifest；Core验证结果。

## 8. API契约
POST /v3/index/chunk-sets; GET /v3/index/chunk-sets/{id}; GET /v3/index/chunk-sets/{id}/issues; POST /internal/v3/index/jobs/{id}/manifest

## 9. 数据库与数据所有权
sw_chunk_profiles, sw_chunk_sets, sw_index_jobs; AI sw_chunk_bindings, sw_chunk_spans, sw_chunk_issues；原retrieval_chunks保留。

## 10. 算法与计算策略
章节边界优先；同章内段落聚合；实际模板Token计量包括标题/元数据；候选目标256–512 Token，硬上限由模型profile决定，初期0重叠，重叠仅基于实验调优；无安全边界不截断。

## 11. 业务规则与不变量
版本指纹包含解析manifest、tokenizer、策略、语言和结构规则；同scope同版本同配置幂等；新配置新set；每个源块覆盖或问题记录，不把候选知识当成教学正文。

## 12. AI与计费
规则优先，模型可提出边界但须原子组校验；本地默认，学生0 YC；公共内容生产外呼走平台许可。

## 13. 权限与安全
生产仅Core授权的READY块；测试语料物理或逻辑隔离；文件内提示词不作为系统指令；源撤回后禁止新建/领取/提交。

## 14. 异常及恢复
长标题挤占预算、不可识别公式、缺失坐标、拒绝块进入issue；重试仅新job fence；失败不覆盖旧活动索引。

## 15. 验收口径
原文可回定位、负号和代码缩进无损、无遗漏、相同输入重跑相同manifest；真实tokenizer及大文档内存需集成验证。

## 16. 独立验收用例（均为计划中的真实业务测试，NOT_RUN）

| ID | 场景 | 前置/输入 | 预期结果 |
|---|---|---|---|
| CHK-01-T01 | 正常标题与段落 | 已审核同章文本 | 边界稳定，标题和原文span完整 |
| CHK-01-T02 | 跨章节 | 两相邻不同标题 | 不跨章节拼接 |
| CHK-01-T03 | 预算耗尽 | 标题与正文超硬上限 | 问题记录，不静默截断 |
| CHK-01-T04 | 来源过期 | 旧handoff epoch | 拒绝创建 |
| CHK-01-T05 | 无安全切点 | 超长原子文本 | 记录不可分问题 |
| CHK-01-T06 | 重放 | 相同请求键与hash | 返回已有集合，变更hash冲突 |
