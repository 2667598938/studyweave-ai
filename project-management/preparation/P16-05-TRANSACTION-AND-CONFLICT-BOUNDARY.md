# P16-05 事务偏序与历史冲突候选
[43条局部锁边](P16-05-LOCAL-LOCK-PRECEDENCE.csv)、[静态图检查](P16-05-LOCAL-LOCK-GRAPH-CHECK.json)与[50项原冲突](P16-05-HISTORICAL-CONFLICT-ROUTING.csv)。02C/02D/02F原文相邻顺序转写，25节点（含两组末端写入占位符）；局部图拓扑检查无环，不是MySQL真实锁图或全部事务无死锁证明。初次查03G/contracts/INTEGRATION.md返回404，已定位正确原件specs/03G/INTEGRATION.md blob 5fbb8b7f9bae705e2ef317ec7e3a7f9b457e2da6：删除Core事务文档→版本→墓碑→Outbox；P10-03 blob e3093f80ef2820adc8a3ad2be1dd325bb87009b9：principal security head→exam_run→按ordinal草稿/冻结提交。两者保持局部候选，不盲加跨域边。
## 跨域命令必须补齐
|命令簇|原权威及候选|真实关闭证据|
|---|---|---|
|计量/预占/结算/释放/取消|02C/02D局部偏序；钱包、预算、grant、reservation、permit、hold；取消共享run控制头|双连接预占与撤权、扣费重复、UNKNOWN和终态hash、实际ledger守恒|
|平台工作执行|02F独立平台预算/授权/target/permit/hold|真实独立工作许可、预算并发、供应商证据；不得借学生YC|
|退款/周期发额/活动|P13唯一资金、权益、钱包及稳定义务；各命令具体order/period/guard与wallet相对序待冻|支付回调与退款、过期/发额、未知退款、重复义务、原币及YC分别对账|
|独立考试/提交/撤权|P10局部顺序及principal security head；P11领取和交付重验|开始竞争、迟到/旧设备/旧epoch/在途泄题、唯一提交|
|文件/分享/隐私/离线|03G局部删除与P12真实屏障；成员、源授权、版本、cleanup/download相对序待冻|撤回与领取/写入、库存与迟到目标、恢复不复活|
|配置发布/审批/事故限制|P15独立权威、版本、清单和同步减权；审批与域执行分离|激活/停止/恢复/旧fence竞争；不能回滚撤权|
事务规则：先非锁定位，再按明确偏序获取所需行并锁后重验；同类多行稳定ID排序，非UI排序；不持锁等待网络/供应商/用户，跨库不假装原子，outbox+真实原命令回执。死锁重试只能复用稳定业务键并查原结果。当前未核齐逐命令具体行、索引/FK隐式锁、隔离级别及全局边；所有运行验收NOT_RUN。
50原冲突保留原issue/status/处置/证据及门，按原批次仅分配审查路由，尚未逐条确认新旧字段和证据，全部OPEN。P3三认证路由、OWNER-CROSS 24和LEARN-CROSS独立保留，不强行合并分母。S7-B04/B06不关闭。无实施授权。
