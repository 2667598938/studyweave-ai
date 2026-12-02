# AUTH-A1 R9 物理及接口收敛候选（非冻结、未授权）
基线 d8dd03b5e69b848743f01923ca5deabeeeca6d7d；R8 JSON c9314a0464bc06befd53eb5a18409659a98b0fe1、182字段映射 d7edbaa8415e714319f7033ed92bc4d6973f7d0a 保留原件。本轮以增量矩阵约束，未生成全仓可执行DDL或完整OpenAPI，不宣称冻结。
## 物理裁决
真实历史SQL只作证据，不等于运行库。outbox.id物理主键保留；event_key唯一映射逻辑event_id，禁止另建同义键；旧event_type VARCHAR(100)不缩窄为64。aggregate_version库内U64，事件/HTTP规范十进制字符串，严格检查上限。历史缺环境、生产者、聚合类型、时间或trace的行保持LEGACY_UNMAPPED，不伪造。users.email/password_hash旧列不是授权来源；无运行库证据不进行DROP/回填。四组R8 MAP没有历史同名物理定义证据，按矩阵列待确认目标，不虚构映射完成。bucket_refs改关系行，每桶独立冻结完整PK、额度及单位；若平台预算权威有同义对象则合并，不产生双重预占。旧身份唯一规则按R6；密钥轮换需专项迁移，不将key_version加入唯一身份命名空间。
## 锁序与提交
继承R6 C→T→P→I→B→S/D→R；C配置、T身份目标、P主体、I意图及证明、B预算/频控、S会话、D尝试、R回执/Outbox。相同层完整复合PK排序。全局跨域只提出局部接合候选：配置和主体前置；若钱包/退款等事务需要同时取得认证锁，先独立列锁图，未证明则不得启用跨域写。S/D不混取；回调仅B/D/R，回执先无锁提示后权威事务判定。FK隐式锁、索引间隙、死锁及超时必须两连接实测。回滚明确完成前不重试；外部IO绝不跟随DB重试，提交未知先查原键。局部拓扑通过不等于全局无环。
## API收敛
9操作沿R8，具体候选错误码见矩阵，不把未知状态强行转成功。新增错误码须版本审查；对公开受理不得泄露邮箱存在性。R8 registerResponse存在CREATED+REAUTH_REQUIRED组合未严格限制，需按HTTP201只CREATED/NOT_CREATED、200只ALREADY_CREATED/REAUTH_REQUIRED分别约束；R8 receipt UNKNOWN仅禁止原HTTP，R9同时禁止result_code/result_ref以免伪造；已确定结果原HTTP及code真实。错误schema按操作+状态收窄，公共Error不破坏S7旧版适配。丢失秘密的成功重放409 REAUTH_REQUIRED，无新cookie/证明。GET不延长idle；退出只有真实撤销后才清Cookie并宣称成功；必要客户端本地清理不冒充服务端撤销。
## 事件
按S7 canonical envelope映射，三通道不混用；候选事件仅非秘密引用、最小事实。投影消费者inbox与更新同事务，重复不执行，版本缺口拉取当前权威，撤销后不可复活。业务事件不得启动真实外部通知；真实派发需独立permit和资格。旧schema不自动升级。
## 冻结条件
A0独立验收、真实MySQL版本/DDL及约束检查、全局相关锁图、合并OpenAPI与实例校验、回执/错误码映射、事件消费者合同与真实并发测试，以及Owner明确实施授权。未满足仍BLOCKED，不要求先冻结未来所有产品能力才研究A1。
