# S6 R1 剩余商业与服务收敛
固定基线 0879804e9e7bc84655b434da029b1aee7f1e8c34。实际读取R2 core_schema/OpenAPI相关表及路径、Owner additive SQL、O03/O04/O09/O10/O16/O17/O18/O24、P21/P22/P25/P26、D15、S1 08/09/11及S5 R2实体字典。沿S5 R1-R4，不引入新产品空间。
已确认：product_versions使用period_days、grant_yc和terms；memberships.order_id唯一，每个已购订单对应权益期限，不是稳定可自动扣款的订阅；refunds只有order_id，未绑定实际payment，provider_refund_id全局唯一而缺商户/渠道作用域；payments缺独立currency及商户引用；assignments.question_ids未冻结题目版本；admission_snapshots仅学校/专业代码/年份与facts JSON；admission_watches粒度不足；owner_support_cases已有队列头但无消息/状态转换；owner_growth_experiments及assignments已有候选，不重建。
D14/D15/D16/D17仍为产品原则：Owner配置价格、月额度、活动与界面；学生本地AI也计量扣费、活动可减免、后台AI正常计量不扣；真实支付关闭。01-04为剩余域候选细化；05列物理设计，06逐动作追踪，07待决，08合成检查，09验收。没有采集真实招生政策、调用支付渠道、部署、执行DDL或编写正式业务代码。
本轮不声称已经满足适用商业/隐私法规，具体商户资格、合同、退款与保留政策需要专业审查及Owner决定。不得把候选默认变成线上已生效规则。
