# 02F 交付质量与未验证事项

## 交付清单
- 10份独立功能规格：PAI-B01/B02、PAI-A01/A02/A03、APR-01/02/03/04、PAI-O01。
- 15张候选Core增量表；复用既有Owner申请/审核、outbox/inbox、审计、provider、cost_versions和学生账本。
- OpenAPI 3.1候选接口、事件JSON Schema、2张Mermaid流程图、按功能测试点拆分的验收场景CSV、需求追踪CSV、交互HTML。

## 已执行检查（本次容器内）
- Python纯逻辑参考测试：运行`python -B test_reference_platform_ai.py`，测试预算预占/结算/超额/UNKNOWN、permit一次性claim、无发送证明、审核quorum、自审拒绝、MFA/紧急动作白名单等。
- OpenAPI YAML解析、operationId唯一性、$ref引用存在性检查。
- SQL CREATE TABLE命名唯一性、FK目标名称静态检查、候选表数量检查。
- JSON Schema可解析性检查。
- HTML脚本语法检查；使用Chromium在1440px桌面与390px移动视口进行渲染和交互冒烟测试，检查预算计算器、Permit状态、审批模拟器、页面错误和移动端横向溢出。
- ZIP完整性检查与SHA256清单生成。

## 明确未执行
- 未执行MySQL建表、CHECK行为、事务锁顺序、并发与死锁测试。
- 未部署OAuth/mTLS、证书轮换、身份服务或EgressGuard。
- 未连接真实供应商、未运行真实模型Benchmark、未获取供应商真实账单。
- Chromium只验证静态手册与模拟交互，不代表Vue3真实页面、API或后台服务验收。
- 未实现Java Core、Python Worker、Vue3 Owner Console或Approval Executor生产代码。
- 未完成跨服务Outbox/Inbox真实故障注入与UNKNOWN对账。
- 所有业务验收场景均为NOT_RUN。
- 未修改GitHub仓库。

## 已知风险与前置阻断
1. 现有`owner_change_requests`/`owner_change_reviews`只有候选DDL，实际状态枚举、环境隔离、角色身份、MFA证据和旧接口实现需审计。
2. `owner_change_execution_jobs`为新候选；执行器未实现前，批准动作不能自动执行。
3. 02A `platform_probe_budgets`与02F平台AI预算并存；O12看板必须分开汇总，不能重复归集探测成本。
4. `platform_ai_call_permits`不是学生`model_dispatch_permits`，任何跨用账本/许可路径均为严重缺陷。
5. 真实平台外呼必须等到预算、授权、permit、身份、EgressGuard、usage结算和供应商合同均验证后才可开启。
6. 单人创始人没有第二独立审核人时，生产高风险动作不可执行；不得创建虚假账号绕过。

## 等级
本包仅为L1候选详细工程设计。参考测试通过不等于L2/L3/L4。升级等级必须附真实代码commit、数据库迁移、接口测试、并发/故障注入、安全证据和业务验收记录。

## Chromium浏览器冒烟测试补充

已使用Chromium/Playwright检查本批静态交互手册：桌面1440×1000、移动390×844；预算计算器、Permit状态模拟、审批模拟器均完成基本交互；pageerror为0；移动端横向溢出为false。原始记录见`tests/browser_smoke.txt`，截图见`previews/desktop_1440.png`与`previews/mobile_390.png`。

这只证明静态HTML和模拟交互可用，不证明Vue3产品页、后端API、MySQL、mTLS、EgressGuard、真实审批执行、真实供应商调用或账务结算通过。
