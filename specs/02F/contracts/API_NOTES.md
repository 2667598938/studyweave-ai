# 02F API与实施补充说明

- 本OpenAPI为候选增量；与现有R2、Batch01、02A–02E接口合并前必须核对真实Controller/DTO/网关路由。`POST /owner/changes/{id}/review`是扩展现有审核入口，不得另开第二个审核写入入口。
- Owner申请接口返回202和change_id，不表示预算、授权或执行已生效。客户端网络超时后先GET申请/执行状态，不能盲目重新提交。
- 所有写操作必须具备Idempotency-Key；相同key+相同规范化body返回原结果，相同key+不同body返回409。变更既有对象时使用If-Match/target_version。
- 内部API须双向TLS、短时service token、audience、scope、environment、project绑定；API schema中未包含actor_id/user_id字段。服务端从工作负载身份映射project/purpose。
- `max_usage`必须由服务端根据可信adapter/tokenizer/供应商上限校验；客户端提交的max_usage仅是请求，不是证据。不能形成硬上界时拒绝签发permit。
- `max_cost_minor`由Core使用已批准cost_version重算，不接受调用方报价作为权威；币种必须与budget及cost_version一致。
- `usage-evidence`的`evidence_ref`是受控对象存储引用，Core需验证对象归属、hash、版本、大小和ACL；调用方不得提交最终VERIFIED状态，只有Core验证器能置VERIFIED。mTLS只证明服务身份，不证明账单真实。
- claim接口同一服务主体、同一Idempotency-Key重复请求返回原claim_id；不同主体/key返回409。EgressGuard另行持久化单次发送状态，claim幂等不等于允许重复外呼。
- 平台调用target必须处于平台授权scope，并绑定`provider_authorization_use_scopes`中明确批准的purpose/data_scope/operation/region组合；仅有供应商合同总状态APPROVED不足以自动推断所有用途均被许可。该表是02F对02A商业授权结构的增量桥接，不覆盖02A旧表。候选模型可在用户产品尚未ACTIVE时被内部评测，但必须具备供应商商业许可、有效凭据、成本版本和平台permit。不能借02B学生发布资格绕过供应商合同。
- `settlement`端点仅接受evidence_id与terminal_hash，不接受actual_cost_minor字段；金额由Core重算。
- 紧急限制性API不支持预算增加、退款、发YC、角色提升、模型上架或恢复。
- 审批策略初始版本由离线受控bootstrap安装；策略更新本身需要旧版本策略审批，防止无策略自授权。
- O02 execution查询只返回脱敏结果和error_code，不回显payload敏感字段、供应商密钥、学生prompt或完整模型输出。
