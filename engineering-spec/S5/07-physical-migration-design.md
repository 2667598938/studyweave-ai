# S5 R2 · 物理数据迁移设计（B/C）
固定基线 945c70934d4a4ec9df7d9897903394f8b87a29aa。实际读取R2 core_schema、02B/02C/02D/02F core_additive、02C/02D API_NOTES、02C/02F OpenAPI路径、02C events及S5 R1。06的24个实体变更为候选物理字典，不是可直接执行SQL；旧SQL中已存在的表不重建。所有ULID继承CHAR(26) ascii_bin；U64为BIGINT UNSIGNED，版本/金额API十进制字符串。日期UTC DATETIME(6)；环境及枚举受控；类型JSON按固定schema验证。公共列created_at/updated_at、审计、索引名称与完整FK在DDL评审补齐。
## 新确认的结构冲突与修正
R2 quota_reservations.price_version_id NOT NULL FK model_price_versions；02B model_dispatch_permits.reservation_id NOT NULL UNIQUE FK quota_reservations；02C billing_cost_holds以reservation_id为主键。故免费外部学生请求不能通过旧学生permit，不能借Owner平台permit或创建虚假0余额hold。选定候选：保留02B学生出站身份，cost_hold/permit引用稳定execution，正额才附钱包预占，零价仍受学生授权、真实成本及活动限制。Owner沿02F专用许可，两者共享归一化execution统计，但绝不混用授权。02F platform_ai_authorization_targets.bundle_id实际上可空，早先“强制bundle外键”表述不准确；问题是非评测purpose缺经验证的通用profile及绑定合同。eval用途仍要求真实bundle；非eval应绑定真实profile，绝不造假bundle。原生产阻断保留至实施和验证。
R2 orders单商品版本、无order_items，D15 order_line唯一键须适配：当前使用order_id；将来多行商品扩展后才引入真实order_line并映射既有单行；不创建假行号或重复发放。memberships.id作为当前订阅身份，每笔购买的续期/合并规则尚待S6。原grant_key唯一，增加source link作为可核查来源，不重建钱包。
## Expand–backfill–switch–contract
M0 停启用生产收费，盘点实际SHOW CREATE TABLE、约束名、历史状态、外键孤儿及版本；保留备份与恢复点。现无实际数据库证据。
M1 增06父/子类型表、nullable迁移列及索引；原写路径暂不扩大。外部旧价格/证据按真实引用建立唯一映射；禁止根据当下价格重算历史。legacy cost/settlement保留；历史execution映射需依据原request/run/step真实关系，无法映射隔离待对账，不伪造run或step。非完整历史不强行填NOT NULL。
M2 对每个旧价目、预占、许可、成本hold、终态证据及ledger检查一对一及金额；建立新视图读取验证，双读不是双写。新路径的账本和终态证据须Core同事务唯一写。02F原平台settlement为平台成本权威，新execution统计引用它，不再扣成本。迁移已存在的旧学生终态不得重放RESERVE/SETTLE。旧价目发布兼容读取仅投影。
M3 在隔离MySQL重建新FK及CHECK；学生正额=有reservation；学生零价=无reservation；外部=有适用许可与成本hold；本地=无供应商permit。跨表条件由固定事务+数据库FK共同保证，不能靠nullable字段自动安全。新quote与旧quote不得同时生效；由单一服务选择合同版本，并标明切换点。旧 /internal/quota/* 拒绝绕过，/internal/billing/* 合并同一handler；保留客户端读取映射。若旧版本客户端不理解零价/UNKNOWN，要求升级或安全拒绝。
M4 先隔离测试再受控切换；切换后历史账本保持不可变。回滚必须先关闭新领取、对账在途、冻结写入并验证旧版本能读取新数据；不能简单DROP新表或回滚为旧扣费路径。新模式已经写入而旧版无法理解时只能前向修复。旧FK收缩必须逐项证明不再需要，未知迁移不得启用。
## 事务锁序候选
为避免发布与领取竞态，所有涉及有效配置的Core写事务先获取同环境release_heads（初期粗粒度门，性能待测），再继承02D provider→circuit→credential→binding→model control→route head→tariff/cost→cost budget→活动额度scope→wallet→run control→task budget→grant→execution/reservation/allocation→permit→hold→证据/ledger/outbox的相对顺序。平台02F预算/授权锁与独立本地资源锁的最终嵌入位置仍需逐事务核准，当前不是可执行全局锁序；任何仍先持后级再取release head的旧路径禁止同时启用。活动修订切换不应重置同一活动承诺的总限额，按共享限额identity迁移。采用版本CAS，不持事务外呼。
## 合同冻结门
实际SQL迁移、数据库锁顺序、完整OpenAPI合并、历史数据回填、02F合法profile、商品政策与支付均未完成。禁止据此启动生产。08接口片段、09事件片段和10迁移矩阵仅支撑下一轮集成。

S7 R1实表核查修订：原06 execution_consents不是历史表，统一扩展02C billing_consents，保留已有唯一预算与初始报价绑定、ONCE/TASK及步骤限制；新执行报价的类型化绑定需专项迁移，平台授权继续02F。详见S7/13，不建立第二授权体系。
