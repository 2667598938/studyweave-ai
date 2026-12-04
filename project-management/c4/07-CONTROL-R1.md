# C4 可执行协同控制层 R1
权威任务池不替换，责任表blob d0d01d86271d37dec17d116a2b5e6ae2896f1091；实际计数ChatGPT 45、WorkBuddy 32（纠正上一轮44/33）。本层是协同账本，不是产品验收权威。现有授权、依赖、停止指令与原门禁优先。
## 八项机制
1. 任务领取锁：CONTROL-STATE.json中单任务唯一活跃claim；双代理先ACK实际HEAD、分支、dirty及证据。领取必须匹配负责人、基线、合同证据；A0之外IMPLEMENT暂拒绝，待原门通过后单独版本化准入表，不能凭字符串解门。
2. 文件登记：精确相对路径、拒绝路径穿越、大小写及祖先冲突；对方dirty与其他活跃claim重叠拒绝；保护原合同、控制文件与CI；路径所有权还需人工依据03清单核对。新增文件先领取，重命名两端登记。
3. 原子更新：共享权威暂定 development/chatgpt-c4-core 的 CONTROL-STATE.json，双方只在读取该分支最新SHA后用reducer生成候选；以该SHA为唯一父提交，仅fast-forward更新同一ref。并发兄弟提交只允许一个成功；失败必须重新读取和重算，不rebase旧事件、不force、不覆盖。业务代码与账本提交分开。工具不自行执行git、不自动触发CI。实际远端双写竞争尚未测试。
4. 接口版本：DELIVER必须记录interface_version/interface_diff；未变更明确none；共享接口以原OpenAPI/事件合同为唯一权威，破坏性变更先由双方核对，不得用登记代替冻结。
5. 双向交付：DELIVER绑定提交SHA、证据、实际变更文件；接收方从账本DELIVERED筛选；实际git diff须与登记独立核对；未领取文件拒绝。REVIEW绑定同一SHA，不得自审；CHANGES_REQUIRED返工重新交付。
6. 状态机：CLAIMED→IN_PROGRESS→DELIVERED→REVIEWED→CLOSED；BLOCKED可续接，CHANGES_REQUIRED可返工，对方明确取消可释放。CLOSED仅协调关闭，绝非正式验收PASS。未完成占用不自动过期，不抢锁。
7. 成本：COST记录WorkBuddy真实增量扣分、周期、唯一观察ID、证据；40000仅规划值，实际余额未知，人工核对账单；不同周期不混加，不能将余额快照当增量。达到计划80%提醒，100%暂停非必要新工作（人工执行，不影响安全修复）。
8. 恢复：每次新会话先读取最新控制SHA、任务表、原授权、原门禁、未完成claim/DELIVERED与双方真实HEAD。旧会话不得复用陈旧状态。事件日志和rev支持追溯；ACK需每次领取及续接前重新核实，不自动认定本地清洁。
## 使用
Node 18+；node tools/c4/control.mjs --selftest；node tools/c4/control.mjs STATE.json EVENT.json 输出候选JSON，失败退出非零。人工核对候选差异及远端父SHA再提交；禁止将重定向直接覆盖输入文件。初始账本空，未替WorkBuddy伪造ACK。事件actor为声明值，实际身份须由可信GitHub权限/人工核对；本工具不提供签名身份认证、服务器强制门禁或自动化hook。未经交叉审计不得宣称强制生效。工作区未提交文件只能由各自如实报告。所有证据禁止真实密钥/生产数据。
