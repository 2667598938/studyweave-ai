# SRC-02 · 授权证据与用途审核

状态：L1候选工程设计；未实现生产业务。

## 1. 产品需求

公开可访问不等于可以商业复用；同一资源的引用、全文展示、改编、索引、训练及发给第三方模型是不同用途。

## 2. 功能边界

对精确资源及版本的权利证据、授权人、许可版本、地域/用途条件进行人工审查。许可证文本只是证据之一。默认拒绝；不授予法律结论，不以AI判断替代授权审查。NC材料不进入商业公共语料；ND材料不默认允许改编或公开改编产物；SA的兼容、署名和再许可须逐案确认。

## 3. UI视觉规格

来源详情「授权」标签：顶部状态/到期/生效版本，左侧证据清单，中央用途矩阵（采集、内部存储、解析、索引、原文展示、引用、改编、外部模型、训练、导出、离线包），右侧风险/义务与审批历史。矩阵为三态允许/禁止/未知；未知不是关闭按钮可随手切换。编辑提交抽屉展示生效时间、许可版本、地域、署名文本、义务、证据hash。审核员看到新旧差异及逐项证据。

## 4. UX与业务操作路径

编辑拟定授权版本→证据审核→02F独立审批申请→固定处理器校验当前epoch/证据hash→同事务更新权利头与Outbox。审批通过与生效分开。到期读取即时阻断，不等定时任务。新授权不能自动恢复已撤回的衍生品。

## 5. 前端实现

RightsMatrix、EvidenceList、RightsRevisionForm、ApprovalDiff；props revision, effectivePolicy, actorCapabilities；emit submitReview, compare, openEvidence。表格每个用途单独显示三态与依据，未选默认为UNKNOWN。

## 6. 后端实现

RightsController→RightsPolicyService→RightsApprovalCommandHandler（接02F action KG_RIGHTS_ACTIVATE）→RightsGate。核心读权利头、有效时间、用途、地域、主体和证据。授权版本插入后不可修改；若材料变更重新审核。

## 7. API接口

kgSubmitRightsRevision、kgGetRightsHistory、kgGetEffectiveRights；审批使用既有owner_change_requests，不另造审核服务。

## 8. 数据库

kg_rights_revisions保存license_code、evidence_ref/hash、attribution、terms、valid_from/until、request_id；kg_rights_permissions逐用途记录决策及范围；kg_rights_heads唯一指向当前版本。

## 9. 业务规则与事务

单一用途缺失即UNKNOWN。支持自有原创授权、明确合同、开放许可证等不同证据类型；不把SPDX标识或根目录LICENSE自动继承给第三方图片/题目。内部审查暂停不等于宣告许可证法律撤销；开放许可条件及法定例外需人工/法律复核。所有外部模型和训练权限必须明确单独授予。

## 10. AI融合

可在平台授权后辅助抽取许可条款，但不能自动签发权利、访问未许可全文或向外部模型发送受限文本。

## 11. 算法与性能

RightsGate(source, snapshot, purpose, territory, recipient, now)按AND规则判定；授权修订必须匹配当前权利epoch；同一个衍生物所有依赖均允许才可放行。

## 12. 计费

本地检查0 YC；人工审查成本平台承担；AI审查调用用02F平台预算，尚未满足外呼依赖时阻断。

## 13. 权限与安全

编辑与审核主体分离，MFA及固定命令；证据只保存受控对象引用与哈希，不上传未获准的材料。合同条款及身份敏感信息仅授权人员可见。

## 14. 失败与恢复

到期、审批过期、旧epoch、证据变化都拒绝生效；过期版本不复活。紧急暂停走SRC-08同步阻断；定时到期只负责通知及清理。

## 15. 验收测试

|ID|场景|操作|预期|
|---|---|---|---|
|SRC-02-T01|未知用途|许可只允许采集|INDEX返回UNKNOWN/DENY|
|SRC-02-T02|许可证NC|商业内容计划|拒绝公共商用用途|
|SRC-02-T03|ND改编|仅批准原样展示|DERIVE拒绝|
|SRC-02-T04|外部AI未授权|展示已允许|EXTERNAL_AI拒绝|
|SRC-02-T05|授权到期|now等于valid_until|即时拒绝|
|SRC-02-T06|审核竞态|两申请使用同epoch|先提交成功，后提交409|
|SRC-02-T07|SA义务未落实|改编拟发布|人工义务门拒绝|
|SRC-02-T08|伪造作者授权|证据未审核|不激活|

## 16. 交付证据

提交前端实际截图及交互测试、后端请求/响应、SQL迁移与事务测试日志、权限拒绝证据、异常恢复记录。参考策略测试不能替代这些真实验收。以本功能全部测试编号逐项回填证据路径，不允许只写“已完成”。
