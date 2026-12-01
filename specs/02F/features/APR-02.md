# APR-02 · 独立审核、法定人数与MFA证明

**状态：L1候选工程规格；不是已实现功能。**

## 1. 产品目标与角色
基于现有owner_change_reviews实现可验证的独立审核和多审规则。

O02审批详情显示申请人、target版本、payload差异、风险、影响范围、已审人数、缺少角色和MFA时间；审核者必须先阅读差异再批准。单人创始人可使用TEST环境的合成审批模拟器演练法定人数和失败分支，但模拟数据不能伪装成第二个真实reviewer，也不写真实审批表。

## 2. 功能边界
本功能只负责本规格列明的领域能力；不代替其他批次的供应商接入、学生YC计费、模型发布、评测资格或完整Agent DAG。跨模块动作必须通过明确API和版本引用，不允许直接改其他服务数据库。

## 3. 主流程
按申请/授权/预算/permit/执行/证据/结算的先后顺序运行；所有外部副作用均须在Core持久化授权后发生。状态未知时先查询权威状态，不进行盲目重试。

## 4. UI与视觉
O02审批详情显示申请人、target版本、payload差异、风险、影响范围、已审人数、缺少角色和MFA时间；审核者必须先阅读差异再批准。单人创始人可使用TEST环境的合成审批模拟器演练法定人数和失败分支，但模拟数据不能伪装成第二个真实reviewer，也不写真实审批表。

## 5. 前端组件与状态契约
ApprovalInbox、ApprovalDiff、ReviewerMfaGate、DecisionDialog；不提供批量一键批准高风险动作。

## 6. 后端服务边界
Core ReviewService事务写owner_change_reviews+review context；锁request行，校验申请人不等于审核人、角色grant有效、MFA在policy窗口内、payload hash和version相符。达到quorum时同事务更新APPROVED并创建execution job/outbox。

## 7. 数据库与数据所有权
复用owner_change_reviews；新增owner_change_review_context。禁止创建第二张review表。

## 8. API契约
POST /owner/changes/{change_id}/review（扩展现有契约）；GET /owner/changes/{change_id}/reviews；POST /owner/o02/approval-simulations（仅TEST合成演练）。

## 9. 业务规则与不变量
同一reviewer只能一条有效decision；同key同payload重放；不同payload冲突；reviewer按principal_id去重，不按账号别名计数。

## 10. AI融合与模型执行边界
AI助手可总结脱敏差异，但不能代替人类reviewer，也不能生成MFA证据。

## 11. 计费与资源控制
审批不触发模型调用，不产生学生YC。

## 12. 安全、权限与隐私
高风险生产动作至少一名独立reviewer；更高风险policy可要求两名；单人创始人缺少第二人时不能自审。

## 13. 异常处理与恢复
MFA过期、角色撤销、环境错配、payload hash变化、目标版本变化均409/403；网络不确定时GET状态，不重复批准。

## 14. 测试与验收场景
T01自审拒绝；T02同人不同账号仍拒绝（principal绑定）；T03MFA过期；T04并发审批quorum不超计；T05重复review幂等；T06无第二审核者保持PENDING；T07单人TEST模拟不写owner_change_reviews、不创建execution job、不触发真实handler。

## 15. 面试追问与技术含金量
- 技术点：['MySQL SELECT FOR UPDATE', '身份主键与人类身份去重', 'MFA step-up', '事务内Outbox', '如何防止并发审核造成超额审批？']
- 需要能解释数据所有权、状态机、并发边界、幂等键、失败恢复和测试证据；只会讲页面功能不能证明工程能力。

## 16. 验收等级与证据要求
没有真实身份/MFA服务，审批验收均NOT_RUN。

达到L2需有真实代码、接口和数据库迁移；L3需自动化测试和运行日志；L4需真实MySQL并发、故障注入、安全测试及业务验收证据。文档、Mock和纯逻辑测试不能代替这些等级。

## 17. 可直接交给代码AI的开发提示词
```text
你现在只负责实现Yanshi R3功能 APR-02：独立审核、法定人数与MFA证明。
开始前必须检查当前仓库的真实目录、技术栈、实体、API、迁移、权限和测试，不得假设本规范中的候选表已存在。
先输出需求到现有文件的映射表；发现与R2、Batch01、02A–02E冲突时先停止并报告，不得创建第二套学生账本、permit、Owner申请或review表。
实现范围：基于现有owner_change_reviews实现可验证的独立审核和多审规则。。遵守本功能的状态机、字段、API、权限、锁序、异常处理与验收条件。Java Core是预算/审批/授权/permit/结算权威；Python AI只执行工作并维护运行投影；Vue3只负责交互展示；Redis不是账务权威。
先写迁移和测试，再写Service/Controller/Worker，最后接前端。所有写操作实现鉴权、环境隔离、幂等、版本检查、审计和明确错误码。跨服务使用Outbox/Inbox与接收方幂等；UNKNOWN不得盲目重试或释放。
禁止修改无关模块、任意SQL/shell/URL执行、记录密钥/原始prompt/私人学习内容、将模拟测试说成生产验收。
交付实际修改文件、迁移版本、接口样例、测试命令及原始结果、未完成事项和回滚方案；未运行的测试标NOT_RUN。
```
