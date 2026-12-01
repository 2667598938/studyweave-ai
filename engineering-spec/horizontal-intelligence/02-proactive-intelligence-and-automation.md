# P14 · 主动智能与任务订阅
复用P14 Outbox→Redis Streams→规则→Agent、R2 notifications/outbox/inbox/agent_runs、DAG step与D14–D17。不以每条事件调用LLM。Core持有订阅政策、授权、触发实例、预算及通知事实；AI只计算/执行获准run。
|触发|默认候选动作|费用/授权|
|---|---|---|
|复习到期|汇总到期卡片，提供入口|确定性提醒，平台运营承担建议|
|今日任务积压|计算剩余时间及冲突，建议重排|规则提示不改计划；主动AI求解另授权|
|独立答题异常|基于有效评分给补弱建议|不以一次错题断言薄弱；复杂AI另授权|
|每周学习总结|权威时长/证据报告|规则报告；云端解释仅明确预算|
|院校公告变化|获准来源的新版本及影响提示|来源核验；不自动改目标|
|资料解析完成|通知本人状态及下一步|不自动对外发送原文|
|余额/会员到期|权威余额、日期、充值入口|不自动购买、不扣费查询控制建议|
|Owner模型事故/活动到期|成本、积压与状态提示|Owner AI正常计量不扣费，止损遵固定权限|
这些是候选事件，不是已创建的自动任务。规则提醒/例行内部处理建议平台承担；用户明确订阅付费AI时按D14–D16计量，需单独同意工具/范围/周期/最高额度、可撤回期限。无授权不自动降级为收费模式；免费活动结束不静默收费。活动优惠和会员资格按每步实际领取时校验，不能用旧优惠授权。后台运营配置不可替用户授权或强迫推广通知。
## 订阅与实例
候选 subscription/policy identity、owner/subject、trigger_kind、resource scope、condition_schema、timezone、schedule_anchor、quiet_hours、cooldown、delivery channels、payer、approved tool/model set、per_run/period cap、consent_epoch、policy revision、enabled、next due；用户可预览、启用、暂停、取消、调频、查运行记录；修改范围或价格重新同意。暂停阻断新触发，已在途分开处理；取消关闭新领取并撤权，恢复需新授权/版本。触发实例键：subject+subscription identity+logical occurrence，周期用确定账期/本地日期+时区及DST处理，事件用稳定业务事件身份；重试不换键，编辑策略不因revision变更重复已触发周期。一次事件可合法对应多个不同订阅。规则条件变化不重复发送；必要新事实可按有界升级规则另发。
## 可靠执行
Core业务与outbox同一事务；转发允许重复，Redis Stream仅传输，不能作为唯一任务/计费事实。消费者在事务中写inbox去重、实例唯一键与执行意图/下一outbox，持久化成功才ACK；外部调用不能夹在长事务中，按既有run/step执行及UNKNOWN对账。XAUTOCLAIM可重领未ACK消息但不能证明旧worker未执行，仍检查稳定操作ID和fence。乱序版本需查权威快照，过时建议停止；不能因收到旧事件重开取消订阅。定时扫描从权威next_due补漏，漏触发按任务类型选择合并、跳过、补发，不一次倾倒过期通知；消费丢失时从权威outbox/实例恢复，保留期需覆盖恢复窗口。DLQ重放同一键、再次验权；Redis失效不丢Core事实。
触发判断→静默/频控→当前权威条件→计费资格及授权→实例持久化→本地规则或有界DAG→结果回执→投递前再次验订阅/考试/隐私状态。通知投递与业务提交分离；成功创建任务但推送失败，不重复创建。外部通知若接收情况未知，不能承诺恰好一次送达。通知只含必要信息，锁屏避免敏感正文；退订及安全控制不受余额限制。
O13配置模板、频控、执行上限；O19启停及入口；O24活动；O12费率预算；O21监控队列/过期/失败/对账；Owner AI可查询及准备调度策略草稿，不得自批高风险。学生设置可见每项触发依据、频率、最近运行、下一次、费用上限、停止入口。
参考 https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html 与 https://redis.io/docs/latest/commands/xack/ 、https://redis.io/docs/latest/commands/xautoclaim/ ：支持重复交付及重领机制，不证明项目具有exactly-once。
