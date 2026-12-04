# P13-02 会员、商品、合同、活动工程候选
2026-12-04。源MEM01–16、ACCOUNT02及O16见P13-01，43权益/22生命周期/42原语详原追踪。R2 DDL 687ca265346686f236d31178a50ef6cffc52dbb2；S5/06 b9f9e41070145d83dfbf179a2cf4687172d3e8fa。非实施。
## 物理差异及唯一权威
products UQ(sku)、product_versions UQ(product_id,revision) amount_minor/currency/grant_yc/period_days/terms：保留稳定SKU及不可变revision；旧period_days不能表示整月日历、grant_yc不能表示多来源组件。增类型化周期、权益43项引用、履约/售后/成本/费率及manifest版本；历史明确日数者不可猜月数。orders单product_version，附赠为独立义务组件，非购物车。memberships order_id NOT NULL UNIQUE无法表示完整非现金赠送、续期/升级事件及唯一主合同；候选稳定合同+真实来源子型+主体主合同head及分段/预约槽，不能伪造现金单。原S5 membership_periods UQ(membership_id,period_index)保持，grant_id仅BASE关联；增独立benefit及升级义务稳定键，grant_origin_links的来源唯一约束延续，不用policy version作义务身份。资源容量及角色独立，会员不等AI资格或Owner角色。FREE/VIP1普通月额仅LOCAL_MODEL（FREE无默认月额）；本地工具独立合格包/优惠；VIP2+外部按实际矩阵及当前出站授权，VIP4才多模型/长任务候选。
## 日历及额度
实际成功激活时刻为anchor；原Asia/Shanghai候选，UTC权威。B_i=anchor原日期直接加i月，目标月日=min(原日,月底)，非在截断日递推。[B_i,B_i+1)；1/3/12期。例2028-01-31 10:00→02-29→03-31→04-30；非闰02-28，03-31恢复。例仅夹具。首期合同/权益/BASE grant同一Core激活事务或验证统一门；付款独立已成立，不因激活失败抹掉。后续期唯一(contract,period,BASE)，应发不是余额，欠发在合法期内补；过期走救济。TARGET_PERIOD_TOTAL=max(0,T-E)，E同口径已成立承诺含欠发，例100000→目标130000→140000仅30000+10000而非30000+40000。ADD_ONCE/PER_PERIOD按benefit+发生项；版本只追溯。旧承诺及scope/保护价不减。完整赠送本人领取且无冲突，赠送预约暂缓，部分体验独立lot；付费预约和实际激活分离。
## 商品及变更
候选10/30/60/100元、10/30/50/75万YC，季95%、年85%；12固定SKU候选；购包6/18/50元及自定义6–50整数元待验。不得配置生效为真实价。整数分、YC整数，真实成本/合同/供给/资格/预算与价格分离。单scope净收N、直接费用D、目标贡献m，B=N(1-m)-D，K每百万成本，Gmax=floor(B*10^6/K)仅B>=0,K>0且完整证据；多scope取合法组合最坏负担，长期无期限购包及退出另门。可比升级按原分段参考价剩余时间权重，现金ceil一次分、YC同口径ceil一次整数YC，原期限/账期/已有lot保留；负差/不可比拒绝。迟延按实际生效不超报价，多收走原币退款。降级默认到期，预约槽唯一，不能擅自即时重置。相邻真实续期沿原锚点，间断新anchor并足期或救济。
## 发布及活动
O16商品/合同、O24活动、O12价目、O18发行、O19展示、O02审批。原S5 release_manifests及members完整版本快照+审批hash、环境、实际预算、当前依赖、预检/激活CAS/传播/回执分开。回滚为新版本，不追溯旧合同或复活权限。活动42注册原语组合而非任意脚本，冻结规则、受众、真实触发、稳定(campaign,reward node,recipient,occurrence)，预算原子预占，合格领取本人确认，真实履约逐组件；停止阻新、保留已成立义务。最低合法现金优惠默认不叠加；实际AI优惠冻结可比集合，P13-04。已验L1单人，L2真实独审，E限制，O02 Q7保留。普通手工和必要权利免费。Owner工作AI真实计量个人扣0。
## 实测证据
43权益逐项资格正负样本；1/3/12月、闰日、重复worker/付款/激活崩溃、欠发/已过期、目标增益和升级并发、未来预约、活动领取竞态及实际成本压力。需真实Core头、事务/ledger、原付款/非现金义务、manifest和权限、真实前端。旧SKU/合同/发额无法证实的隔离。全部NOT_RUN；未冻结生产参数。
