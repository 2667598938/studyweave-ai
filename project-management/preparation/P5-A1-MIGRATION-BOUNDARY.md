# P5 A1旧合同兼容与物理权威收敛（准备，不是冻结）
固定父提交 76a378e5c5b2f06a201f9748e0b8b646e97880c9。A0现行交接与授权不变；A1仍BLOCKED，未开发、未迁移、未启用旧接口。
## 接口
旧R2与P3候选均以/api/v1为基址；真实旧定义含6个认证操作，3个与候选重合。仅A1新协议可作为隔离开发候选；保留旧语义差异及客户端升级义务，不把旧密码/Bearer换成新proof，不生成伪造成功。正式版本切换/适配需实际客户端清单、明确兼容策略、真实HTTP安全证据；现无旧客户端运行证据，不能宣称无兼容用户。另三条refresh/recovery/recovery/confirm不得在A1注册。旧错误404/422、Bearer、响应字段等不能静默投影成新成功。新协议所有鉴权、cookie、Origin/CSRF、当前资格、幂等和原actor校验仍由Core执行。12个请求体合成参考检查通过，不是完整标准校验/实际HTTP。
## 物理
逐182字段行汇总20个逻辑实体及旧同名表证据。三个同名表users/auth_sessions/outbox必须保持单权威；旧会话refresh_hash/family_id/expires_at NOT NULL不可填伪值，新BFF与旧token设计存在实质冲突。A0空库通过后，A1可提出隔离新合同DDL，不能盲执行旧schema。若发现旧数据或schema，先读SHOW CREATE TABLE、索引/列/约束/行数和数据来源，不导出个人数据；实施迁移前需要独立备份恢复、增量/回填证据和授权。旧idempotency_records.user_id必填且旧scope/client_key无法证明匿名链，明确同一命令单权威和非重叠域；禁止用假user_id。旧consents与协议回执是不同事实，不能自动授权可选用途。
02F旧AI预算有受限purpose_code及provider FK，不能自动成为认证采购预算，学生YC亦禁止。R9认证预占、桶关系只为既有候选；正式采购权威及用途/单位待冻结，真实外呼关闭。旧outbox保留event_key、原主键和状态；下一步逐六个事件形成生产事务和消费者准备，不新增权威表。7项历史SQL文本断言实际匹配；无MySQL执行、无真实约束和迁移结论。
## 源锁
- baseline/r2/engineering/contracts/openapi.yaml | e26b932ed4285204ecadcfe42cddb5c3692815a2
- baseline/r2/engineering/contracts/core_schema.sql | 687ca265346686f236d31178a50ef6cffc52dbb2
- specs/02F/contracts/core_additive.sql | 76e7ec948d7cf7a0b4f451fde7b0e0b6b9f48170
- engineering-spec/product-freeze/reviews/AUTH-A1-R8-field-consolidation.csv | d7edbaa8415e714319f7033ed92bc4d6973f7d0a
- project-management/preparation/P3-A1-OPENAPI-CANDIDATE.json | 50e19e44de80a9f21e0a4a6f173bc328f0d142dc
- engineering-spec/S7/05a-sql-table-inventory-base.csv | 0aee3cfd59261ece335b203acf353aad83e27524
- engineering-spec/product-freeze/reviews/AUTH-A1-R9-physical-map.csv | c4e18ea5e4301bfe65d03dfef51837410594cc05
- engineering-spec/product-freeze/reviews/AUTH-A1-R6-constraint-matrix.csv | cd80375fb50ab51150610d128ceeae21782fef84
P3-G01/G02仍OPEN；只有实际运行、兼容资格、DDL及相关验收满足才可关闭。P6事件与消费者准备可独立继续；不因当前准备阻断已授权A0，不启动Muse，不改变队列。
