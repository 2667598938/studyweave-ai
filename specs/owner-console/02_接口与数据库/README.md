# Owner API 与数据实施说明

`owner_openapi.yaml` 为 R2 的新增契约，不覆盖已有 `/admin` 业务接口。新增24个只读摘要和14类具体变更申请，1个审批操作。每个读取对象有明确字段；部分复杂详情（例如订单完整明细、客服消息、RAG索引记录）尚需后续专题扩展。查询的 `currency` 分区与 environment 必须由服务端绑定，返回时间格式UTC；不支持跨币种混合汇总。请求体拒绝额外字段。摘要ID指对应业务实体或投影标识，正式实现前需核对实际来源列和聚合逻辑。现有接口负责内容发布等域业务，必须经控制台审批协调层调用，不开放不受控写入路径。

`owner_additive.sql` 是14张候选新增表，按依赖顺序放在R2 Core SQL之后执行。没有 DROP/ALTER、没有生产迁移。owner_change_requests 仍需在正式迁移中补 environment 字段或按环境物理隔离（本批建议每环境独立数据库；请求/审计绑定环境）；审批申请中保存 canonical payload，敏感凭据不允许存入。状态枚举在应用层 enforce，后续加DB CHECK或字典。JSON policy body 必须按 schema_key 的专用Schema校验，未定义的 policy 禁止发布。R2 approvals 属于用户Agent确认；owner_change_requests 是后台操作审批，二者不同，不能互相授权。owner_role_grants 与R2 user_roles 的关系：普通用户角色沿用 user_roles，管理角色授权范围以新grant为准；迁移前禁止重复赋权。审计沿用 audit_logs 并使用追加写权限；跨环境、审批和账本测试须补完整。

拟定 Java 模块 `owner.api`, `owner.application`, `owner.domain`, `owner.infrastructure`, `owner.projection`；Controller不直接访问Repository；`OwnerReadService.query(scope, query)`、`OwnerChangeService.request(principal, typedCommand)`、`OwnerReviewService.review(principal, id, hash, version)`、`DomainChangeExecutor.execute(changeId)`；全部由Spring Security与域权限双重校验。读模型不绕过数据所有权；Python 提供内部脱敏投影与运行控制接口，待后续逐一冻结。

SQL只做静态外键顺序检查，OpenAPI只做YAML和引用检查；未运行MySQL或完整标准验证。不要把候选契约当作已上线接口。