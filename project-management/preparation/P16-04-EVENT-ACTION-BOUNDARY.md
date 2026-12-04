# P16-04 事件与动作权限候选
[49事件](P16-04-EVENT-CHANNEL-CANDIDATES.csv)与[144历史动作](P16-04-ACTION-PERMISSION-CANDIDATES.csv)已逐行对账，5种原封装保留。事件目标仅候选review scope，不是已注册消费者；动作组不是实际命令数量。
Core业务outbox、用户sync、AI SSE分离。Core候选env/producer/event_id/aggregate identity+version/schema_version/occurred_at/trace_id/typed payload；旧缺字段只从原事务证据取得，否则LEGACY_UNMAPPED，隔离而非伪造。SSE run_id+seq独立，不能与aggregate版本比较。传输去重不代替稳定业务义务唯一；重复/乱序/缺口/撤权重放均先核真实源和当前许可，不能产生第二次支付、发额、结算、提交或发布。消费者inbox及本地投影原子；原域权威执行另有命令回执。
144组与P11按原ID/边界一一匹配，保持原审批、费用、安全、回执候选和未授权状态。Owner 78历史操作包含于原144组，不另加分母。DIRECT只是候选；READ当前ACL/考试/用途，PREVIEW仅草稿，HUMAN不代本人确认，UI不代表调用资格，MIXED逐意图分解。平台工作真实计量、个人扣0；主动用户AI按现行价目真实执行，普通手工及必要权利免费，禁止UI行为冒充模型token。原Q7暂缓，实际D白名单未冻，独立真人审核不得由同人账号/AI替代。
每条事件仍需生产事务、schema、订阅者、最小载荷、重放/去重测试；每意图需固定schema/handler/ACL及真实回执和夹具。全部NOT_RUN，S7-B03/B05/B06 OPEN，实施权限不变。
