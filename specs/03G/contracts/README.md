# 候选契约（尚未冻结DDL/OpenAPI）
先核对R2 documents及版本表实际字段，再确定增量迁移，避免重复权威。候选操作：创建上传会话、完成上传、列本人文档、创建版本、激活版本、签发读取快照、验证证据、请求删除、提交清理回执、申请导出、下载导出、恢复审计。所有变更要求幂等键及expectedVersion；快照由Core签发，绑定principal/purpose/doc/version/epoch/expiry。删除回执必须绑定任务、目标副本、epoch、可信worker和实际证据；参考字符串状态不具备证明力。
