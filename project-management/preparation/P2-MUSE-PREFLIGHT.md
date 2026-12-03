# Muse A0预检操作合同（准备模板，不启动实施）
只有当前队列明确允许AUTH-A0、现行Muse入口已发布正式交接，才执行后续隔离操作。P2当前仍准备中。检查不满足就停止该步骤；其余准备可继续。不新增功能或改变A0原合同。

## 1. 只读版本与原件核验
- 检查 git remote -v（脱敏输出），git status --porcelain=v1，git rev-parse HEAD，git branch --show-current，git diff --stat；不reset、clean、覆盖已有工作。
- fetch origin main及origin research/archive-learn-cross-r1-r7-20261202（只fetch，不合并）；读取最新队列与签核。记录实际HEAD、父提交、工作树及差异。原分支名含research是保留历史，不能跟旧main入口。
- 下载私有原始交接ZIP到非仓库临时目录，用SHA256校验 47b32ae665237a6bc63db87c97430d8b7c32cca1db6289e15d76cb1b52d4043a；安全列成员并拒绝绝对路径、路径穿越、符号链接/设备文件、异常大小后再解压；逐份SHA256SUMS核对；G0报告 b928ba0bc5c4a3d8e7dfb7abf5650bddbdaee8f2f1c1f90fdd2ae58a710b776d。禁止把该私有包或报告复制进公开仓库。
- 从最新受控ref git show <ref>:<path> 读取合同；git hash-object --no-filters 对本地原件核验；五份固定预期见P2回执和队列。旧ZIP START-HERE不构成现行实施权限。

## 2. 环境和安全预检（Muse实际执行时）
- 记录OS、架构、JDK/Maven wrapper、Node/包管理器、Docker/Compose实际版本；使用受支持版本与可信官方registry，记录patch/digest/锁文件、许可证和安全检查输出；当前不填虚构版本。
- 为A0单独工作树、独立Compose项目名、内部网络/测试卷/非生产账号；确认未注入生产.env、令牌和数据；只绑定loopback，运行时阻止外网；构建依赖下载与运行时出站分别控制。用安全合成值验证失败关闭，不记录秘密。
- Core仅health/readiness，Web基础shell及错误页面；MySQL 8系列空库迁移工具演练，Redis仅按需；不要执行历史DDL、建业务表或真实登录/邮件/支付/AI。PostgreSQL候选不影响A0原MySQL范围。
- 先证明隔离及输入完整，再开始原A0实现。12项验收逐项保留原命令、退出码、原日志、版本及截图；不把缺证据写PASS。复用P2-A0-ACCEPTANCE-EVIDENCE-TEMPLATE.csv，另提交真实diff/文件清单、启动停止重建说明和阻断。禁止自动进入A1或自行验收。
