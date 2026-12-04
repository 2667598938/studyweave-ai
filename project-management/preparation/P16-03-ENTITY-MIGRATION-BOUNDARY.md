# P16-03 实体身份与迁移候选
[S7历史表与候选实体归并](P16-03-ENTITY-AUTHORITY-CANDIDATES.csv) 240历史Core/AI声明+108变更行，107不同候选身份，其中51映射已有实体、56新身份，合计296。不是实际数据库表数或最终DDL。[108变更原行](P16-03-ENTITY-CHANGE-TRACE.csv)保留源文件和原扫描结论。来源S7/06 (ff96c814016e7a807a7c4a246ad8afe10a55d7d9)、09 (f4974030bf3e6c99ab62faf673d8f791f4335d2e)。
## 特定处置
1. execution_consents是历史EXTEND错名，唯一目标billing_consents；保留原主键、唯一约束及预算/ONCE/TASK/step_limit/consent_hash，旧initial_quote_id及budget_id不得随意改nullable。新执行报价绑定先设计类型/外键和历史回填；本地零价不得虚造预算或模型。02F工作授权独立，不进入学生同意表。
2. learning_attempts保留一表身份；S5评分、曝光、证据与S6 assignment关联两份变更并存，逐字段类型、旧读写兼容及真实回填再冻。不得生成第二次成绩或复习证据。
3. 统一release_heads是清单协调，不能覆盖域内版本、即时安全水位/撤权/墓碑；支付、YC、供应商成本、工作执行分别真实，非相互抵销。身份和会话仅经现行主体权威迁移，不将旧owner users FK冒充已核管理主体。
## MySQL8迁移门
M0真实环境只读盘点SHOW CREATE TABLE、information_schema、数据分布、索引/约束名和大小写、版本；核对原02B DROP CHECK实际名称及02C注释ALTER/UNIQUE不是执行。M1明确域owner/写handler和每个列的精确类型、单位、null/default、枚举、FK、unique、CHECK、版本与删除策略，区分数据库内外域引用。M2 expand可兼容字段、旧客户端读投影，分批幂等回填，缺历史证据标UNKNOWN并隔离，绝不补假事实。M3同水位对账、验证无重复及孤儿、迁移前后真实权限、双连接竞争、故障重跑；添加必要约束后切换唯一写路径，回退不复活旧权威或删除历史。M4隔离MySQL重复安装、升级、备份恢复和回滚演练，签核后方可退役旧路径。不得对生产运行。
每实体需完整列字典、主/外键/索引及事务路径；当前仅身份和原变更对账，既有S5/S6与P8–15新增逻辑候选尚需逐字段消歧，不能把296当最终范围。S7-B02/B04/B06/B10保持OPEN、实际NOT_RUN。A0原预检范围不变。
