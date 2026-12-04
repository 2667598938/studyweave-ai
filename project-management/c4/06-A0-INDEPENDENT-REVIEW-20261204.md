# C4 AUTH-A0 独立复核及 A1 准入交接
审计对象 48ed28b9c1d64e65b892addfbd039b532a81e593；开发分支 development/muse-continuous-20261204 未变化；WorkBuddy本地状态未知。本报告为远端源码/日志复核，不运行代码，不签核正式验收。
## 新增问题
- C4-AUD-01 P1: tests/evidence/mvn-debug-surefire-1.1.log (85802bf610c0fb5d0fd6d518b3e2ba888229010f) 明确为离线 plexus-utils:1.1 缺失、插件解析失败，非该次JUnit执行错误。known-issues.md第9条称已补入，故这是历史故障证据，不断言当前仍缺失；需补最新完整非skip测试日志和Surefire XML验证修复。Java TCP/JDBC是另一故障，SockTest2原始证据未核实。
- C4-AUD-02 P1: infra/local/docker-compose.yml (5be151c9a1daf1f77d96610ca2d4a5adc391084f) healthcheck CMD中密码变量不经shell展开，且容器定义MYSQL_PASSWORD而非STUDYWEAVE_DB_PASSWORD。改用受控凭据文件与真实认证SQL探针；mysqladmin ping不能单独证明认证成功；验证正确及错误凭据。
- C4-AUD-03 P1: infra/local/run-isolated-mysql.sh (44ce3a4dbb48dadd536469d8cb4f3f526417294f) 直接拼接密码至SQL，无强制字符校验；命令参数暴露风险。采用仅合成凭据、强制安全格式或安全转义、限制权限并禁止日志记录；禁止自动回退到无密码root用于非首次初始化。
- C4-AUD-04 P2: tests/evidence/run-tests.sh (029831e8b625063f312600c6d273e21832a7d3ca) set -e 导致失败时未输出末尾退出码；以外层受控记录器保存真实退出码、日志、XML，禁止吞错。
- C4-AUD-05 P1: infra/local/stop-isolated-mysql.sh (5ab13a08b292d478b41bdbbe260a633e867b07cd) 直接sudo kill PID，未验证实际进程、datadir、socket；kill -0 权限不足可能误判；等待超时仍声称停止。验证PID身份及隔离实例、超时非零返回，确认停止后方可清理。禁止在共享环境直接执行现有脚本。
- C4-AUD-06 P2: apps/web/src/stores/health.ts (9f4e84f7b020f621863f3397d1f1e6cd0a43be77) 请求无超时，需有限等待、错误态与重试测试。
## 12项独立验收证据状态
原验收表blob 6ef3454dac6d5f1bce86608a8efadd6312c46017；正式通过0/12，不覆盖原表。
|ID|独立复核状态|尚需证据|
|---|---|---|
|A0-01|PARTIAL|最新真实基线及合同读证据|
|A0-02|PARTIAL|完整工具链/依赖闭包/CVE原始记录及最终测试插件解析|
|A0-03|PARTIAL|跳过测试构建与前端构建有日志，完整测试证据缺失|
|A0-04|PARTIAL|重复构建日志存在，完整锁及清洁环境复现缺失|
|A0-05|PARTIAL|隔离实例启动日志存在，空表SQL输出及Compose或获准偏差证据缺失|
|A0-06|BLOCKED|Flyway真实空库迁移、重建|
|A0-07|PARTIAL|正确和错误DB差异、DB断开后readiness非UP|
|A0-08|PARTIAL|全缺失有失败日志；每个变量单独缺失/空白及覆盖配置负例|
|A0-09|PARTIAL|静态loopback不等于运行时禁止出站|
|A0-10|PARTIAL|源码及GET断言，真实HTTP多方法与版本路由证据缺失|
|A0-11|PARTIAL|真实截图未入库，UP态及失败态|
|A0-12|PARTIAL|部分重建日志存在，安全停止/清理、真实卷复建、git diff|
## A1 现有合同门禁
原P7-A1-GATE-STATUS.csv blob f144c393ae481b244244b2c3846af94f26d8a47b：G01 路由唯一权威与实际HTTP；G02 物理DDL及约束；G03 全局锁与真实双连接；G04 事务事件/消费者；G05 49条原验收映射（含22条R9记录）的真实证据；G06 A0独立验收及合同冻结。前五OPEN，G06 BLOCKED。现Owner C4授权与原连续条件授权不等于解除技术门。P7原文明确静态准备已交付，剩余依赖真实环境；不重复制造研究文档冒充收敛。WorkBuddy先整改A0，回传新SHA、实际任务、文件清单及运行证据；ChatGPT核对后再实施满足准入的核心代码。保留原门禁，未修改任何业务代码或main。
