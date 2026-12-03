# P6 A1六事件及消费者合同（候选）
固定父 e1fc1bb6af3b5c76635df4c1df37bba85fd6cefc，P5远端6/6回读。现有R9六事件，不新增功能。与S7历史49事件声明逐名对照，精确重名0，不代表语义冲突全部解决。
## 生产与消费
业务outbox、用户sync、AI SSE分离。固定schema/type、payload白名单及U64范围。AUTH生产域、聚合类别、trace格式为工程候选，真实S7注册表须核准；send_state/reason_class目前只限制结构，实际批准枚举及来源必须服务端验证，未知隔离。环境/trace/聚合版本取自真实事务，不伪造历史值；历史缺失标LEGACY_UNMAPPED。authz_epoch不等于聚合版本。verify暂以challenge聚合，实际失败计数和版本同事务需验证；policy_receipt_ref不代表全部政策义务。静默状态变化造成版本跳跃应查询权威，不造连续版本。
保留outbox.id PK、event_key唯一、VARCHAR(100)及原state/lease；逻辑event_id映射event_key。原inbox以consumer+event_key去重，必须检查真实环境边界；现有表未证明同ID异载荷与同语义异ID隔离能力，后续真实DDL映射补证。生产事实+outbox同事务，projection+inbox同事务，回调B>D>R不反取准入锁。消费者不直接发送，不重复建会话/预算/授权；gap拉授权快照，不能恢复撤销态。业务外呼仍关闭。
## 实际参考检查
87/87项有限结构参考检查（含精确U64边界、缺字段及额外秘密字段拒绝）；13/13项抽象判据（重复/冲突/乱序/撤销/发送许可）通过。JSON Schema format、真实生产者身份、环境、枚举、时钟及事务不在检查覆盖内。未使用完整标准validator，未运行MySQL、消费者、HTTP、网络；实际软件验收NOT_RUN。
## 剩余阻断
P3-G04仍OPEN，待真实DDL、消息生产事务、消费者幂等/乱序/恢复、全局锁图及独立验收。其他P3门禁/S7/跨域不关闭；A0原交接及Muse权限不变，A1仍BLOCKED。源文件锁：
- engineering-spec/product-freeze/reviews/AUTH-A1-R9-event-candidates.csv | 5c191ea9dad1244fa2a320ac8c450e15659e7922
- engineering-spec/product-freeze/reviews/AUTH-A1-R6-command-lock-contract.csv | 25443993ec8eccb80aafd9b6058f2875e198f7d8
- engineering-spec/product-freeze/reviews/AUTH-A1-R9-contract-convergence.md | 7889c5ee3f6d82619684c394cf35211f3ee871a1
- engineering-spec/S7/14-event-envelope-reconciliation.md | 9ea634857945c2ef59ed421aa9adb4df7b953a10
- engineering-spec/S7/08-event-inventory.csv | 2273d3ad673eb50be469603d907e9a7552bea022
- baseline/r2/engineering/contracts/core_schema.sql | 687ca265346686f236d31178a50ef6cffc52dbb2
