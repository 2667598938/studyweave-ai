# DEV-01–04 执行增补
当前任务不变：按[Muse入口](MUSE-START-HERE.md)先A0预检和实际实施。适用[连续执行/恢复](../project-management/development/DEV-01-CONTINUOUS-EXECUTION-AND-RESUME.md)、[证据进度](../project-management/development/DEV-02-PROGRESS-AND-TRACEABILITY.md)、[视觉](../project-management/development/DEV-03-VISUAL-AND-BROWSER-ACCEPTANCE.md)、[测试交付](../project-management/development/DEV-04-TEST-QUALITY-AND-DELIVERY.md)。四份规范不新增全局阻断，不修改授权、队列或原门状态。继续已获准的开发，不开P18。

# 当前下一任务 · Muse 自主连续开发
新[授权](../project-management/D0-MUSE-CONTINUOUS-DEVELOPMENT-20261204.md)及[队列](../project-management/IMPLEMENTATION-QUEUE.json)生效后，从[Muse入口](MUSE-START-HERE.md)先执行A0预检及实际开发；其余已批准功能均已授权合同收敛和条件实施。真实依赖与独立验收通过后自动进入下一合格切片，不向Owner重复申请；单项阻断不阻无依赖任务。每轮更新开发分支证据、核远端SHA。保留安全/生产门及未批Q7。以下为历史交接。

# P17 准备结项后的下一实际任务
从[Muse唯一入口](MUSE-START-HERE.md)进入，读取[P17最终准入](../project-management/preparation/P17-01-FINAL-ADMISSION-AND-MUSE-HANDOFF.md)，只领取原AUTH-A0条件预检；缺原件/安全隔离/基线证据则阻断。12项实际验收后交独立只读审计；不自动领取A1，不开启扩展研究。以下保留历史交接。

# 现行下一实际任务仍为Muse AUTH-A0
P5–P7是后续A1原合同准备，不改变原A0预检及12项验收，不自动解锁A1。见[Muse入口](MUSE-START-HERE.md)及[A1执行准备](../project-management/preparation/P7-A1-EXECUTION-HANDOFF.md)。

# 现行下一任务 · Muse AUTH-A0
先按[Muse唯一入口](MUSE-START-HERE.md)及[P4最终交接](../project-management/preparation/P4-MUSE-FINAL-HANDOFF.md)核原件、实际工作树及隔离环境。只允许A0；预检失败停止，交付后等待独立审计。禁止A1及其他实施。

## 历史状态（不生效）
# 现行下一任务 · P4
P3 A1候选与保留门禁入库回读后完成Muse首切片最终交接。A1不能实施。当前仍未启动编码。

# 现行下一任务 · P3
P2原件恢复及预检模板完成；回读后继续A1既有合同静态收敛。尚未启动实施。

# 现行下一任务 · P2
P0已核验，P1完成索引与分配后须远端回读。ChatGPT继续P2核原交接材料、A0预检及证据模板；Muse未开始实施。

# 现行下一任务：ChatGPT准备
按[Owner指令](../project-management/D0-MUSE-SINGLE-TRACK-20261204.md)推进P0–P4；尚无实施可领取任务。Muse后续遵循新入口。

## 先前历史（保留，不作为现行执行授权）
# D0下一任务
1. 只fetch origin main及origin research/archive-learn-cross-r1-r7-20261202；读取研究分支最新签核/队列，核实际HEAD、祖先、工作树、diff；保留已有成果，不reset或盲目合并。新暂停、基线不符则停。
2. 依[队列](../project-management/IMPLEMENTATION-QUEUE.json)只选AUTH-A0，核5份原合同Blob及原交接包/G0私有报告（不得公开），核隔离及依赖锁；缺失或冲突停。
3. 依[原合同](../engineering-spec/product-freeze/reviews/AUTH-A0-implementation-handoff-R4.md)独立本地feature/auth-a0-foundation候选分支，重名不覆盖。只做底座、空库、health/readiness、Web shell；禁业务、生产、真实外呼、代码推送/合并。
4. [12项验收](../engineering-spec/product-freeze/reviews/AUTH-A0-acceptance-R4.csv)提交真实命令退出码、日志、截图、版本、文件diff、阻断。未运行标NOT_RUN。交ChatGPT审计，禁止自动进入A1。

## 历史原文（保留）
# 豆包稳定入口（R10-PRODUCT-ONLY）
**全局暂停，禁止领取或继续任何实施任务。** 先fetch origin main并读取[现行模式](../project-management/PRODUCT-RESEARCH-MODE.md)、[任务池](../project-management/IMPLEMENTATION-QUEUE.json)。已有本地任务应安全停止，保留未提交代码、日志、已有测试证据和当前HEAD；不要reset、删除、继续编码、执行新测试、整改或推送。只允许只读核查和既有证据整理；报告实际停止状态。旧聊天、历史READY和本地claim均不得覆盖暂停。重新实施需要Owner明确恢复并核验原授权、合同、依赖与安全门禁。历史R9入口保存在../project-management/history/R9-before-product-only/handoff/NEXT-TASKS.md。
