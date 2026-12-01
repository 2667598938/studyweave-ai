# S5-B 统一计费与交易合同（逻辑候选）
依据02C SQL及INTEGRATION、D14–D16、02D、02F-R1。原tariff_bindings强制model_id/cost_version_id；billing_quotes强制user/model/currency；billing_reservation_context强制cost_version；billing_usage_evidence强制reservation/permit/claim；billing_settlement_records以reservation为主键且actual_cost_minor非空。这些实际约束不能直接表示本地工具、Owner、零价活动、成本未知。禁止填假模型、假采购价、假permit、假用户余额。
## 1 统一计费单元及实体映射
候选引入稳定execution_id（每个已公示计费单元一次，与run/step/operation_id关联；不是每次attempt）。复用现有账本及价格、成本实体，扩展统一服务价目版本绑定执行类别TOOL/ALGORITHM/LOCAL_MODEL/EXTERNAL_MODEL及确定注册目标；外部才强制合法采购价、外呼permit。学生付费预占仍用quota_reservations；Owner及学生合法零价活动不创建虚拟钱包预占。证据与终态结果改由execution_id唯一标识；旧外部reservation可迁入一对一关联，未知关系不猜。建议增加统一执行身份/计量证据父记录，现有外部证据作为类型化子记录；避免将旧表全部改为无约束nullable。02F平台成本账目保留，不将用户钱包费用hold当平台预算。物理表名及FK待下一轮核完整DDL，不直接执行。
|原合同|处置|
|---|---|
|model_price_versions / tariff_bindings / tariff_rate_lines|保留外部模型版本语义；扩展类型化服务价目，历史费率不变，兼容旧读取|
|billing_quotes / consents / task_budgets|统一报价ID及主体、执行对象、payload、费率/活动快照、授权上限；平台工作授权独立；旧单模型授权仅可用于原范围|
|quota_grants/reservations/allocations/ledger|保留唯一钱包；仅学生实际正额预占；分配顺序、过期与守恒沿02C|
|billing_cost_holds / platform budget|外呼采购成本按真实许可归属；本地资源预算不伪装供应商成本|
|billing_usage_evidence / lines / settlement_records|按execution归一证据，外部原始回执、内部固定handler证据分型；旧结算保留，避免第二终态扣费|
|memberships/orders|商品版本、会员权益、月度grant和支付凭证分离；来源唯一键|
|/internal/quota/*|禁止绕过统一执行服务；旧客户端只可代理经验证的新合同|
## 2 类型及公式
raw_model_usage：KNOWN / UNKNOWN / NOT_APPLICABLE；service_usage：受信handler、版本、计量维度及证据；base_equivalent_yc、promotion_discount_yc、cap_waiver_yc、purpose_waiver_yc、charged_yc 分开。所有金额为整数YC十进制字符串；内部microYC整数，沿02C BigInteger及边界；真实成本独立金额/币种/已知状态。候选取整：对已公示单元 B=ceil(sum(q_i*rate_i)/10^6)，百分比折扣d以万分比整数，学生优惠后 E=ceil(B*(10000-d)/10000)，优惠差=B-E；固定活动费率按实际同一计量向量算E，不可大于B。选择优惠规则时按报价向量及可比较策略决定，并冻结所选规则；不同用量下不保证仍是最便宜，无法公示比较则拒绝冲突发布。学生charged=min(E,授权剩余上限内本单元冻结max)，cap_waiver=E-charged；Owner及平台不参与学生活动，promotion=0，purpose_waiver=B，charged=0。守恒B=promotion+cap_waiver+purpose_waiver+charged。UNKNOWN不能填B=0；Owner charged已知为0但B/成本可UNKNOWN。该折扣取整及优惠选择是待批准设计，不是既定价格。合法零价仍需明确基准费率、资格和资源预算。
## 3 执行类型矩阵
|主体/路径|学生钱包|活动限额|平台资源/成本|供应商permit|
|---|---|---|---|---|
|学生本地收费|正额预占|适用时|本地资源|无|
|学生本地零价活动|无|适用且原子领取|本地资源|无|
|学生外部收费|正额预占|适用时|采购预算|有|
|学生外部合法零价活动|无|适用且原子领取|采购预算|有|
|Owner本地|无|无学生名额|本地资源|无|
|Owner外部|无|无学生名额|平台工作授权及采购预算|有|
平台内部另行批准用途；无余额不得阻断必要撤权及停止；普通非AI按钮/内部例行算法是否收费仍待确认，不暗扣。仅本地模式绝不外呼。
## 4 事务边界
quote→consent→预占→领取→执行→可信回执→结算。Core核主体/目的、模式/考试/权限epoch、注册目标、活动时间及资格、价格和预算。冻结quote含max量、价格、活动、最大扣除、到期、参数hash；领取前重新核授权及活动有效，活动结束/停止且未领取则阻断或重报，合法已领取按原快照；任何价格变动不静默扣费。候选锁序保留02D既有相对顺序，将配置发布head/活动额度稳定行放在相关价目之前、活动用户限额放在wallet之前；配置发布与领取必须用相同有序锁子集。涉及02F平台预算和新资源限额的全局锁序尚需逐表核准，不能将候选顺序直接用于生产。禁止持DB锁外呼。
正额学生沿02C到期优先，发放/过期/退款/消费统一wallet锁；免费步骤只占活动/资源上限，不写假RESERVE。已过期grant保留在途分配，结算余量入expired。幂等execution和request_hash；同键异参冲突。外部发送后超时UNKNOWN，不释放hold/盲重试；本地成功回执丢失查询原operation。可证明无执行且阻止后续领取才释放；终态重复证据重放，冲突追加对账。业务、计费、供应商发送状态分开。原02F超额恢复、预算重叠、平台执行配置外键阻断继续有效。
## 5 会员与活动
会员权益并非钱包；订单行唯一grant，月度发放唯一(subscription_id,period_index)，当前周期增加使用额外grant唯一(policy revision, subscription, period)，已发放额度不静默减少。订阅起始日/月末锚点、结转/独立包有效期、退款及续费政策待批准。活动价格和商品优惠分开；生效时间服务端半开区间；同一campaign revision关联费率和界面；停止只阻断新增领取，历史结算保留。实际支付/真实退款继续关闭。
## 6 候选接口语义
沿旧/ai/runs、authorize、cancel及billing入口；扩展执行报价/用量详情、会员月度来源、活动规则预览和后台费率草稿，正式URI/OpenAPI下一轮统一。响应必须区分accepted/committed、billing HELD/UNKNOWN/SETTLED/RELEASED及原始用量状态；禁止旧DTO int大数丢精度或null变0。Owner可查看实际用量与等效量，不生成个人扣费账单。
