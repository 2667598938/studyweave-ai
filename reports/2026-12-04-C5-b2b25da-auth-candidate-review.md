# C5 AUTH-A1 候选实现独立审计
日期2026-12-04。审计对象 development/chatgpt-c4-core @ b2b25daa5f14c8b007c4d38e0898afeb06e522a6；上次审计基线 c17dad11eb5cc7c84b406d9b180303937b931b78，ahead 17/behind 0。Muse旧分支48ed28b9c1d64e65b892addfbd039b532a81e593 为准，无新增；控制 d6b256c5e1abf688c99378def9e182da1c255b13；上次审计 b6052d1d652a154c534e91be30317799c754d320。17提交含C5规范及证据，不全为业务实现。
## 实际进展
新增A1候选邮箱验证码、注册、登录、会话、退出、回执、CSRF、限流、outbox/inbox、V1/V2迁移；模拟邮件，替换会话仍501。tests/evidence/run-tests-20261204T122323Z/exit-summary.txt 和 Surefire A1报告支持8 tests/0 failures/errors (A0 2 + A1 6，A1使用MockMvc及开发方隔离MySQL证据)，并发限流与inbox测试已增加。不等于真实浏览器HTTP端到端或全量验收。A1候选说明较最新inbox提交滞后。原12 A0正式验收登记仍NOT_RUN；A1正式验收不得从8项或探针统计推导。
## 上轮问题复核
RV01 缓存统一校验/必要JAR失败有改进；optional JAR code=-1仍被视作成功（与注释fail closed冲突），需补负例。RV02 SQL负例指定错误码，新增故障注入脚本及日志，源码改善，未独立重跑。RV03 DDL失败计入整体失败且保存日志，但失败后仍运行相关探针，G04仅验证G02四表，不能据此判定新schema有效；应跳过失败的依赖探针并核schema。RV04 新IsolationGuard有限制，但仍未约束Spring最终生效配置；下列A1-05。RV05 固定本地tag+digest验证脚本、密码移出healthcheck argv，已改善，直接compose及tag竞态仍需封闭/运行后核镜像ID。RV06 C5取消双ACK/领取硬门，工作分支已明确，不再当开发阻断。RV07 两个SHA256属性已设置，证据文档报告正负例，尚未独立验包。本轮不重报已解决的旧流程约束。
## 重点新增风险（静态审计，未独立运行复现）
|ID|严重度|源码路径|依据及整改|
|---|---|---|---|
|C5-A1-01|P1|apps/core/src/main/java/com/studyweave/a1/AuthService.java verify；A1Exception.java|@Transactional 方法错码UPDATE attempts后抛RuntimeException，默认事务回滚，失败计数可能不持久化；同时验证读取无锁，成功条件UPDATE未检查影响行数。使用明确事务边界和原子条件更新，5次错码持久化及并发验证只成功一次，真实MySQL测试。|
|C5-A1-02|P1|AuthService.java consumeProof/register/login|proof get→put非原子，两个并发调用可能同时消费；内存消耗与DB事务不一致。持久化原子一次消费、绑定用途/主体/环境/过期与回执，同事务或安全补偿；并发及回滚负例。|
|C5-A1-03|P1|AuthService.java sixDigits, issue|Math.random生成OTP，非密码学随机；resend_at仅写入未强制检查，新issue可提前覆盖活跃challenge。使用SecureRandom、原子冷却/次数规则和测试；不得真发信。|
|C5-A1-04|P1|a0/StudyweaveA0Application.java；a1/web/AuthController.java；application.yml；db/migration/V1__a1_core.sql、V2__a1_inbox.sql|scanBasePackages全包、普通@RestController和默认Flyway位置使候选路由与DDL随默认A0启动生效，无显式候选profile；A0-10基础路由、A0-05空库边界不能用A1测试替代。默认仅A0；隔离候选显式profile+独立合成库、默认禁用；保持A0证据可复现。允许继续开发候选，不全局暂停。|
|C5-A1-05|P1|a0/IsolationGuard.java、StudyweaveA0Application.java、application.yml|仅验证原始环境变量后SpringApplication.run(args)，未验证Spring最终生效的datasource/flyway URL或监听地址，配置覆盖风险仍在；当前guard允许localhost及查询参数，表名+任意成功迁移不证明身份，源码表清单未含a1_inbox（与最新提交说明矛盾，须核启动重启）。校验有效配置、隔离库身份和完整迁移清单，拒绝覆盖绕过、关闭baseline-on-migrate或严格限定，重启/负例。|
|C5-A1-06|P1|a1/web/AuthController.java；AuthService.java receiptFor/replayIssue/register/login/logout；V1__a1_core.sql|回执GET仅凭requestKey无主体验证，幂等查询只按环境+key，未校验command/主体/请求摘要；跨命令同key可能返回错误成功或暴露结果；issue重放重算时间而非原值。实施授权/受控匿名凭证、类型与请求绑定、原结果重放及异载荷冲突，跨主体和跨命令负例。|
|C5-A1-07|P1|a1/OutboxRelay.java；V2__a1_inbox.sql|INSERT IGNORE去重只写inbox，没有业务投影原子更新，忽略错误，未比对同ID异payload摘要；不能认定R9-17~19完整。精确处理重复约束、不同载荷隔离、投影+inbox同事务、权威快照与版本规则。|
|C5-A1-08|P1|AuthService.java login/identity/session；AuthController.java|登录未过滤用户状态，未实现会话数上限，替换501；cookie secure=false明确为本地候选，不能启用真实登录。原会话政策、状态撤销、上限并发及TLS/CSRF主体绑定逐项实施。|
|C5-A1-09|P2|infra/local/fetch-maven-deps.py install_artifact；c4-preparation/WorkBuddy/a1-contract-probe/run-all-probes.sh|上述RV01/RV03残余缺口，补完整入口负例，避免探针部分成功造成误解。|
以上为重点增量静态检查，不宣称漏洞已被利用或全部代码审完；未执行仓库代码、未连接真实数据、未修改业务分支。审计只阻断受影响的不安全启用及正式验收，WorkBuddy可继续无冲突候选开发。下一步优先修复OTP/凭证原子性、默认激活隔离和回执授权，后复验其余增量。无新增AI计费/视觉实现可验收。C5仅开发放权，原安全及实际验收不放宽。
