# PRIV-08 R1 数据纠正、删除及撤回（待Owner裁决）
范围：本人数据权利，沿AUTH16/17、PRIV01–07、03G 22/23、S5-E2及S7。非正式物理迁移，不访问真实个人信息。六类命令：CORRECT、RESTRICT、REVOKE、DELETE_RESOURCE、DELETE_SCOPE、CANCEL_PENDING_REQUEST。注销沿AUTH17独立，不以删除请求复活账户；撤回与删除不是同一操作。
## 1 权利语义及权限
本人可改可编辑资料，服务端CAS版本，权威事实错误走来源域纠错，账务追加纠正沿BILL08/10而不覆盖旧分录，评分依据失效重算不篡改作答。本人陈述与推断/教师记录分离，争议先标记待核/限制适用；普通撤回无需Owner审批或余额，拒绝扩大处理、未证身份只受理不交付或删他人数据。不可逆删除冻结精确目标及影响，近期完整认证和本人确认；范围变化重新确认，但已核撤回不能等待删除审批。代理、失去凭据及涉及第三人权利进入真实核验。限制处理不等彻底删除；撤回仅阻所涉用途的新授权，独立合法依据需证据，不能临时换依据规避撤回。可取消的是未提交的请求，不复活已经删除或已撤回的旧许可；重新同意需新权限身份、当前版本。必要权利免费。考试期间受理、限制与撤回不被阻断，涉及答案交付沿PRIV07。继承既有法律研究假设，具体适用与留存例外未重核，不新增法定期限。
## 2 对象与派生处理
单条记忆、聊天、文档、笔记、外发授权、全域范围独立，禁止模糊“全部”自动解释为注销。服务器生成scope manifest：稳定对象/版本/用途/主体、依赖范围、可删除/可能留存/未知、相关在途permit、当前epoch及预览hash；不得暴露第三人对象标识。已撤回正文的AI结果默认整份阻断，能证明独立段落才保留；混合笔记隔离引用段并由本人复核，独立原创/作答保留；失效评分按权威新版本重算。导出、摘要、缓存、向量、日志、对象版本、备份、外部副本均按真实血缘登记，不凭一条DELETE SQL宣称全清。无可靠索引过滤时阻断整个受影响namespace。PRIV09决定保留族、备份恢复与销户库存，不擅定正式留存期限。
## 3 状态分轴与事务
沿现有DeleteCase：REQUESTED→ACCESS_BLOCKED→DRAINING→INVENTORY_RECONCILING→CLEARING→VERIFYING→CLEARED/RESTRICTED_RETENTION；FAILED_RETRYABLE/UNKNOWN保持屏障。另设权利案件受理状态、执行许可状态、外部副本状态、通知交付状态，避免将任一完成当全部完成。候选局部锁序：主体guard→按稳定源ID排序资源/ACL→用途控制头→删除case/目标→幂等回执及outbox；与03G成员guard等全局锁图须S7-B04验证，此处不宣称已冻结全局。Core原子核身份/expected_version/scope_hash、提交限制/epoch/墓碑、登记case与outbox；同键同载荷返回原回执，异载荷409；撤回是限制性单调操作，旧版本开启不可覆盖。事务外调存储/供应商；执行器领取、续租、外部写、发布前逐阶段核fence；过期不等已停止，可能发送保UNKNOWN并查原执行，费用沿BILL10，不能以隐私退款代替清理。
## 4 清理库存闭合
预登记所有预期写入目标及permit（对象版本、multipart、索引世代、缓存等），不可读staging隔离。关闭新写入；确认已发许可不可再写；实际枚举和预登记清单对账，追加迟到目标提高inventory_revision；逐目标删除及独立验证；404或delete marker不是全版本清除证据。CLEARED须权威屏障仍成立、所有旧许可已证关闭、清单与真实库存一致、无未知/失败/留存、验证水位与当前库存修订一致。合法受限留存需理由、范围、到期及最小角色，保留独立清理计划，RESTRICTED_RETENTION不等全清；外部UNKNOWN不伪造成功。迟到副本/新发现残留重开清理并通知，永不恢复旧访问。备份恢复需隔离、现行墓碑/授权水位完整重放、真实库存复核和独立恢复批准，留给PRIV09/S7。
## 5 用户界面及后台
U27权利工作区：左栏分类/请求，主体区域目标预览、受影响用途、已核与未知，底部固定“确认撤回”/“确认删除”按动作区分；不可逆操作单独确认，不以红色状态诱导。请求列表同时展示停止新增处理时间、实际清理、留存与未知。回执超时显示核实原请求。U14文档、U18记忆、U23账务深链不独立建权威；移动320px起无横向溢出，键盘焦点及可读文字状态，危险确认不默认勾选。O23父权利案件，O04沟通，领域执行器负责实际证据，O02适用异常独审，O21限制性止损；Owner不默认读正文、不代用户同意、不以绩效关闭未履约；AI仅解释和草拟，实际写/删除必须本人固定操作。免费必要操作。
## 6 数据及接口候选
沿owner_privacy_requests、sw_document_deletions/targets、memory_control_heads、memory_revocation_markers、领域版本及现有outbox；下列字段字典是增量映射，不创建重复表；S7合并后才冻结真实DDL/FK。接口候选优先复用S5现有 /privacy/memory/{id}/corrections、/withdrawals 及 /v3/kb/documents/{id}/deletion-preview、/deletions、/v3/kb/deletions/{id}；通用父案/限制/纠正路由待合并，不发布第二handler。响应含 request_id、case_id、scope_hash、barrier_receipt、case_version、各轴状态及允许动作；202仅受理；409版本/幂等冲突，403不泄露对象，503权威不可用；UNKNOWN查原请求，不能重发不同键。事件复用S7统一envelope候选 event_id、aggregate_id/version、env、occurred_at、purpose、scope_hash、epoch、最小refs；Consumer按event_id幂等、按aggregate version拒绝旧状态。删除事件不含正文/密钥。
## 7 研究边界
产品合同待Owner批准；物理表、全局锁图、事件、真实数据处理、外部供应商、保留期限、独审及恢复验收均未闭合。仅提供合成隔离实施切片候选，不授权真实删改。所有工程验收NOT_RUN。
