# AUTH-A0 独立审计受理清单（DEV-04 适用模板）
2026-12-04。不是新任务、新门禁或验收通过记录。原验收 [12项](../../engineering-spec/product-freeze/reviews/AUTH-A0-acceptance-R4.csv) 与[P2证据模板](../preparation/P2-A0-ACCEPTANCE-EVIDENCE-TEMPLATE.csv) 是权威；本清单只细化提交证据及独立审计检查。依据现行[D0](../D0-MUSE-CONTINUOUS-DEVELOPMENT-20261204.md)，Muse唯一实施，ChatGPT独立只读审计；A0范围不变，A1已有条件授权，A0独审及A1合同冻结前不得执行其业务代码。
## 1 实际静态核验回执
固定控制提交873bf0abe7e3f33c13bd81402e8dd1afb50f5727，开发分支21bd8fbdee3b4e8512c91a1fce87bf39b17e832c，main 08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6。实际回读P4-SOURCE-LOCK所列19/19 Git blob匹配；A0原5份固定合同与本轮恢复的私有ZIP内部blob匹配5/5。
本轮从Owner文件库恢复一份原交接ZIP副本，64664字节，SHA256 47b32ae665237a6bc63db87c97430d8b7c32cca1db6289e15d76cb1b52d4043a。安全列成员36、展开总166569字节，无绝对/穿越/反斜杠/冒号路径或符号链接/设备文件、无重复成员；CRC全过，清单35/35 SHA256重算一致。包内G0原报告36974字节，SHA256 b928ba0bc5c4a3d8e7dfb7abf5650bddbdaee8f2f1c1f90fdd2ae58a710b776d匹配。不公开入库私有ZIP/报告，不执行包内代码；Muse仍需独立验证本地接收与安全预检，回执不等于安全执行许可。
队列基线77唯一任务、76实施授权、1独审；142条队列内任务依赖边静态无环，无重复依赖；67族全依赖A0-REVIEW和A1但均允许独立合同/静态测试准备。外部条件依赖不纳入静态图，不能宣称全系统依赖已满足。PRACTICE-01错误源路径按P10-01既有纠正及实际blob修正，提交1d72747432864de357f7d750d2d81398265697d6；仅该任务contract locator/ref变化，其他状态、授权、依赖和历史索引不变。源blob 6f39e134631c4e238e0128ec1763412c7ccc9f9e，实际原件路径 research-archive/product-mainline/PRACTICE-01-R1/original/02-PRACTICE-01.md。DEV-02静态快照仍保留当时基线，不能代替最新队列。
## 2 Muse安装结束后的预检与证据受理
按P2原预检执行：实际OS/架构、Java21发行版、Maven wrapper、Node受支持版本、包管理器、Docker/Compose、MySQL8受支持小版本、Redis按需。记录实际输出、版本锁、digest与依赖扫描；不凭安装提示或截图推定版本正确。检查控制最新SHA及Owner停令、当前工作树diff、开发分支、真实Git权限、执行安全确认、构建脚本/CI/secret及运行隔离；禁止盲合并、reset/clean、接触生产。允许可信依赖安装与运行时断网分别受控。预检不满足只阻相关操作，不绕过平台审批。
每次实际受理提交：任务/切片ID、control SHA、work SHA、变更文件及diff、五合同及私包校验、实际工具版本与锁、隔离环境标识、P2原12项逐条实际结果、真实命令/退出码/UTC/脱敏日志及摘要、截图、已知问题、启动停止重建步骤、远端提交/CI状态（如适用）。建议置于开发分支delivery/AUTH-A0/<run-id>/；原私有输入只提供脱敏摘要，不提交包本身。
## 3 原12项独审对照（全部实际 NOT_RUN）
|原ID|应提交的实证|独审关键否决条件|
|---|---|---|
|A0-01|git HEAD、祖先与diff、控制SHA、规范阅读/范围清单|基线未知、越界业务源码或未保留原件|
|A0-02|实际JDK/Maven/Node/Compose/镜像digest、依赖锁及安全扫描|未锁实际版本或使用不支持版本、扫描缺证据|
|A0-03|干净环境Core/Web构建命令与退出码、日志|仅IDE截图/编译失败/未执行完整构建|
|A0-04|重复构建命令、依赖解析一致性及制品差异说明|不可解释的依赖漂移、旧缓存冒充构建|
|A0-05|实际独立MySQL8容器/网络/卷/测试账号、SHOW TABLES|接触非隔离库、存在业务表|
|A0-06|空库唯一迁移工具基线、dry-run及重建日志|执行旧业务DDL、重复工具、生产迁移|
|A0-07|合成错误DB配置、实际readiness响应及状态|连接失败仍假报ready|
|A0-08|缺配置/secret负例、启动/安全失败日志|回退生产、泄密、意外启用|
|A0-09|运行端口/网络配置、真实出站负例|公开端口、可访问外部或生产、仅配置未测|
|A0-10|实际路由检查、health/readiness真实响应、业务负例|账户/AI/支付/Owner业务路由存在或假成功|
|A0-11|真实浏览器shell/error截图、URL/环境/console证据|仅设计稿、虚假登录或伪可用渠道|
|A0-12|一次性合成环境停止/清理/重建实测、diff|破坏其他工作或未重建、没有真实证据|
正例退出码和负例预期退出码分别核对；非零退出码不自动等于失败（须匹配预期负例），零也不自动等于通过。独审可要求复验，不能仅凭Muse自报关闭。
## 4 独立审核结论与后续
每原ID记录实际PASS/FAIL/NOT_RUN/UNKNOWN、证据引用、复核结论、阻断与修复要求；保留失败历史，不覆盖。结论字段：review_id、reviewer、source_sha、implementation_sha、原12项结果、审查时间UTC、scope_findings、unresolved_blockers、decision=ACCEPTED/REJECTED/WAITING_EVIDENCE。当前 WAITING_EVIDENCE，12项NOT_RUN，未启动Muse，未执行构建、代码、Docker或浏览器，未验证Muse安装、远端写入或平台安全确认。独审ACCEPTED后A1还须满足真实合同冻结及适用技术门，无需额外Owner普通实施授权；等待期间Muse可继续无依赖的合同/静态测试准备。生产权限及未批准Q7不变。
