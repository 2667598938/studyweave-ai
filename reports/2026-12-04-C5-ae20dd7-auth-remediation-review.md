# C5 AUTH-A1 第三轮独立复审：认证整改与并发边界
日期2026-12-04。开发提交 ae20dd78738018a19311112c3f2f2df291aa79aa；上轮基线 bf8e4b71408f580f03547e9a334485c090878a60，新增4提交。旧Muse分支48ed28b9c1d64e65b892addfbd039b532a81e593及控制分支d6b256c5e1abf688c99378def9e182da1c255b13未变。独立审计父提交0704a278a608e93ca5bc8d815612bddb115ec799。
## 实证
WorkBuddy整改原件 c4-preparation/WorkBuddy/AUDIT-C5-A1-REMEDIATION.md 引用95815fb审计。tests/evidence/run-tests-20261204T124425Z/exit-summary.txt 与mvn-test.log支持23 tests、0 failures/errors/skips、BUILD SUCCESS；A0 2+3+4、A1 12+2，Flyway验证5迁移，当前版本5。独立读取而非独立执行。开发方明确未整改A1-09、回执主体授权、原始重放时间、proof持久化、会话替换及TLS/CSRF绑定等未完成。
## 原9项复验
A1-01：REQUIRES_NEW持久化串行失败计数，成功状态更新检查行数，已有5次失败计数测试；并发边界仍待修复（R01/R02）。
A1-02：ConcurrentHashMap.compute原子消费，同进程双线程测试报告一胜一拒；持久化及业务事务耦合未解决。
A1-03：SecureRandom已替代Math.random，串行60秒冷却有证据；并发冷却残余（R03）。
A1-04：A1组件条件化、迁移目录分离，默认路由404/无bean有测试；实际默认启动与迁移隔离尚未独立验证（R04）。
A1-05：增加EffectiveConfigGuard、表清单齐全；实际连接前校验及严格目标匹配未解决（R05）。
A1-06：V4请求摘要/命令绑定，冲突测试通过报告；主体授权、旧NULL摘要、并发领取与原时间重放未闭环。
A1-07：V5冲突表，已有同ID异payload检查与测试报告；不等于事件真实权威投影及完整消费。上轮EV-01~04（并发版本、环境隔离、U64、gap恢复）未见对应完整修复。
A1-08：登录ACTIVE过滤、会话cap与可配置Secure Cookie已增加；上限语义及并发有效性待验证（R06），既有会话状态校验缺口（R07）。501保留。
A1-09：开发方确认未整改，不重复计数。上轮TX-01~03及DB-01仍无完整解决证据。
## 新增/细化残余（不重复计入原问题总数）
|编号|级别|路径|证据、整改|
|---|---|---|---|
|C5-R3-01|P1|apps/core/src/main/java/com/studyweave/a1/AuthService.java:230-270|失败计数UPDATE不限制state、attempts或expires_at，正确码UPDATE只检查state；并发失败/成功可能在旧快照下超过阈值或过期后成功。以数据库原子状态/计数/时间条件串行裁决，补真实双连接边界测试。关联A1-01。|
|C5-R3-02|P1|AuthService.java:100,210-270；apps/core/src/main/resources/application.yml|外层事务占连接、REQUIRES_NEW再取连接，Hikari池最大2；并发错码可引发连接池饥饿/超时，串行测试不覆盖。重构事务边界而非仅扩大池，验证并发失败计数与可用性。|
|C5-R3-03|P1|AuthService.java:141-196|冷却读取先于bucket锁定，非锁定查询与后续写分离，并发请求可能同时通过冷却。冷却检查和占用在同一受控锁/原子条件内，统一resend_at与配置时间，增加真实60秒并发测试。关联A1-03。|
|C5-R3-04|P1|apps/core/src/test/java/com/studyweave/a0/A0DefaultProfileTest.java；a0/StudyweaveA0Application.java；application.yml|默认profile测试显式关闭Flyway且未调用main，不能证明真实A0空库默认启动。main仅读取系统属性/环境profile且contains匹配，忽略CLI profile及Spring最终配置，可能误判。默认A0与A1使用隔离独立库；按最终生效profile严格校验，在真实进程验证默认空库、显式候选启动、重启及非法配置。默认缺失迁移忽略规则也应限于明确场景。|
|C5-R3-05|P1|a0/EffectiveConfigGuard.java:requireAllowedTarget；application.yml|在DataSource.getConnection后才校验且使用url.contains，不能保证严格host/port/schema；未验证单独Flyway连接目标或初始化先后，单测仅mock metadata。连接和迁移之前严格解析所有实际配置与允许目标，拒绝未批准参数及覆盖，mock与隔离真实进程负例同时验证；错误信息脱敏。关联A1-05。|
|C5-R3-06|P1|AuthService.java:enforceSessionCap|用户行锁前已有一致性读，默认REPEATABLE READ下之后普通COUNT可能仍使用旧快照；cap并发测试缺失，固定5还需与原多设备10会话政策逐层对账，不能擅自改变产品规则。采用当前读或原子占用、明确限额作用域，真实并发验证。|
|C5-R3-07|P1|AuthService.java:419-443|session查询仅校验会话ACTIVE和idle到期，未验证已关联账号当前ACTIVE；账号禁用后的既有会话可能仍获认可。统一账号/身份状态、会话版本及撤销权限，补禁用后访问负例。关联A1-08。|
本轮新增及细化残余验证点，共7条整改记录；不与历史开放问题重复累计为独立缺陷总数。未观察实际利用、泄露或生产事故。当前只审候选实现与相关证据，未全部逐行审完、未运行仓库代码。正式A0/A1验收仍未签核；C5自主开发继续，不新增审批，不提前启用不安全路径。仅归档脱敏审计文档，不修改业务、控制、main。
