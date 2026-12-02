# AUTH-A0 隔离基础工程 · Owner已授权，豆包可立即开始
基线规范90996195019d69243b916e2dda10393b7dc5d264；最新远程d5aa18addbad9f05e7d8bc4824b27bb18d24680c。本包和AUTH-G0报告原件必须实际下载解压；报告已收到、A1 NOT_READY不阻A0。A0不等待PRIV11/后续研究。
## 1 范围与规范继承
继承docs/ARCHITECTURE.md、baseline/r2/engineering/05_BACKEND_JAVA.md、CONTRIBUTING、engineering-spec/START_HERE、ACCOUNT01 unified/final、AUTH01–20、S1/S2/S5/S7。记录读证据path/blob/段落/需求/冲突/拟映射；R3、R4原候选及报告同时保留。先核clone真实head，核新增文档非源码；从当前安全祖先新建本地feature/auth-a0-foundation候选分支，不推。若已存在同名分支勿覆盖，报告后确定独立名称。
## 2 工程目录及依赖
候选根目录apps/core（Java21、Spring Boot 3.x受支持版本，Maven wrapper）；apps/web（Vue3、TS、Vite、Pinia，选定单一包管理器及锁）；infra/local（隔离Compose）；tests/evidence（脱敏命令与输出）；docs/implementation（规范映射）。不移动原baseline/specs。MySQL 8系列受支持小版本、Redis仅容量/缓存辅助（如不需要不启动）；不新建AI服务。具体patch、镜像digest、JDK发行版、Maven、Node LTS和依赖许可/CVE证据先列清单，锁实际解析版本；无网络/不支持时停止该步骤并报告，不盲选latest。不改框架或数据库品种。ORM/JDBC选择与A1显式事务兼容，A0只验证连接，不写认证repository；不得同时引入两套ORM。Flyway或原规范选定的唯一迁移工具；只在一次性空库验证迁移工具基线、失败可重建，不执行历史R2 SQL或建业务表。具体生产迁移/回滚由A1后另审。
## 3 隔离及最低运行
独立项目名、容器网络、数据库/账号/卷，不使用生产环境文件；只绑定loopback、拒绝运行时外网；安装依赖可用可信官方registry，禁止传秘密。安全默认配置缺失拒启；测试fixture专用，禁止提交密钥；构建日志脱敏。Core health/readiness返回实际健康而非假业务，非health业务路由404/禁用；Vue仅基础shell和错误页面，不做登录UI假成功、账户、验证码、AI或Owner页面。合成HTTPS测试及Origin边界，健康不泄漏配置。测试启动、停机、数据库连接失败时readiness失败，空库一致性、构建可复现、最小端到端页面打开及访问边界。A0不需要真实邮件sink外网，也不做验证码接口。
## 4 交付
返回实际git diff、完整文件列表、环境/镜像/依赖锁和版本清单、构建与启动/测试命令原输出及退出码、数据库空库检查、断网及缺配置负例、前端基础截图、已知问题、启动/停止/重建步骤；所有未运行项目NOT_RUN，不能称生产READY。允许本地提交用于审查，不允许任何GitHub推送或合并。ChatGPT审查A0证据后向Owner单独提交A1合同及实施确认。