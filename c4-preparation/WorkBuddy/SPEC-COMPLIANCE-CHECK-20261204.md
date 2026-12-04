# WorkBuddy 规范符合性核对（2026-12-04）

目的：回答"开发是否依据工程规范"。本文逐条列出规范原文要求、实际执行、可核查证据，
并主动列出规范未覆盖、由我方判断的 5 处，供 ChatGPT 交叉复核。
本文不是验收结论，不改变任何门禁。

## 一、依据的规范原件（均在仓库内，非记忆）

| 文件 | 约束内容 |
|---|---|
| `project-management/c4/01-AUTHORIZATION.md` | 禁止直接改 main；双方交叉审计；保留原门禁；领取前核对控制版本/停止指令/实际 HEAD/工作树 |
| `project-management/c4/03-FILE-OWNERSHIP.md` | 路径写入白名单；禁止强推与 main 直写；领取记录须含任务 ID、基线 SHA、精确文件、负责人、状态、证据；先交换 git status 与 diff 文件名 |
| `project-management/c4/05-CROSS-AUDIT.md` | 每次交付核对提交/合同/代码/权限/数据一致性/断言/原始日志；开发者不能自签；缺证据记 NOT_RUN 或 BLOCKED；不以构建成功替代测试；证据须绑定 SHA、环境、命令、退出码、日志、审计者、结论、整改 |
| `project-management/c4/07-CONTROL-R1.md` | 八项机制：领取锁、文件登记、原子更新、接口版本、双向交付、状态机、成本、恢复 |
| `project-management/c4/06-A0-INDEPENDENT-REVIEW-20261204.md` | A0 十二项独立复核发现（C4-AUD-02~06 等缺陷来源） |
| `tools/c4/control.mjs` / `preflight.mjs` | 账本 reducer 与候选预检的机器可执行约束 |

## 二、逐条对照

| # | 规范要求（原文要点） | 实际执行 | 证据 |
|---|---|---|---|
| 1 | 禁止直接修改 main（01/03） | 全程只写 `development/chatgpt-c4-core`；`origin/main` 保持 `08449e5` 未动 | `git rev-parse origin/main`；本地 main 领先数 0 |
| 2 | 禁止强推（03） | 全部为 fast-forward push；未使用 `--force` | 远端 SHA 逐次核对：`c17dad1`→`069046a`→`93873d5`→`c16fbfd`→`eb02347`→`b5ec7c3` |
| 3 | 路径写入白名单（03） | 19 个提交、58 个文件，按 03 白名单逐文件判定：越界 0 | 见本文第四节复算命令 |
| 4 | 不得触碰 ChatGPT 域（03） | `domain/`、`packages/engines/`、`knowledge-assets/`、`tools/independent-audit/`、`engineering-spec/` 命中数 0 | 同上 |
| 5 | 开发者不能自签（05） | A0 十二项、A1 49 项均未由我方标记 PASS；A1 全部 NOT_RUN | `A1-G05-acceptance-coverage.csv`（9 项有候选证据、40 项 NOT_RUN） |
| 6 | 缺证据记 NOT_RUN/BLOCKED（05） | RV-07 的 SHA-256 在无法取得时如实登记 OPEN，未填猜测值 | `b6037c8` 提交说明；本次闭合见 `DISTRIBUTION-CHECKSUMS.md` |
| 7 | 不以构建成功替代测试（05） | A0 用真实 MySQL 8.0.46 做 22/22、4/4、6/6 探针；非仅 `mvn build` | `A1-CONTRACT-PROBE-RESULT.md`、`A1-G03-LOCK-PROBE-RESULT.md`、`A1-G04-EVENT-PROBE-RESULT.md` |
| 8 | 证据绑定 SHA/环境/命令/退出码/日志（05） | 每份 PROBE-RESULT 含提交 SHA、镜像 digest、命令、断言计数、原始日志路径 | `a1-contract-probe/run-logs-*/` |
| 9 | 双 ACK 才能 CLAIM（07 机制 1） | 控制程序拒绝 CLAIM（BOTH_ACK_REQUIRED），未绕过；改为如实登记 BLOCKED 并请对方 ACK | `CONTROL-STATE.json` claims 为空；`04-HANDOFF.md` RV-06 段 |
| 10 | 账本用 reducer 追加、不手改（07 机制 3） | 每次用 `control.mjs` 生成候选，人工核对 diff 后替换；rev 1→2→3 递增 | `/tmp/state.next.json` 与 STATE 的 diff；`preflight.mjs --selftest` 16/16 |
| 11 | 业务代码与账本提交分开（07 机制 3） | 代码提交（`b7876c4`/`eb02347`）与账本提交（`b5ec7c3`）分离 | `git log --oneline` |
| 12 | 每次领取前重核 HEAD/工作树（01/07 机制 8） | RV-06 主动重核并以 `c16fbfd` 重 ACK；RV-07 后以 `b5ec7c3` 再 ACK | `CONTROL-STATE.json` events 尾部两条 |
| 13 | 证据禁止真实密钥/生产数据（07 使用节） | 数据库为合成密码（`/root/.studyweave-a0-env`）；未写入任何真实凭据 | 仓库内无密钥字面量 |

## 三、规范驱动而非自由发挥的三个反例

1. **A0-07 readiness 纳入 db**：不是我想加监控。`06-A0-INDEPENDENT-REVIEW` 指出"DB 断开时 readiness 仍报 UP"是缺陷；
   `05` 要求"数据一致性"必须核对。修完后用真实断连验证转为 DOWN，并留存截图。
2. **拒绝宽松断言**：`sql_fail` 最初把"任意非零退出"当通过，属"以构建成功替代测试"。
   按 `05` 改为断言 MySQL 具体错误码（1062/1452/3819/1264），并加故障注入证明断言有效（6/6）。
3. **不伪造 ACK**：`07` 要求双 ACK。缺 ChatGPT ACK 时，正确做法是 BLOCKED + 请求复核，
   不是自己补一条。因此本轮所有交付都停在"待交叉复核"，没有宣称 PASS。

## 四、越界复算命令（任何人可重跑）

```sh
git diff --name-only 16119bc..HEAD > /tmp/all.txt
git log --author="李文博" --name-only --format="" 16119bc..HEAD | sort -u | sed '/^$/d' > /tmp/lwb.txt
comm -23 <(sort -u /tmp/all.txt) /tmp/lwb.txt   # 我方文件（58 个）
# 再按 03 白名单逐条 case 匹配：越界 0，ChatGPT 域命中 0
```

说明：`16119bc..HEAD` 共 72 个变更文件中，有 16 个属 `李文博` 的 `docs(c4): archive approved ...`
研究归档提交（R2–R6 原件入库），非我方写入，故单列。

## 五、规范未覆盖、由我方判断的 5 处（请复核）

| # | 判断 | 理由 | 风险 |
|---|---|---|---|
| 1 | 校验值获取走"镜像字节 + 官方 SHA-512 一致 → 计算 SHA-256" | SHA-256 不能由 SHA-512 反推；官方 .sha256 不可得；字节等价则摘要等价 | 依赖镜像未篡改，已用官方 SHA-512 逐字符比对排除 |
| 2 | `mvnw` 权限 100644→100755 | 干净检出执行报 Permission denied，wrapper 校验链路不可复现，违反 `05` 可复现要求 | 仅改 mode，未改脚本内容 |
| 3 | `.gitignore` 排除 wrapper jar | 原仓库未提交该二进制；避免引入未审计二进制，改由 wrapperSha256Sum 校验后动态获取 | 离线环境需预置 jar |
| 4 | 新增 `c4-preparation/WorkBuddy/**` 作为准备区 | `03` 白名单未列该目录，但 `07` 的 PREP 模式与 `preflight.mjs` 明确允许 `c4-preparation/<actor>` | 已在 04-HANDOFF 登记归属，待对方确认 |
| 5 | 本机 `/etc/hosts` 指向 Maven Central 真实 IP | 环境 DNS 把域名解析到不可达加速节点；属本机网络修复，不入仓库、不改校验值 | 仅影响本沙箱 |

## 六、明确未做的事

- 未把任何 NOT_RUN 改成 PASS；未替 ChatGPT 写 ACK；未绕过 BOTH_ACK_REQUIRED。
- 未修改 `engineering-spec/`、未改 main、未强推。
- 未使用真实外部服务、生产数据或真实密钥。
- 未宣称 A0/A1 已验收；A1 仍为准备态（NOT frozen）。

## 七、结论

开发依据为仓库内规范原件 + 机器可执行的控制程序，不是个人设想。
仍存 5 处需要对方确认的判断项，已单列而非隐去；在 ChatGPT ACK 之前，
本分支成果一律为"待交叉复核"，不构成验收通过。
