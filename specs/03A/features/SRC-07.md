# SRC-07 · 考纲来源与年度版本治理

状态：L1候选工程设计；未实现生产业务。

## 1. 产品需求

数一数二、英一英二共享知识，但考试范围不同；控制工程还与具体院校和考试代码有关。政治材料尤其需要年度更新。

## 2. 功能边界

建立考纲快照版本和逐知识点范围映射，不在03A虚构具体考纲或抓取真实题库。公共知识stable_code跨年稳定；考纲适用范围可变化。官方来源的权威性与版权许可是两种判断。

## 3. UI视觉规格

知识CMS「考纲与范围」：考试年、科目、院校、考试代码四级筛选；中央变更对比表新增/删除/措辞变化/待确认，右侧官方来源、公告日期及适用条件。学生U07显示范围状态和来源时间，不把缺失标成不考。

## 4. UX与业务操作路径

登记官方候选→授权及快照审核→编辑映射草稿→人工比对新旧考纲→学科审核→审批发布完整版本→通知03后续知识计划服务。上一年度仍可查询，但必须显示年度标签。

## 5. 前端实现

SyllabusVersionSelector、ScopeDiffTable、MappingEditor、OfficialSourceBadge；props scopeKey, revision, rows；emit compare, updateDraft, requestPublish。不同院校/年份禁止混成单一控制工程标签。

## 6. 后端实现

SyllabusReleaseService→ScopeMappingValidator→ScopeDiffService；保留R2 syllabus_mappings作为当前投影，不作为历史版本源。发布事务原子更新版本头与投影；大版本可先构建不可见shadow projection，再切换读取指针，需后续迁移确认。

## 7. API接口

kgCreateSyllabusDraft、kgGetSyllabusDiff、kgSubmitSyllabusPublish、kgGetSyllabusRelease；读端既有知识目录须解析明确scope版本。

## 8. 数据库

kg_syllabus_releases、kg_syllabus_release_items，稳定scope_key，current head通过kg_syllabus_heads；原syllabus_mappings唯一约束不能保留多个历史版本，故历史放新表。

## 9. 业务规则与事务

范围枚举 INCLUDED/EXCLUDED/UNCERTAIN；缺失默认UNCERTAIN。共享知识节点不因考纲删除而删除。控制工程必须有院校及考试代码，公共统考使用明确公共scope标记；不同方向/招生单位必要时scope增加维度，不能假装全国通用。

## 10. AI融合

AI可提出变化候选，不可自动认定官方变更；涉及原文外呼必须单独授权。

## 11. 算法与性能

按knowledge_id集合及语义范围字段做确定性diff，O(n+m)；文字变更由人工核对证据，官方发布时间、获取时间、适用考试年分开。

## 12. 计费

平台维护成本；本地diff不扣学生YC；订阅通知不需要大模型。

## 13. 权限与安全

只有学科编辑与独立审核者可发布；源失效则该版本显示不可验证并禁止以其自动生成计划。

## 14. 失败与恢复

新版本审核失败保留原版本（仍有效时），不能回退到撤回的旧来源；通知重复按scope/version去重；学生已有计划不静默修改。

## 15. 验收测试

|ID|场景|操作|预期|
|---|---|---|---|
|SRC-07-T01|数二范围|数一有概率映射|不自动继承概率|
|SRC-07-T02|控制院校不同|同科目不同exam_code|隔离映射|
|SRC-07-T03|缺失官方信息|无范围记录|显示UNCERTAIN|
|SRC-07-T04|考试年不同|2027与2028资料|不混用|
|SRC-07-T05|重复发布|同scope版本|不产生重复通知|
|SRC-07-T06|官方源失效|现行版本依赖撤回|不可验证，计划建议暂停|

## 16. 交付证据

提交前端实际截图及交互测试、后端请求/响应、SQL迁移与事务测试日志、权限拒绝证据、异常恢复记录。参考策略测试不能替代这些真实验收。以本功能全部测试编号逐项回填证据路径，不允许只写“已完成”。
