# 跨批整合、状态、事务与阻断项

## 数据所有权与接口
R2 documents仍是个人资料权威身份，03A kg_source_snapshots是公共来源快照。parse_preflights绑定且仅绑定其一，不直接接受客户端对象键；PRIVATE绑定documents.version、sha256与不可变对象引用。R2没有个人历史对象快照表：若存储未保证不可变版本，禁止创建解析作业。03G必须补齐个人版本保留、ACL epoch与删除传播，不得依赖文件名。私人版本epoch需要权威单调控制，目前未实现。03A当前权威epoch与用途检查不得旁路；公开通用知识候选发现仍不受具体原文授权阻断。

Core拥有解析job、unit、revision、block、candidate及handoff权威数据。Python worker只处理对象和提交受控manifest；不直接跨库写表。profile登记由部署迁移或后续审批命令完成，暂无完整后台配置CRUD。内网用mTLS+短期工作负载身份，scope绑定任务，不能只相信TLS连接。未实现的02F审批与外呼依赖继续阻断生产外部AI。

## 状态及流程
job QUEUED→RUNNING→REVIEW→HANDED_OFF；失败到FAILED，可重试指定失败单元；CANCEL_REQUESTED→CANCELLED，撤回到BLOCKED。unit QUEUED→LEASED→DONE/FAILED/CANCELLED；到期旧租约无权提交，重试fence递增。job锁→unit锁→检查source epoch；所有操作采用统一锁顺序，撤回锁冲突时需要重新验证epoch。终态提交和Outbox同事务，通知幂等。job创建时生成冻结的unit计划；未知时先探测，未冻结不报告百分比。已完成单元不可重写，重解析创建新job。

unit commit的stagedObjectRef为服务端签发的临时上传引用（不得客户端任意路径）；Core校验真实hash、大小、Block schema、单元身份和fence。DONE必须有完整manifest；FAILED可提交小型错误证据，不作为成功单元。源对象在DB提交前不可更换；崩溃后孤儿对象经保留期清理；引用对象先核验活跃依赖。外部任务的UNKNOWN在02F对账完成前不得重试；03B本地任务才允许普通重试。

## 文档IR与定位
Block按revision内ordinal唯一；reference hash为本地Python canonical json，生产选定跨语言canonical方式（例如RFC8785兼容测试），不可把未统一编码当等价哈希。PDF locator为未旋转CropBox坐标pt，page从0开始；UI用旋转及缩放矩阵，阅读次序字段ordinal独立。DOCX定位part+body_index；HTML当前候选定位为清洗后element_index+固定解析器版本，生产需补原DOM路径映射；Markdown行区间0-based、end exclusive；Unicode证据span使用code point，JS UTF-16需转换。PDF复杂多栏、公式符号、图示及DOCX合并表格需额外定位结构，当前Schema基础版不支持所有复合定位（例如跨页表格cell证据）；正式支持前禁止声称已恢复。图像预处理变换、细粒度OCR token、OMML转换原始证据及复杂表格cell定位扩展仍需后续契约评审。

编辑为追加不可变revision、重新校验hash及复核状态，不能原地修改旧块。EditRequest内replacement的hash/ordinal/locator由服务重新计算并校验，不能信任客户端；不得修改源定位来伪造证据。审核流程在公共CMS走02F动作注册（PARSE_HANDOFF候选），PRIVATE本人确认；严重缺失不得交接。候选review只登记03A候选或匹配，不能直接改变knowledge_points权威内容。跨revision evidence必须拒绝；新旧目录映射保存独立历史。

## 与03C索引对接
Handoff scope_hash = 规范化的来源逻辑身份+解析profile用途族（不含版本）；同scope只有一个活动头。指针更新需CAS并同时写事件 ParseRevisionReady {scopeHash, revisionId, manifestHash, sourceEpoch, version}，后续索引事件含同一版本。索引worker仅消费READY且当前有效的版本；每次读取再次校验权威权限。源撤回不等缓存清理完成才阻断；旧来源、旧版本、已删除资料拒绝。事件消费者采用R2 outbox/inbox；本批未实现生产事件注册与删除传播。

## 关键未完成
1. 03A来源权限、03G个人版本及02F审批尚需真实实现；本批不能绕开。
2. API只包含解析工作流，尚缺分页稳定快照、profile配置CRUD、独立审批读接口、批量审核及专门OCR rerun接口；PAR-06/07/08的UI交互目前仅设计，复杂定位和质量标注需扩展，不能宣称接口已全部覆盖。
3. SQL外键不能证明跨行身份一致、lease过期、版本CAS或证据区间；需MySQL事务集成测试、锁顺序审计、真实对象存储原子可见性与故障注入。
4. 参考脚本不加固，不接不可信输入；没有实际OCR、多栏、合并表格、公式识别、模型提取或正式考纲覆盖。03B不改变03A的921概念候选与1146范围映射。
