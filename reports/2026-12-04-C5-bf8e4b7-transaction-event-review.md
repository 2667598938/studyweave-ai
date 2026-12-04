# C5 AUTH-A1 第二轮独立审计：回执、事务与事件消费者
日期：2026-12-04。开发基线 b2b25daa5f14c8b007c4d38e0898afeb06e522a6；被审提交 bf8e4b71408f580f03547e9a334485c090878a60；新增3提交、19变更文件。原Muse分支48ed28b9c1d64e65b892addfbd039b532a81e593无新增；控制分支d6b256c5e1abf688c99378def9e182da1c255b13未变；审计父提交95815fba746639cebcb2f5d5a4f2261a891bd5bd。沿C5自主开发，报告不新增审批。
## 实证
tests/evidence/run-tests-20261204T122626Z/exit-summary.txt、mvn-test.log、Surefire报告相符：10 tests、0 failures/errors/skips，BUILD SUCCESS，MySQL 8.0隔离地址，Flyway已验证3项迁移，当前schema版本3。A0 2项+A1 8项；A1采用MockMvc，不是全部HTTP/浏览器验收。V3新增projection_state、projection_gap，IsolationGuard表清单已含inbox及V3表，上一报告A1-05中清单缺失部分已修复；最终有效配置隔离仍未解决。候选说明登记15/22候选证据、2探针、2部分、2未实现、1禁用，0正式PASS。
## 新发现（静态分析；未执行仓库代码）
|编号|级别|路径/依据|整改与验收|
|---|---|---|---|
|C5-TX-01|P1|apps/core/src/main/java/com/studyweave/a1/AuthService.java:101-158,228-295,512-537|beginReceipt/completeReceipt均在业务@Transactional事务内，进程崩溃或回滚时同一事务内UNKNOWN不会必然持久化；当前测试直接插入UNKNOWN行，不是崩溃恢复。以原合同明确可靠意图/业务提交/恢复边界；通过故障注入证明提交未知时可核查且不重做副作用，不以普通失败等同UNKNOWN。|
|C5-TX-02|P1|AuthService.java:512-537|INSERT IGNORE的返回值未检查，UNKNOWN被terminalReceipt过滤后直接继续执行，未确保唯一执行权；completeReceipt无状态/执行者条件。并发同key及UNKNOWN恢复可能重复副作用或覆盖结果。用原子领取/请求指纹/状态CAS与唯一业务约束，冲突与恢复分离，真实双连接测试只产生一次逻辑效果。|
|C5-TX-03|P1|AuthService.java:146-150,257-293,521-537|业务响应自行生成request_id，beginReceipt也独立生成，completeReceipt不更新；首次响应和回执/重放可能不一致。统一一次生成的权威请求标识，验证成功、拒绝、重试和回执逐字段一致。|
|C5-EV-01|P1|apps/core/src/main/java/com/studyweave/a1/OutboxRelay.java:69-142|投影先非锁定读版本再无条件upsert；并发或同版本不同事件会发生错误分类，缺乏数据库层单调推进约束。以真实双连接并发测试证明同聚合版本单调、不同事件处理规则及事务原子性；不得以串行测试代替。|
|C5-EV-02|P1|OutboxRelay.java drain/appliedVersion；apps/core/src/main/resources/db/migration/V2__a1_inbox.sql、V3__a1_projection_state.sql|投影/缺口表的聚合键及查询未包含environment，inbox也无environment。相同聚合标识跨环境可能共享版本；与原环境隔离要求对账，使用环境维度贯穿键、查询、去重、唯一性和迁移，跨环境负例。|
|C5-EV-03|P1|OutboxRelay.java drain/appliedVersion/touchState；V3__a1_projection_state.sql|DDL为BIGINT UNSIGNED，但Java以longValue和signed long比较/加1，超2^63-1时无法保持U64语义。使用精确U64表示及边界检查，实测2^63、2^64-1、超界和末版本，避免把DDL探针当应用验证。|
|C5-EV-04|P1|OutboxRelay.java drain/recordGap|gap仍在待消费查询，按event_id固定LIMIT；持续缺口可能占满批次，饿死后续可处理事件。未实现权威快照恢复与gap关闭，报告亦承认。增加受控重试/缺口隔离及恢复游标，验证大量gap、正常事件仍推进、恢复后gap正确关闭。|
|C5-DB-01|P1|apps/core/src/main/resources/db/migration/V1__a1_core.sql:85-94|会话的user与identity各自外键仅保证存在，未强制identity归属同一user；应按原模型使用组合外键或可验证的等效事务不变量，负例证明同环境不同用户不能错绑。|
## 上轮遗留复验
A1-01/02/03：AuthService错码事务回滚、proof get/put非原子、Math.random与重发冷却尚未整改；A1-04：默认A0启动隔离候选未见变化；A1-05：表清单修正，生效配置隔离未完成；A1-06：新增UNKNOWN但主体与命令绑定仍不足；A1-07：版本及gap候选已推进，同ID异载荷核对和真实权威投影仍不足；A1-08/09：相关文件本轮未变，仍待核实/整改。不将原问题重复计为新发现。
## 验收和边界
本轮新增8项静态发现，均P1，未证明已发生数据泄露或生产故障。A1 15/22为候选证据而非PASS，原12项A0、49项A1正式验收未签核，不关闭原门禁。建议优先OTP/凭证及默认隔离，再整改本轮事务/事件，正常无冲突研发继续。没有实际执行仓库代码、连接真实数据、修改开发分支/控制分支/main；仅归档审计文档。未逐行审完全部19个变更文件，未独立重跑集成测试、视觉验收或AI计费。
