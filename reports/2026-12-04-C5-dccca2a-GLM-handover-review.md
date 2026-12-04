# C5 GLM接管及AUTH-A1第四轮独立复审
日期2026-12-04。被审开发分支 development/chatgpt-c4-core @ dccca2ad706b873c7a554c15009a8b8d0975459b；上轮ae20dd78738018a19311112c3f2f2df291aa79aa，新增3提交，无落后。旧Muse分支48ed28b9c1d64e65b892addfbd039b532a81e593、控制分支d6b256c5e1abf688c99378def9e182da1c255b13未变。审计父提交c9620d7606a9f0f918a3020ceef6417a80996443。
## 接管与证据
c4-preparation/WorkBuddy/LOCAL-STATUS-20261204.json rev2明确登记GLM接管；整改报告增补也明确引用上轮审计，证明远端存在接管及整改记录。不能由此确认实际运行模型身份或WorkBuddy进程已停止；LOCAL-STATUS的PENDING为历史状态，当前提交已入库。04-HANDOFF主体仍使用WorkBuddy历史名称，后续交接注明即可，不另设门禁。
tests/evidence/run-tests-20261204T133718Z/exit-summary.txt 与mvn-test.log一致：41 tests、0 failures/errors/skips、BUILD SUCCESS；A0 23（含14项配置/解析单测及4项guard单测），A1 18。不是41项真实端到端测试。JDK21.0.13.1，MariaDB11.8.9兼容环境，不是原合同MySQL8.0.46；Flyway日志明确警告当前MariaDB版本未经该版本支持测试。V1-V6已验证。process-a0-a1-20261204T134415Z/summary.txt及a1-process-startup.log提供真实java -jar启动与迁移证据，报告默认A0 readiness200、认证404、空业务表，显式a1 profile后V6与bootstrap200。此为开发方证据，未独立运行。summary称10张a1表，但V1七张、V2一张、V3两张、V5一张、V6一张共12张，需补原始SHOW TABLES/COUNT查询及输出解释（V4仅ALTER）。不得以兼容环境替代MySQL8正式验收。
## 上轮复验
R3-01：错码与成功均原子条件UPDATE，计数/状态/有效期条件具备；开发方10并发失败测试支持进展。R3-02：issue/verify移除外层事务并调整池10，旧嵌套连接饥饿路径缓解，产生多语句原子性新回归（GLM-01）。R3-03：V6独立锁行实现冷却，报告10并发1成功9拒绝，源码支持。R3-04：精确profile token、CLI解析及进程证据明显改善，仍须核实际表数量、重启与覆盖组合。R3-05：严格JdbcTarget和环境处理器已增加，独立Flyway URL与原始/有效目标一致性未检查（GLM-02）。R3-06：cap10、用户锁及当前读已改善；报告预置10会话再登录，不是双连接同时登录完整证明。R3-07：session加入ACTIVE及绝对到期检查，已有负例报告。A1-09：optional JAR仅404豁免、DDL失败跳过依赖探针已有修改与报告，不重复登记。EV-01：投影upsert单调保护有所改善，原非锁定分类/真实投影问题未闭环；EV-02~04未见完整修复。TX-01~03、DB-01仍开放；A1-06主体绑定、proof持久化、真实会话替换仍明确未做。
## 新增/细化问题
|ID|级别|路径与依据|建议|
|---|---|---|---|
|C5-GLM-01|P1|apps/core/src/main/java/com/studyweave/a1/AuthService.java:136-194,251-336|移除外层事务后，冷却占用、小时/日额度、旧挑战失效、新挑战写入、模拟发送、回执完成分别提交；日额度拒绝或后续失败可留下已消耗小时额度、冷却及旧挑战失效；验证状态VERIFIED与proof/回执也不原子。原TX-01/02仍未解决，不能用全请求autocommit作为正确性方案。以短而完整的受控事务、可靠意图、原子额度预占/取消与事务后受控发送实现；故障注入逐边界验证。|
|C5-GLM-02|P1|apps/core/src/main/java/com/studyweave/a0/EffectiveConfigEnvironmentPostProcessor.java；StudyweaveA0Application.java；application.yml|环境处理器只查spring.datasource.url与server.address，未限制spring.flyway.url等独立连接属性；main的表身份检查使用原始环境URL，可能与最终URL指向不同获准schema。明确单一有效目标与所有实际连接属性，禁止未获准覆盖及独立迁移连接，检查schema身份、迁移历史及profile一致性；测试仅合成配置/隔离实例，不连接真实外部库。关联R3-05。|
|C5-GLM-03|P1|AuthService.java:466-485；apps/core/src/main/java/com/studyweave/a1/web/AuthController.java:78-94|配置声明保持登录7天空闲/30天绝对，但实际keep分支写idle_expires_at=absolute，并返回相同错误摘要；cookie仍固定12小时，普通24h及保持30d与浏览器期限不一致。对账原合同，统一服务端空闲/绝对及cookie生命周期、续期规则，补受控时钟、真实浏览器及过期负例。|
|C5-GLM-04|P1|AuthService.java:258,715-766|verify的request_digest由挑战ID与低熵验证码做普通SHA256并持久化，未使用受控密钥；不应引入可离线猜测低熵秘密的旁路摘要。采用域分离的有密钥摘要或合同批准的安全绑定，不存可恢复认证秘密；脱敏测试、迁移旧摘要与密钥管理。|
|C5-GLM-05|P2|tests/evidence/process-a0-a1-20261204T134415Z/summary.txt；db/migration-a1/V1..V6|表数量报告10与迁移静态计数12不一致，补实际SQL、输出及固定SHA、命令退出码；不得推断伪造。|
本轮5条新增/细化记录（4P1、1P2），不与历史缺陷重复累计。未发现已证实P0；未完成全部变更文件逐行审计、未执行仓库代码、未独立启动MySQL8或真实浏览器。原A0/A1正式验收未签核；不降低门禁，不暂停无依赖研发。仅写审计报告，不修改开发、控制、main。
