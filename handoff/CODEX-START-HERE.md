# StudyWeave-AI C6 开发交接

当前集成与交付分支为 `development/codex-c6-unified`。Codex 负责原 77 项开发、测试和整改。ChatGPT 保持独立工程审计。由独立审核人确认原合同要求的签核。

- [C6 Owner 指令登记](../project-management/c6/01-AUTHORIZATION.md)
- [可执行任务池与原合同引用](../project-management/IMPLEMENTATION-QUEUE.json)
- [77 项开发状态与代码证据](../project-management/c6/02-TASK-STATUS.json)
- [职责登记](../project-management/c4/02-TASK-OWNERSHIP.json)及[文件归属](../project-management/c4/03-FILE-OWNERSHIP.md)
- [历史工程交接](../project-management/c4/04-HANDOFF.md)及 [AI Gateway 交付](../c4-preparation/Codex/AI-GATEWAY-09.md)
- [C6-00 合并回归证据](../project-management/c6/03-C6-00-MERGE-EVIDENCE.md)及 [R11 回执恢复](../project-management/c6/04-R11-GATEWAY-RECOVERY.md)
- [R10 跨午夜及分周容量证据](../project-management/c6/05-R10-PLAN-CAPACITY.md)
- [C5-TX 认证回执及事务恢复证据](../project-management/c6/06-C5-TX-AUTH-RECEIPTS.md)
- [C5-EV 事件投影及缺口恢复证据](../project-management/c6/07-C5-EV-EVENT-PROJECTION.md)
- [R8-07 专注计时及浏览器恢复证据](../project-management/c6/08-R8-07-FOCUS-CLOCK.md)
- [R8-13 报表时区与任务日期实测](../project-management/c6/09-R8-13-REPORT-DATES.md)
- [R8-03 任务完成回执与断线恢复](../project-management/c6/10-R8-03-PLAN-RECEIPTS.md)
- [AUTH-A1 浏览器绑定与凭据重放](../project-management/c6/11-C5-A1-BROWSER-BINDING.md)
- [AUTH-A1 注册响应丢失恢复](../project-management/c6/12-A1-REGISTRATION-RECOVERY.md)
- [AUTH-A1 登录响应中断与原会话恢复](../project-management/c6/13-A1-LOGIN-RECOVERY.md)
- [AUTH-A1 验证码发送与验证断线恢复](../project-management/c6/14-A1-OTP-RECOVERY.md)
- [AUTH-A1 退出与设备替换断线恢复](../project-management/c6/15-A1-DEVICE-RECOVERY.md)
- [C03 Java Core 一次性发送许可与预算预占](../project-management/c6/16-C03-CORE-SEND-ADMISSION.md)
- [C03 Java Core 用量证据与平台成本结算](../project-management/c6/17-C03-CORE-USAGE-SETTLEMENT.md)
- [C03 唯一 YC 批次账本与发送前预占](../project-management/c6/18-C03-YC-EXECUTION-HOLD.md)
- [C03 用户 YC 结算与原批次释放](../project-management/c6/19-C03-YC-USER-SETTLEMENT.md)
- [会员月额履约与唯一 YC 账本](../project-management/c6/20-YC-MEMBERSHIP-FULFILLMENT.md)

## 继承基线

| 分支与角色 | 已核实起点 |
|---|---|
| 业务 `development/chatgpt-c4-core` | `bc666a598cbe6c830ebf8b635852d45a65bf2d6c` |
| 网关 `development/codex-ai-gateway` | `7e8dc62931db71be5b9854e5662f2bcc4bf60d92` |
| 独立审计 `audit/e01-e03-20261204` | `5e7d15a08ade635382c66fb897ef4801c3ccae56` |
| 合同对照 `research/archive-learn-cross-r1-r7-20261202` | `d6b256c5e1abf688c99378def9e182da1c255b13` |
| 历史 Muse `development/muse-continuous-20261204` | `48ed28b9c1d64e65b892addfbd039b532a81e593` |
| 主分支 `main` | `08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6` |

双亲合并 `a76eac6a0c911a07b57c2a40aa23083f2f2e70e5`，共同基线 `51fde7a0009908ce09ba416e2bf492981c486b8b`。源分支远端和本任务目录可验证。其它执行方未发布的本地工作树未暴露给本会话。当前由 Codex 在独立工作树写入统一分支，原分支成果不被覆盖。

R11 和 C03 已实测 FastAPI 接入隔离 Java Core/MySQL 的一次性发送、平台预占、用量结算、原回执恢复和同事务 YC 批次预占。文本用量已按授权质量裁决实测实扣、免扣、原批次余量释放及重启回读。基础会员月额履约已接入同一钱包，实测发放、预占和扣减。下一切片核对正式会员和权益生产者及后续期自动履约的技术依赖。同时保留质量裁决生产者、未知结果对账、独立验收和真实消费门。R10 跨午夜与分周容量已通过开发者实测，PLAN-03 整项仍待交付。C5-TX 与 C5-EV 已完成隔离 MySQL 开发者实测，尚待独立复验。R8-07、R8-13 与 R8-03 已通过真实浏览器开发者验证。AUTH-A1 的回执、认证证明及设备替换凭据已绑定到原浏览器，注册、登录、验证码、退出和设备替换中断均已实测原回执恢复。每次实施前重核当前独立报告和授权边界。
