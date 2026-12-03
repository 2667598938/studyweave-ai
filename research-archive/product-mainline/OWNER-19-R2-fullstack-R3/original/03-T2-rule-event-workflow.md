# T2：规则、事件、调度与工作流 R3
## T2.01 规则求值合同
节点AST带 node_id、op、operand types、unit、source_ref、policy_revision；编译静态检查类型、量纲、有限集合、最大树深/节点继承R2候选。内部 Kleene 三值求值，N/A 只能由独立适用性证据产生，不接受用户填入。所有必须满足的硬门（授权、考试锁、外发、预算、期限、权威资格）在用户可编辑的业务表达式之外先独立检查；业务 OR 为TRUE也不能覆盖UNKNOWN硬门。N/A仅政策允许且证据存在时跳过，否则阻断。输出 rule_rev、decision、reason codes、evidence_ref、watermark、evaluated_at、适用性证明，不产生业务写入。输入发生变更后提交前在域内重验。

## T2.02 事件规范与去重
event envelope：source、event_type、event_id、schema_rev、aggregate_type/id/rev、occurred_at、observed_at、env、purpose、causation_id、correlation_id、payload_min、evidence_ref。source+event_id用作传输去重；相同键不同摘要隔离；aggregate_rev用于乱序和水位，不把到达时刻当业务时刻。消息身份不同可能指向同一业务义务；域级 obligation_key 必须按业务语义生成，与flow rev、step retry、客户端设备和消息ID无关。学习/支付/考试事实来自域签名注册源；客户端交互只能触发候选请求，不能替代权威事实。未知或缺序先查询源，不能用迟到消息补发已经过期的奖励；确有合法迟到履约由域规则决定。

## T2.03 14类节点端口与副作用
Trigger→规范事件；ReadProjection→授权证据和水位；EvaluateRule→四态决定；Branch→明确覆盖全部状态；Confirm→绑定payload hash的本人短期凭证；Approval→绑定变更摘要的独立审批；Reserve→域预算hold回执；Submit→注册权威操作；Wait→持久化等待与恢复重验；QueryReceipt→原operation结果；Notify→已批准用途的独立送达状态；Compensate→独立救济义务；Present→真实授权投影；Stop→终止理由及保留在途。禁止任意网络调用、脚本、SQL、自授审批或开放C。流程DAG必须有入口、所有分支有终点、端口类型兼容、所有必要门不可绕过。候选B仍≤12实际步骤、深度≤6、并发≤2；一次执行不允许用嵌套子流、等待或重试重置总授权预算。14类是节点目录不是14步运行权。

## T2.04 运行与操作状态分离
run: RECEIVED→VALIDATING→READY→RUNNING→WAITING/RECONCILING→COMPLETED/REJECTED/STOPPED；预算耗尽或撤权使新的动作 STOPPED，未知在途保留 RECONCILING 或业务域独立追踪。step: NOT_STARTED→PREPARED→DISPATCHED→ACK_PENDING→COMMITTED/DEFINITIVELY_REJECTED/UNKNOWN；未知不进入正常后继。`DISPATCHED`表示可能外呼而非承诺已完成。若外呼前安全门先提交撤销则禁止SEND_STARTED；若先发送或无法证明未发送，保留原请求及合法hold，禁止另建请求。领域回执的不可逆事实优先，状态更新不可由流程覆盖原账本。

| 故障 | 恢复动作 | 禁止 |
|---|---|---|
| 重复事件 | 查传输键与业务义务键 | 重复发行 |
| worker崩溃未发送且有证据 | 同请求键受控重试 | 新业务义务 |
| 已发送但超时 | 查询原operation，必要时隔离人工核对 | 直接退款或再次扣费/发奖 |
| 权威拒绝 | 保留拒绝理由，按合同释放合法hold | 当成功展示 |
| 事件顺序缺口 | 查权威版本，等待水位或拒绝 | 乱序重写已承诺事实 |
| 版本变更等待中 | 固定业务合同，重验当前安全和许可 | 重新执行已完成步骤 |
| 回滚配置 | 仅影响新合法运行与视觉 | 抹账/重置考试 |
| 补偿失败 | 独立义务未完成，案件继续开放 | 标整体完全回滚 |

## T2.05 调度时间语义
schedule_id/rev、IANA zone、local calendar rule、fold策略、gap策略、valid_from/until、misfire策略、UTC occurrence_id、business_occurrence_key。夏令时重复本地时间必须显式选fold或指定两次计划，若业务按当地日期只发一次则两次物理触发共享业务键。不存在时间默认跳过还是顺延由具体用途确认；不能对必要业务义务静默忽略。默认跳过过期非必要提醒；有期限的奖励须权威时间判定，与调度器是否及时执行无关。用户变更时区不能获得第二次相同义务；活动日历版本变化按活动合同处理。等待恢复需重验当前授权/有效期/预算/权威回执。

## T2.06 工作室交互与AI
规则画布提供类型化字段与谓词，不输入自由eval；真值表按TRUE/FALSE/UNKNOWN/N/A样例高亮必要门；流程编辑器显示每个节点输入输出、责任域、风险、最大资源、失败分支、可恢复状态、真实动作注册来源。测试台只运行合成事件、mock回执；展示失败/超时/乱序，不连真实handler。AI可生成草稿差异、解释未满足的端口或规则，用户确认后仍仅保存草稿。未注册动作显示缺口；Owner用量记录不扣费，不给予AI生产操作权。批准的业务通知用途和营销/审批新增作用域分开，Q7原门不变。
