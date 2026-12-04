# C4 WorkBuddy 接管成果独立审计（2026-12-04）
对象 development/chatgpt-c4-core @ c17dad11eb5cc7c84b406d9b180303937b931b78，比较基线16119bc83b253d7aa66d8843be3ed06cfb9f0922，ahead 18，behind 0。原 development/muse-continuous-20261204 仍为48ed28b9c1d64e65b892addfbd039b532a81e593，新增0。原控制分支 d6b256c5e1abf688c99378def9e182da1c255b13，审计父基线3455a370b5cded1328cc43cc66cb2a6af3b1f0c0。18提交包含AI研究原件，不能全部归于WorkBuddy或业务开发。
## 实证及复验
CONTROL-STATE.json rev1 有WorkBuddy ACK，ChatGPT ACK缺失、claims空；历史接管状态已改变。LOCAL-STATUS旧推送阻断不能当现在仍未推送。WorkBuddy整改报告引用原A0-SC审计，证明收到报告并实施部分整改。
tests/evidence/run-tests-20261204T092844Z/{exit-summary.txt,mvn-test.log,surefire-reports/com.studyweave.a0.StudyweaveA0ApplicationTests.txt}互相支持退出0、真实本地MySQL连接、Flyway验证0迁移且空schema、2 tests 0 errors/failures/skips。C4-AUD-01原插件阻塞已有新成功证据；C4-AUD-04测试记录器有实际产物；readiness配置已包含db；前端超时及Compose认证探针源码有变更；截图两份已入库但本轮未视觉检验。证据由开发方产生，本轮独立读取，未独立执行。原报告宣称12/12复验PASS，正式表仍12 NOT_RUN；不将其改成独立PASS。
A0-SC-01 代理新增白名单/限流/超时，有改进，仍需HTTPS-only/受控客户端及关闭证据；SC-02 未闭环（下述F01）；SC-03仅文档SHA512，无wrapper自动校验。A1 G02/G03/G04 候选报告22/4/6通过、G05 9/49候选映射、40未跑；latest提交声称全部探针74/74（22+4+6+10+21+11），不是正式验收，缺可核查全量原始执行输出；AI R2-R6为研究而非业务代码。
## 新发现及剩余整改
|编号|严重度|路径|发现、整改及复验|
|---|---|---|---|
|C4-RV-01|P1|infra/local/fetch-maven-deps.py install_artifact|已有POM/JAR直接绕过fetch/verify_artifact，JAR缺失404仍成功，不符合SC-02整改主张。所有缓存及下载均统一校验，按实际构件类型拒绝必要JAR缺失；固定可信源，测试完整安装入口而非仅fetch函数，保留缺失/篡改负例。|
|C4-RV-02|P1|c4-preparation/WorkBuddy/a1-contract-probe/run.sh sql_fail|任何mysql非零退出均算预期约束拒绝，网络断开、权限、语法错误也可能假PASS；断言具体SQLSTATE/错误码及前后数据库状态；测试故障注入。|
|C4-RV-03|P1|c4-preparation/WorkBuddy/a1-contract-probe/run-all-probes.sh|G03/G04 schema加载退出码未检查，可能沿用旧表继续并得到错误全通过；逐步fail-fast，检查实际隔离库、schema指纹、所有命令退出码，保存原始日志。|
|C4-RV-04|P1|apps/core/src/main/java/com/studyweave/a0/StudyweaveA0Application.java + application.yml|仍只验证环境变量非空，未验证真实生效数据源为获准隔离库，baseline-on-migrate=true；禁止非隔离host/schema与配置覆盖绕过，拒绝非空业务库，提供负例。未执行对外连接。|
|C4-RV-05|P1|infra/local/docker-compose.yml|镜像环境变量可任意覆盖，默认digest不是强制锁，健康探针密码仍通过进程参数；限制允许的digest，拒绝未批准镜像并采用受控凭据文件。|
|C4-RV-06|P1|project-management/c4/CONTROL-STATE.json + 04-HANDOFF.md|C4分支已有业务底座整改及准备成果，但账本只有WB ACK、无claim，正式开发控制入口仍指旧Muse分支；防止跨代理写同一ref或漏审，需双方确认实际工作分支、最新HEAD及文件归属，补齐双ACK/领取，不重置现有成果；不将旧分支无变化误报无开发。|
|C4-RV-07|P2|apps/core/.mvn/wrapper/DISTRIBUTION-CHECKSUMS.md + properties|SC-03缺口仍OPEN；可信SHA512验证发行包之后可计算SHA256用于wrapper pin（无需从SHA512反推）；wrapper自身也需可信来源与校验。|
## 正式验收证据判断（非最终签核）
A0-01部分：交接基线与实际执行提交绑定不足；02部分：工具链偏差、依赖完整性与CVE；03有2项真实集成测试日志，待完整干净Core/Web构建与最终SHA绑定；04部分：需同一修订重复干净构建；05部分：报告有空库描述，需原SQL及digest、偏差证据；06真实Flyway空schema运行已有日志，需空库重建SQL及最终SHA绑定；07正例有日志与测试，负例、断开恢复原HTTP证据待核；08部分：报告描述全缺失，逐项缺失/空白及覆盖负例待补；09部分：loopback快照不证明出站禁止，socat偏差未独立接受；10已有8个GET 404集成测试，多方法原HTTP记录待核；11截图存在未视觉查验，DOM/真实运行记录待核；12部分：需完整清理重建命令、退出码、卷及git diff证据。
原验收登记12 NOT_RUN，正式独立验收尚未签核0/12；不以74探针替代。A1合同未冻结，49项实际仍NOT_RUN，不关闭G01–G06。仅对列明关键文件及证据做重点静态复审，非18提交全部文件逐项完审；研究文件、截图和其余证据尚需专项审计。不得以缺证宣称开发方造假。只写本脱敏审计报告，不修改任何开发、控制或main分支、不运行仓库代码。
