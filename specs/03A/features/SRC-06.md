# SRC-06 · 内容血缘与公共知识发布门

状态：L1候选工程设计；未实现生产业务。

## 1. 产品需求

只有一句“来源已审核”不能保障教材、题目、插画、RAG缓存及AI生成内容全部具备合法血缘。

## 2. 功能边界

对知识版本、题目版本、教学场景、视觉资产、考纲映射、图谱边、评测数据集等建立派生物清单。03B/03C之后补解析块、索引与缓存实物。原创内容仍需原创来源声明、审核证据及可能使用的外部素材清单。无血缘不发布。

## 3. UI视觉规格

CMS编辑页右侧「来源与授权」检查器；每个claim/block绑定来源快照与页码/章节定位，衍生类型和用途显示。发布前弹出逐来源、义务、审核状态和受影响版本报告，错误跳回对应块。所有者有血缘检索表，可从来源反查所有公开内容。

## 4. UX与业务操作路径

编辑登记manifest与依赖→本地校验引用/完整性→学科与权利审查→固定版本审批→按稳定锁顺序锁住所有权利头→再次校验目标hash、用途、义务、审查证据→原子发布当前版本及Outbox。读取、搜索结果、水印、导出和外部模型传输均检查当前epoch。

## 5. 前端实现

ProvenanceInspector、ClaimSourcePicker、AttributionPreview、PublishGateReport；props artifactType/id/hash, dependencies, report；emit bindSource, removeDraftLink, requestPublish。不允许前端传publish=true绕过。

## 6. 后端实现

ProvenanceService→ArtifactResolver白名单→ContentReleaseGate→ExistingKnowledgePublishService；复用R2 /admin/knowledge/{knowledge_id}/publish，增加硬性门。所有其他发布入口使用同门。AI检索前和送模型/返回前经Core批量授权接口。

## 7. API接口

kgRegisterManifest、kgGetManifest、kgCheckManifest、kgCheckRightsBatch；旧publish接口仍唯一写入口；其他内容类型发布接口后续各模块补齐，当前无实现则阻断。

## 8. 数据库

kg_artifact_manifests保存artifact_type/ref/hash、coverage_state、review_id；kg_artifact_dependencies逐源绑定snapshot、locator、claim_key、required_purpose、reviewed_epoch；利用原knowledge_sources定位；权利头变化触发反向索引。

## 9. 业务规则与事务

依赖清单必须从内容解析/构建证据和编辑声明共同审查，不能声称系统自动证明没有隐藏来源。派生链扁平化到所有根来源，父版本变更使manifest失效；校验有无环和全覆盖。原文展示、引用、改编、INDEX、EXTERNAL_AI、TRAIN、EXPORT、OFFLINE用途分别授权。公共内容发布需明确PUBLISH及构成内容的用途；署名与再许可义务需审核确认。

## 10. AI融合

模型生成内容默认草稿，记录生成配置与输入来源；外部模型输入经独立权利门及02F预算许可；不得把AI改写当作消除版权或血缘的手段。

## 11. 算法与性能

遍历DAG收集根依赖，O(V+E)，环拒绝；按source_item_id排序获取行锁，批量核验epoch与有效期；缓存只能加速候选，不能放宽权威拒绝。

## 12. 计费

发布门、引用检查、本地计算0 YC；平台生成内容由平台授权付费；学生请求仅使用已授权材料。

## 13. 权限与安全

学科审核与版权审核不同；服务端独立校验，不信客户端manifest完整声明；不向用户暴露合同或私密原件。离线包须明确权利，已下载字节不能保证远程撤回；默认不开放受限原文离线。

## 14. 失败与恢复

任一依赖失效立即阻断整个artifact读取/外部模型输出；可重建删除问题来源的新版本，不能就地替换历史hash。已发出的网络数据无法召回，记录事故并通知。

## 15. 验收测试

|ID|场景|操作|预期|
|---|---|---|---|
|SRC-06-T01|缺少来源|manifest为空|拒绝发布|
|SRC-06-T02|部分用途授权|索引允许但外部模型未许可|外部传输拒绝|
|SRC-06-T03|来源撤回|旧缓存仍有内容|权威读取拒绝|
|SRC-06-T04|血缘链有环|A→B→A|拒绝审核|
|SRC-06-T05|依赖变化|manifest旧epoch|拒绝读取直至重新审核|
|SRC-06-T06|审批与发布竞态|撤回先提交|发布失败|
|SRC-06-T07|署名义务缺失|CC BY素材没有署名|拒绝发布|
|SRC-06-T08|旧CMS绕过|直接调用原publish|同一Gate拒绝|

## 16. 交付证据

提交前端实际截图及交互测试、后端请求/响应、SQL迁移与事务测试日志、权限拒绝证据、异常恢复记录。参考策略测试不能替代这些真实验收。以本功能全部测试编号逐项回填证据路径，不允许只写“已完成”。
