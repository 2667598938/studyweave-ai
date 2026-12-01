# EV-G01 · 质量资格、独立审批与发布门绑定
状态：L1候选设计；实现与业务验收未执行。关联 O11/O15/O02；02B/02D；P29。

## 1. 产品目的与角色
质量负责人及独立发布审批人；使评测真正阻止不合格模型，不用一个手工可改score冒充资格。
## 2. 功能边界
选择冻结报告属于本功能；不代替下一环节的独立审核或发布权限。实际状态由服务端证据决定。外部真实调用和生产变更不在本交付范围。
## 3. 操作流程
选择冻结报告→Core服务端复核签名来源、报告完整性和配置scope→创建候选资格→独立审批→绑定02B不可变release revision→issue/claim复验→到期或撤销即时拒绝；恢复需新证据及新审批。
## 4. UI与视觉
QualificationDesk：模型/完整bundle/scope版本，分组显示必要指标、样本、证据hash、有效期、审批人和拒绝原因；单独展示隔离测试、灰度、ACTIVE三个阶段；无证据不提供上线快捷按钮。
## 5. UX及失败恢复
操作前展示当前环境与目标版本；读取失败保留上次成功结果并标时点，禁止把失败渲染为空数据。提交后返回资源ID或申请ID、状态和下一步；409需刷新版本，422定位字段，403不泄漏未授权对象。具体业务失败按下文与共享契约处理。
## 6. 前端组件与事件
QualificationDesk(modelId,bundleId), GateChecklist(evidence), ApprovalPreview(changeId), RevocationDialog(reason)；emit request/revoke；批准前展示差异；撤销是减权，不能自审恢复。
## 7. 后端服务与职责
QualityGateService（Core）验证报告引用及可复算摘要；ApprovalExecutor执行独立审核，MFA及版本检查；DispatchAdmission在02B/02D issue/claim读取权威资格与scope，route仅作候选筛选。
## 8. API契约
requestQualification, getQualification, revokeQualification；字段/状态见 contracts/openapi.yaml，写操作幂等键绑定actor、环境、操作与canonical body；请求主体由认证解析，不信任客户端角色。
## 9. 数据库与索引
quality_policy_versions,quality_qualifications,release_quality_bindings,quality_revocation_events；按模型+bundle+scope+phase绑定，不跨库FK；原model_release_revisions.evidence_refs只读引用。；DDL详见contracts，跨服务只传ID/hash/版本，不创建跨库外键。
## 10. 业务规则、事务与状态
选择冻结报告→Core服务端复核签名来源、报告完整性和配置scope→创建候选资格→独立审批→绑定02B不可变release revision→issue/claim复验→到期或撤销即时拒绝；恢复需新证据及新审批。。按共享契约执行版本检查，冻结对象不得直接编辑。涉及审批的写入先创建已有owner_change_requests，只有独立执行器可生效。
## 11. AI融合
质量负责人及独立发布审批人；使评测真正阻止不合格模型，不用一个手工可改score冒充资格。 管理助手只读已脱敏的证据摘要，可草拟申请；不得替代金标、签发质量资格或绕过外呼门。
## 12. 算法及验证
门控以必要指标、覆盖、样本下限、CI、严重错误数、有效期、授权和证据匹配为AND；未知、零样本、仅fixture、旧bundle均拒绝。scope不能用数学成绩代替政治；多scope需逐项资格。
## 13. 计费与资源
发布检查本地0学生YC；质量不合格无法通过追加付费开放。
## 14. 权限、隐私、安全
质量负责人及独立发布审批人角色最小权限；环境隔离、审计、对资源范围重新授权；数据集金标与生产用户内容不向普通运营公开。参见权限表与共同安全边界。
## 15. 验收测试
EV-G01-T01 无报告拒绝；T02 报告配置变更拒绝；T03 过期资格拒绝；T04 严重安全错一个阻断；T05 仅fixture拒绝；T06 撤销后旧缓存许可领取失败（需MySQL并发实测）。
以上业务场景全部 NOT_RUN，参考数学/门控测试不能代替真实服务。
## 16. 交付证据
实际组件截图、API契约测试、SQL迁移与并发测试、完整版本化报告及审计关联；达到L3/L4须提供真实命令、版本、输入、输出及失败记录。
