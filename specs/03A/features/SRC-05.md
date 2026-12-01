# SRC-05 · 不可变来源快照与隔离存储

状态：L1候选工程设计；未实现生产业务。

## 1. 产品需求

RAG引用必须能定位原始版本，而非永远指向随时变化的网页。下载成功也不等于文档安全、正确或已授权使用。

## 2. 功能边界

只处理字节级保存与来源定位；03B负责实际PDF/Word/OCR解析，03C负责分块索引。每次新快照先隔离，完成安全扫描及授权范围复核才能进入下一阶段。不同资源相同hash也分别登记权利。

## 3. UI视觉规格

来源详情「版本」：左侧版本列表（日期、commit/ETag、hash前缀、字节数），右侧显示精确定位、授权版本、安全扫描状态与差异摘要；原文预览仅在有权限和隔离检查通过时提供安全渲染，不提供任意HTML。撤回显示红色文字+状态，不删除审计元数据。

## 4. UX与业务操作路径

Worker写临时对象→校验大小/类型/hash→对象持久化到不可变隔离命名空间→Core原子写source_registry与kg_source_snapshots→扫描回执→人工确认版本范围→标记READY或BLOCKED。对象存储非事务，DB提交失败留可清理孤儿；READY不表示发布。

## 5. 前端实现

SnapshotTimeline、SnapshotMetaPanel、ScanStatus、RightsScopeCompare；props snapshot, rightsRevision, scanEvidence；emit compare, requestReview, retryScan。默认不渲染文件正文。

## 6. 后端实现

SnapshotCommitService→ObjectReceiptVerifier→SourceRegistryRepository；ScanResultHandler验证对象hash与扫描版本，RightsGate再次核验。既有source_registry rights_status仅迁移兼容投影，不作授权。

## 7. API接口

kgCommitSnapshot、kgListSnapshots、kgRecordScan、kgSubmitSnapshotReview；kgSubmitSnapshotReview接02F固定命令KG_SNAPSHOT_READY。

## 8. 数据库

kg_source_snapshots.source_id FK source_registry，source_item_id、capture_rights_revision_id、object_key、media_type、byte_size、scan_status、review_change_id；同source_item+sha256去重；job记录成功snapshot_id通过Core一致性校验。

## 9. 业务规则与事务

资源定位+实际hash+授权版本三者不可替换；原文更新产生新hash，新版本在独立范围复核前不能被解析；恶意/低确定性文件保持隔离。过期/撤回时旧READY不能绕过当前RightsGate。

## 10. AI融合

扫描/审核不使用外部模型默认路径；AI辅助审查必须有EXTERNAL_AI权限及02F平台许可。

## 11. 算法与性能

SHA-256流式计算；内容类型由magic和白名单共同验证，禁止仅信扩展名；解压包限制文件数、展开比、路径、嵌套深度（03B细化）。

## 12. 计费

平台存储、扫描成本；学生0 YC；不因为相同hash跨来源共享私密存储权限。

## 13. 权限与安全

私有对象桶、受控访问代理；不公开永久对象地址；敏感内容不进普通日志、预览或搜索索引。扫描证据绑定引擎版本与原始hash。

## 14. 失败与恢复

扫描未完成、签名不匹配、恶意或超限即阻断；同hash已有被撤回快照不得通过重新上传自动恢复；受控重新扫描/复核。

## 15. 验收测试

|ID|场景|操作|预期|
|---|---|---|---|
|SRC-05-T01|文件扩展伪装|pdf名实际可执行|扫描/类型拒绝|
|SRC-05-T02|hash不匹配|对象receipt与实际不同|不建快照|
|SRC-05-T03|扫描尚未返回|QUARANTINED|拒绝解析|
|SRC-05-T04|新网页版本|相同URL不同hash|新快照待审|
|SRC-05-T05|跨来源同hash|不同授权条件|独立权利与引用|
|SRC-05-T06|原快照撤回|重复采集同hash|不恢复发布|

## 16. 交付证据

提交前端实际截图及交互测试、后端请求/响应、SQL迁移与事务测试日志、权限拒绝证据、异常恢复记录。参考策略测试不能替代这些真实验收。以本功能全部测试编号逐项回填证据路径，不允许只写“已完成”。
