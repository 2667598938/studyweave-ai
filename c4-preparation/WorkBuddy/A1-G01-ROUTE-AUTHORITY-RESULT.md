# A1 G01 路由唯一权威 — 准备态核实结果

日期：2026-12-04
状态：**静态前置 PASS / 动态证据 NOT_RUN**（G01 未关闭，不得记为通过）
门禁编号：P3-G01（`project-management/preparation/P3-A1-REMAINING-GATES.csv`）

## 1. 合同依据（只读，未修改）

`project-management/preparation/P5-A1-LEGACY-ROUTE-MATRIX.csv` 定义 6 条旧路由的归属：

| 旧路由 | A1 操作 | A1 是否拥有 | 处置要求 |
|---|---|---|---|
| `POST /api/v1/auth/register` | `authA1_register` | 是 | 同一路径只注册**一个** A1 handler |
| `POST /api/v1/auth/login` | `authA1_login` | 是 | 只登记 A1 handler，不得签发 Bearer |
| `POST /api/v1/auth/logout` | `authA1_logout` | 是 | 单一撤销事务 |
| `POST /api/v1/auth/refresh` | `NONE` | **否** | **禁止注册旧 handler** |
| `POST /api/v1/auth/recovery` | `NONE` | **否** | A1 不支持恢复 |
| `POST /api/v1/auth/recovery/confirm` | `NONE` | **否** | A1 不设密、不消费恢复 token |

P3-G01 原文问题："3 old /api/v1 auth routes collide"。
关闭条件原文："choose safe single authority with explicit compatibility/version
projection, not 2 handlers; real HTTP tests"。

即：register/login/logout 三条必须"单 handler"，refresh/recovery/recovery-confirm
三条必须"零 handler"；且必须真实 HTTP 验证。

## 2. 探针设计与三态语义

脚本：`g01-route-authority-probe.py`（可独立运行，支持 `--base-url`、`--json`）

| 结论 | 含义 |
|---|---|
| PASS | 当前树/运行中的服务满足合同 |
| PENDING | 尚未实现（A1 实施被 P3-G06 阻塞），**不计为通过** |
| FAIL | 真实违规：重复 handler，或禁止路由被注册 |

输出三态而非二元 PASS/FAIL，是为了避免把"还没写代码"伪装成"通过"，
也避免把真实冲突藏在"待办"里。

## 3. 静态核实结果（当前提交树，PASS=4 / PENDING=4 / FAIL=0）

```
[PASS   ] single-handler   all declared routes                0 handler declaration(s), 0 duplicate
[PENDING] owned-single     POST /api/v1/auth/register         not implemented (A1 gated by P3-G06)
[PENDING] owned-single     POST /api/v1/auth/login            not implemented (A1 gated by P3-G06)
[PENDING] owned-single     POST /api/v1/auth/logout           not implemented (A1 gated by P3-G06)
[PASS   ] forbidden-legacy POST /api/v1/auth/refresh          0 handler, as required
[PASS   ] forbidden-legacy POST /api/v1/auth/recovery         0 handler, as required
[PASS   ] forbidden-legacy POST /api/v1/auth/recovery/confirm 0 handler, as required
[PENDING] http             all legacy routes                  no --base-url supplied
```

解读：
- 当前仓库**没有任何 auth 业务实现**（`apps/core/src/main/java` 下 0 个 route 声明），
  因此不存在"两个 handler 抢同一路径"的现状冲突；
- 三条 A1 不拥有的旧路由**确认零注册**，这是现在就能锁定的静态结论；
- 三条 A1 拥有的路径尚无 handler，如实记 PENDING，不记 PASS。

## 4. 负向测试（证明探针不是空壳，3/3 PASS）

脚本：`test-g01-negative.sh`。每例临时写入一个 Java 文件，跑探针，断言必须 FAIL，随后清理。

| 用例 | 构造 | 期望 | 实际 |
|---|---|---|---|
| baseline | 干净树 | 不报违规 | PASS（rc=0, FAIL=0） |
| A 重复 handler | 两个 `@PostMapping("/api/v1/auth/register")` | 必须检出 | PASS（rc=1, FAIL=2） |
| B 禁止路由 | 一个 `@PostMapping("/api/v1/auth/refresh")` | 必须检出 | PASS（rc=1, FAIL=1） |

若探针无法失败，则第 3 节的 PASS 不构成证据；本节即对该点的反证。

## 5. 动态证据为何仍 NOT_RUN

G01 关闭条件明确要求 "real HTTP tests"。当前不具备：

1. **无 A1 业务代码**：`apps/core` 仅有 A0 骨架（health/readiness），无 auth controller；
2. **实施被门禁锁死**：P3-G06 状态 `BLOCKED`，条件是"A0 独立验收 + A1 合同冻结 + 明确授权"；
   `preflight.mjs` 对非 A0 的 IMPLEMENT 直接拒绝（`GATE`），不能凭字符串解门；
3. **A0 尚未被交叉复核**：`05-CROSS-AUDIT` 规定开发者不能自签，A0 十二项仍待 ChatGPT 复核。

因此动态断言保留为 `--base-url` 模式，待服务可用时执行：

```sh
python3 g01-route-authority-probe.py --base-url http://127.0.0.1:8080
```

判定：三条禁止路由必须 404；三条 A1 路由必须非 404。

## 6. 一键脚本接入

`run-all-probes.sh` 已加入 G01 两段（静态 + 负向），位置在 G02 之前。
2026-12-04 全量执行结果：

| 探针 | 断言 |
|---|---|
| G01 静态 | PASS=4（另 PENDING=4） |
| G01 负向 | PASS=3 |
| G02 候选约束 | PASS=22 |
| G03 双连接锁 | PASS=4 |
| G04 事件事务 | PASS=6 |
| A0 infra 回归 | PASS=10 |
| A0-SC-01 代理 | PASS=21 |
| A0-SC-02 校验 | PASS=11 |
| RV-02 故障注入 | PASS=6 |
| **合计** | **PASS=87, FAIL=0** |

## 7. 结论与边界

- G01 **静态前置条件已满足并留证**：无重复 handler、三条禁止路由零注册、负向可检。
- G01 **本身未关闭**：缺真实 HTTP 证据，需 A1 代码在 G06 解除后实施。
- 本文件不构成 G01 通过，不改变 P3-G01 的 `OPEN` 状态，仅供交叉复核。
