# P4 Muse正式开发首切片最终交接（2026-12-04）
固定输入 cd3e4e9e44063f27f6a48fa5b5b73bf612557846；main 08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6 保持只读。依据[新Owner单线指令](../D0-MUSE-SINGLE-TRACK-20261204.md)和原[限定恢复授权](../D0-OWNER-RESUME-20261204.md)：ChatGPT已先完成D0首切片准备，Muse后续为唯一开发执行者；不再扩展功能或并行开发。此交接仅启用原已授权A0的领取/预检资格，不增加任何业务或生产权限。以本提交远端回读一致及后续无新停止指令为前提。

## 1 已完成准备与核验证据
|阶段|固定远端提交|回读|
|---|---|---|
|P0 单线及入口|8581d5ddf107e1ec918cee7290fbce32389d21e8|16/16|
|P1 来源和门禁|ccedf9b1c65cc89ced354e43017f9a087e8bd273|6/6|
|P2 原始材料|4af7204cecb6d2373ddedae80ce27e235a632807|7/7|
|P3 A1既有候选收敛|cd3e4e9e44063f27f6a48fa5b5b73bf612557846|9/9|
P1：67族签核路径索引、34项门禁分配；不是67族全部语义冻结。P2：原ZIP 64664字节，CRC通过，35/35清单SHA256匹配，私有报告与原件一致，5/5 A0固定合同Blob匹配。P3：9操作/16 schema，63行错误/54组状态，141/141限定静态检查；3条旧认证路由冲突仍OPEN，实际DDL/消费者/锁/HTTP未验证，A1未冻结。原件源锁[见清单](P4-SOURCE-LOCK.csv)（19个固定路径；A1候选仅供准备）。
本次准入针对首个隔离底座，不等于全系统开发合同冻结或生产许可。所有实际软件验收NOT_RUN或未知。

## 2 Muse执行顺序（唯一正式入口）
1. 从授权独立分支 research/archive-learn-cross-r1-r7-20261202 读取最新 [任务池](../IMPLEMENTATION-QUEUE.json)、本交接、[原A0合同](../../engineering-spec/product-freeze/reviews/AUTH-A0-implementation-handoff-R4.md)及[预检](P2-MUSE-PREFLIGHT.md)。先只fetch，核真实HEAD/工作树/祖先及最新Owner停令，保持已有未提交工作。不自动合并main、不重置。
2. 私下取得原ZIP（含原G0报告），按[P2回执](P2-A0-INPUT-RECEIPT.md)及固定摘要核验，解压至非仓库位置。Muse实际收到原件及具备本地访问尚未验证。原ZIP内旧START-HERE是历史，执行权威以现行P4和队列为准。禁止把原包/私有报告推到公开仓库。
3. 本地隔离、受支持依赖/镜像及运行安全检查满足才开始原A0。使用独立本地开发分支（原合同feature/auth-a0-foundation候选，重名不覆盖），Core Java21/Spring Boot 3.x，Vue3/TS/Vite/Pinia，MySQL 8系列空库，Redis按需。PostgreSQL是旧候选差异，不得自行改全局架构；A0不启用AI、认证业务、真实邮件/支付/生产或真实用户数据。
4. 完成原A0范围和[12项验收](../../engineering-spec/product-freeze/reviews/AUTH-A0-acceptance-R4.csv)，使用[P2证据模板](P2-A0-ACCEPTANCE-EVIDENCE-TEMPLATE.csv)返回实际环境/依赖锁、代码diff、文件清单、命令/退出码/原日志、截图、未运行项、启动/停机/重建及风险。只在获准范围开发，允许本地提交，远端业务代码推送/合并未授权。
5. 停止实施，交ChatGPT独立只读审计；不并行研究、不自批结果、不自动进入A1。A1只有原A0证据验收、相关合同/实际DDL和安全门通过、原授权要求满足后才可放行；无需重新研究已批准产品规则。若原件、环境、基线或安全门不符，提交阻断证据，不能伪造通过。

## 3 最终准入状态
P0–P4文档准备、范围、首切片合同及原件已具备；P4自身须远端逐文件核验。队列1 READY（仅Muse A0，含预检条件），1 WAITING_EVIDENCE（独立审计），1 BLOCKED（A1），7 PAUSED。尚未观测Muse实际运行或12项实际验收；A0 READY不是测试通过。OWNER-02 Q7暂缓、OWNER-CROSS 0/24、LEARN-CROSS、S7原风险均未关闭。真实支付、数据、外发、生产发布保持禁止。扩展性研究冻结；后续按已批准范围逐切片验收与实现，不以未来全部功能作为A0前置。

## 4 远端核验
[固定P4提交回读回执](P4-REMOTE-VERIFICATION.md)：18/18文件，19/19源锁，main不变。首切片文档交接成立，本地预检仍须实际执行。
