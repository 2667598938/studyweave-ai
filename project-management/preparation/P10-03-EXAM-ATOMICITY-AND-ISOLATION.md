# P10-03 · 独立测验、模考共享锁、草稿与提交工程候选
2026-12-04。28条原状态转移（P02 12、P03 16）已保留于P10-03-EXAM-TRANSITION-TRACE.csv，提交2fd74c9f13a56aec1f666ce4ccd47e11408566d8，blob99c75bcc6005aab90c4ffa2e56c9f369d5ab36c5。P02原矩阵没有actual列，本表NOT_RUN为新增工程追踪，不改原文；P03原状态全NOT_RUN。来源：P02/P03原合同见P10-01锁；R2 core_schema 687ca265346686f236d31178a50ef6cffc52dbb2；OpenAPI e26b932ed4285204ecadcfe42cddb5c3692815a2；S5/20 0ee83638a5452fdbd6dad6c48673a37f90a8d8a4；S5/13 5a16e527f199af892fd089e07d9d10004ef35ded；P9-04交付隔离合同。
## 1. 权威轴与原字段差异
|轴|唯一权威候选|旧字段兼容及限制|
|---|---|---|
|预览|P02/P03冻结候选、资格及题序hash|不在旧exam_runs.started_at非空时创建虚假活动事实；PREVIEW/READY/BLOCKED为预览而非评分|
|活动场次|exam_runs user_id/mode/state/started_at/deadline_at/submitted_at/version；S5扩rule_version/exam_epoch_at_start/end_reason/final_submission_ref|独立限时或不限时及严格模考模式分别校验；仅原权威结束，客户端离开不结束|
|考试锁|S5 principal_security_heads PK(user_id,environment), exam_epoch及exam_run_id|P02/P03共享一活动头；不能仅凭ix_exam_user非唯一索引证明唯一；环境隔离不可被当作绕锁路径|
|试题快照|exam_items exam_id/ordinal唯一，question_version_id、points；源纸卷/蓝图/规则/量表/材料版本及顺序|题面冻结但当前撤权/安全门仍生效；不暗换；物理引用及分值精度需全局冻结|
|草稿|服务端每item当前已确认版本/序号及写租约，客户端本地草稿另层|原R2未从已读表证明完整草稿/租约实体，待S7全量定位；不得借learning_attempts改写原答|
|终态提交|唯一exam_run final_submission_ref及原提交摘要、源快照、水位、receipt|自动/手动共一事实；原答不可变；EXPIRED可包含真实自动交卷事实，但不是普通SUBMITTED状态偷换|
|评分及证据|P04评分、P06派生证据，分别有版本|PENDING/PARTIAL/FINAL/UNDER_REVIEW及VERIFIED_PLATFORM/EXPOSED/UNVERIFIED/INVALID独立，不凭状态直接推导能力|
## 2. Core原子命令候选
原POST /exams（createExam）、GET /exams/{exam_id}（readExam）、POST /exams/{exam_id}/submit（submitExam）复用唯一handler；新增预览、save/takeover/receipt/abandon能力先对账全仓原合同再冻结API，不注册同义接口。服务端主体来自认证而非payload。请求稳定键、服务端规范化hash、预览及expected_version、写租约版本；所有目标对象绑定主体，异主体拒读写。局部候选锁序：当前principal security head→exam_run→按ordinal排序的草稿/冻结提交；实际源撤权、计时、任务、审批及其他域锁图待全局无环证明，不持锁等待外部AI。
开始：本人确认固定预览；重验当前题目及规则/源权利、答案与独立资格、活动头及在途保护；同事务建立run、冻结items、提升exam_epoch并绑定唯一头、写outbox/receipt；失败回滚无孤儿头、重复原请求不建第二场。预览期不向学生交付题干或隐藏答案。读当前场次重验权限；旧设备可读的内容亦需当前锁保护。
保存：服务端核租约、当前run/version、item归属及原截止；CAS持久化原草稿，返回确认水位；客户端时钟不证明已保存。换端本人确认并轮换租约，旧租约拒写；不静默覆盖冲突。截止前成功持久化为候选原规则，边界按服务端可核时点；实际事务竞争和精度需验。不限时24h无活动只是候选需预告和版本化，不是硬编码。严格模考暂停/断线不延长deadline。
交卷：本人确认或权威到期；锁同一头/run，读取合法持久化水位；冻结一次提交、原答/摘要/终态、关闭写入并更新安全头/epoch及outbox/receipt。手动与自动竞争只可有一次有效提交，原终态优先。若同键同hash重放返回原回执，异hash冲突；未知查原operation及最终事实，不因网络超时解锁或再开。到期迟到草稿仅合法私有查看，不纳入评分。异常中止、质量事故及重考保留原记录、曝光、审计和理由，不复活旧场；新测验新身份。P04再读冻结提交评分，绝不由客户端终态写分。
## 3. 全入口隔离
原P02要求平台范围内跨设备限制当前题及可识别等价变式；不承诺外部设备无作弊。覆盖全局AI、页面助手、检索、笔记、题库解析、实验轨迹、生成UI、缓存/附件/导出/通知、可访问名称、评分预览。身份/题族未知拒绝相关解题请求或仅提供合法非解题功能。开始后在途AI和SSE在取数、工具执行、输出交付及读取时重验当前exam_epoch及源权限；旧快照不是通行证。已在外部保存的旧副本不能保证远程销毁，原事前可控缓存处理及风险提示保留。AI不得代答、开始、交卷、解除锁。普通导航/保存/计时/必要故障支持免费；不能凭失败回执扣重复费用。
## 4. 可执行验收候选（NOT_RUN）
- 两个连接分别开始独立测验/模考：唯一活动头、唯一真实开始回执；失败者无孤儿run；同key换payload拒绝；采集双连接事务及SQL断言。
- 开始请求成功但响应丢失：刷新、不同设备重复查询原operation，原题序/截止/头不变；不建立第二场。
- 正常保存→旧端租约轮换→旧端重放：旧写拒绝，服务端原确认水位及原答不变，冲突明确。
- 截止前/等于/截止后草稿与自动提交并发：按冻结时点策略只纳入合格持久化草稿；原终态唯一；客户端改时钟无影响。
- 手动交卷与到期竞争、丢响应、重复提交：仅一个最终摘要及提交事实；重复同key同hash原回执；异hash拒绝；P04消费者去重。
- 考试启动与在途AI取数/流式回答并发、跨页面/账号设备/读屏/缓存读取：有效锁下无平台答案交付；记录实际用户可见响应、当前epoch及拒绝；未知保持限制。
- 源撤题/权限撤回、Owner事故及异常恢复：禁止新开始；进行中不换题；真实作废/合法终态保留，绝不伪造分数；回滚旧策略不能复活资格。
- 纯离线作答、超时草稿及评分未决：不得标已交卷/独立已核，迟到可合法查看；待评显示真实状态。
未运行任何实际HTTP/MySQL/并发/浏览器及真实考试资格验证。全局锁图、字段级迁移、消费者、S7及LEARN-CROSS均OPEN。下一P10-04评分、复评与事故修订。
