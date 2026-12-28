# 第一阶段工程交接 · 2026-12-28

[开发计划](../project-management/DEVELOPMENT-PLAN.md) · [任务表](../project-management/TASK-REGISTER.csv) · [设计规范](../docs/implementation/design-system.md) · [A0 验收](../engineering-spec/product-freeze/reviews/AUTH-A0-acceptance-R4.csv)

## 保存位置与恢复

本轮额度不足，已结束构建并保存工作。main 同步计划、状态及设计文档。源代码在原工作区本地分支 `phase1/engineering-foundation`，工程检查点 `101175081b86af953aa5c0a733fb79f060395552`，基于 main `68074e57`。**只有远端 main 时，需同时取得随交接提供的增量 Git 包**。现有分支先核对工作树及最近提交，不覆盖未提交内容。

在含原基线的完整克隆中，缺少该分支时可从本轮提供的包恢复。以下路径对应原工作区。新机器按实际下载位置调整。

```sh
git status -sb
git fetch origin main
git bundle verify /workspace/studyweave/studyweave-ai-phase1.bundle
git fetch /workspace/studyweave/studyweave-ai-phase1.bundle refs/heads/phase1/engineering-foundation
git switch -c phase1/engineering-foundation FETCH_HEAD
git log -1 --oneline
```

原包 SHA-256 为 `0a36131715fb836673bf2b328c04161291ad3c1bb184867aa9c47ce6dae7482c`。增量包只含源码检查点。交接文档可用 `git show origin/main:handoff/NEXT-TASKS.md` 查看。

## 已做与待办

1. 先读现有源码与 [A0 隔离要求](../engineering-spec/product-freeze/reviews/AUTH-A0-implementation-handoff-R4.md)。已核对原 5 份合同 blob。历史开发分支 `development/muse-continuous-20261204` 的 `48ed28b9` 有早期底座，`development/codex-c6-unified` 的 `de64f6d2` 有后续业务实现；研究分支 `research/archive-learn-cross-r1-r7-20261202` 的 `d6b256c5` 有 77 项队列。先比对差异，保留原分支及证据。main 的 10 项身份队列仅描述本轮范围。
2. Core 已用 JDK 21 和 Maven Wrapper 3.9.16 打包成功。启动和单测尚未验证。先复查 Spring Boot 3.5.16 的维护资格及依赖风险，补测试后在 apps/core 执行 `./mvnw -B -ntp clean verify`。新环境需提供 JDK 21，不依赖旧机器临时路径。
3. Web 已用 Node 24 与 npm 构建，依赖审计报告 0 个已知漏洞。apps/web 下执行 `npm ci --ignore-scripts && npm run build`。先补 tests/*.test.mjs，再运行 `npm test`。开发端口 15173，预览 14173，代理到 127.0.0.1:18765。待测错误、重试与恢复，补桌面及窄屏截图。
4. **下一步优先跑通隔离环境。** Docker 与 Compose 可用，临时容器探测发现 internal 网络直接映射回环端口无法访问，已清理探测容器。下一步验证本地 Unix 套接字转接或等价隔离入口，再编写 infra/local 启停与重建脚本。保持仅回环访问、运行时禁止外网。独立 MySQL 8 库及用户 sw_a0，密码通过 SW_A0_DB_PASSWORD 临时注入，默认 127.0.0.1:13306，容器内可用 db:3306。只对一次性空库运行 `java -jar target/studyweave-a0.jar verify-empty`。
5. 实测无配置拒启、数据库不可达时就绪失败、恢复后就绪成功、业务路径不可用、HTTPS 与来源限制、出站负例、清理重建和第二次构建。记录命令、退出码及脱敏证据，按 A0 12 项独立复核。未实测项目保持 NOT_RUN。尚未启动第二阶段或生产发布。
