# P17-01 最终开发准入与 Muse 单线交接
2026-12-04；固定输入分支头 90c909c3c62fd4ebe7a8d65a4eb85984e15d29e3；main 08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6 只读。依据 D0 Owner 限定恢复及后续 Muse 单线指令；仅工程准备归档，不新增业务政策、不实施业务代码、不启动 Muse、不修改 main。P17-01 为原登记的最后准备任务。
## 1 准入判定
- P0–P4 首切片交接已存在；P5–P7 A1候选、P8–P15 各域候选、P16全局候选已登记；P15及P16各6/6准备切片。P16仍有429操作声明、417相对键、12组重叠、37同名Schema组、296候选实体、49原事件、144未授权动作、50历史冲突OPEN；43局部锁边静态无环不是全局锁验证。
- 仅 AUTH-A0 = READY_FOR_PREFLIGHT（队列原状态 READY），Muse 是唯一实施执行者；12实际验收均 NOT_RUN。AUTH-A0-REVIEW = WAITING_EVIDENCE；AUTH-A1 = BLOCKED；其余7条原实施任务 PAUSED。此文件不更改机器队列、不新增领取资格。
- 判定分三轴：准备文档归档可完成；首切片有条件准入（本地预检通过才实施）；全系统正式合同冻结、全量实施准入和生产发布不通过。不得把前一轴完成解释为后一轴完成。
## 2 固定证据与核验
下列路径在固定输入提交实际读取；列出的SHA为Git blob SHA，不是提交号。其他候选域通过P16及历史索引继承，不声称本轮全量逐文件重验。
|文件|blob SHA|
|---|---|
|../IMPLEMENTATION-QUEUE.json|a58d7a3a9bde5fbabfa5147c449954c1f2c844e8|
|../D0-OWNER-RESUME-20261204.md|5a28c6a4b2b42ef130061906ed0c264bb7d49886|
|../D0-MUSE-SINGLE-TRACK-20261204.md|0e5394d4b9f1f68835955e3718ad909b9f77a597|
|P4-MUSE-FINAL-HANDOFF.md|39b33eb12f984e86fe0abfd396efd388f42e8903|
|P4-REMOTE-VERIFICATION.md|2f55026d731d38bec6d772578c3cbf896275145f|
|P2-A0-INPUT-RECEIPT.md|9976b9ea4cf5b074d6f1448c66979a5bee8e5f03|
|P2-MUSE-PREFLIGHT.md|2168c4f7a885191d98c626a68604c4b22d27b331|
|P2-A0-ACCEPTANCE-EVIDENCE-TEMPLATE.csv|b30e6ed46cbb7c2415c118b8359bc269a2fe3005|
|P1-GATE-ALLOCATION.csv|52db9971a3eec5942726a0a0229587c78d118618|
|P15-06-OWNER-HANDOFF-AND-OPEN-GATES.md|3f15eb35d521ab19f644d3318efd89c5451434d5|
|P16-06-GLOBAL-HANDOFF-AND-OPEN-GATES.md|57944154954b9f0d54d5b81ede3723726d5b8a1a|
|P16-06-SOURCE-LOCK.csv|2f2f6705998265fafbb13b29a24cbe7308181914|
|P16-06-S7-OPEN-GATE-ROUTING.csv|e9705893310fac62de5361c0a0d5e49f37c84df1|
|../../engineering-spec/product-freeze/reviews/AUTH-A0-implementation-handoff-R4.md|26758d58850b2c961fb065ba83be20ce87d808e4|
|../../engineering-spec/product-freeze/reviews/AUTH-A0-owner-authorization.md|73fa3f5da69d46f9743e61a3bc673ab68f1c50e3|
|../../engineering-spec/product-freeze/reviews/AUTH-A0-acceptance-R4.csv|6ef3454dac6d5f1bce86608a8efadd6312c46017|
|../../engineering-spec/product-freeze/reviews/AUTH-G0-review-R4.md|436252c696701159fe49690648c548f05684b065|
|../../engineering-spec/product-freeze/reviews/AUTH-G0-conflict-crosswalk-R4.csv|89903dda249fca8c59038e39a5b3df73e5aa8dd6|
五份原A0固定合同与队列5/5匹配。P2原件校验回执为历史证据；未重新取得ZIP、未证明Muse本地已收到。P1的OC-19历史全局暂停表述由后续限定恢复及现行队列解释，仅对A0例外，不修改原门。
## 3 唯一可执行接续
1. Muse 从授权独立分支只fetch最新头，核查实际工作树、祖先、Owner新停令和队列。先保留已有工作。禁止盲合并/reset/clean。
2. 私下取得 P2 指定原ZIP和G0原报告，核文件摘要、安全解压及5固定合同；缺失、变更、无法核验则停止并提交阻断。私有原件不入公开仓库。
3. 完成 P2 实际预检：JDK21/受支持Spring Boot 3.x/Maven wrapper、Vue3/TS/Vite/Pinia、MySQL8空库、Redis按需，锁实际版本和镜像摘要，验证独立网络/卷/账户/loopback及运行时禁止出站。不得自行替换为旧PostgreSQL候选。不得新增业务功能。
4. 仅实现原A0基础工程：Core健康与就绪、Web shell和错误页、空库迁移工具演练、可复现构建、合成测试。缺配置安全失败，不使用生产配置或数据、真实邮箱/支付/AI。允许本地提交，不允许远端代码推送。
5. 用原12项验收及P2模板记录真实命令、退出码、完整脱敏日志、环境、diff、截图和重建说明。未运行=NOT_RUN；失败=FAIL；证据不足=UNKNOWN，不自批。提交独立审计材料后停止实施。
6. ChatGPT独立只读审计实际证据，Owner处理必要审批。A1只能在A0独审通过、原认证冲突处理、相关API/Schema/DDL/事件/权限/锁序/验收冻结与原A1授权均成立后另行领取。未满足任何条件继续BLOCKED。
## 4 开放门关闭路由（非实际关闭）
P1原34门逐行保留于 P1-GATE-ALLOCATION.csv（OC-01至24及S7-B01至10）；各行原范围、阶段、关闭证据仍有效，不把阶段重叠重复统计为额外测试。Owner24整改、LEARN-CROSS、AUTH原门及Q7暂缓不得跳过。S7具体路由以下为执行责任分派候选，不改变已批准产品规则；Muse实际产生实现/测试证据，ChatGPT独立核证，涉及业务/合规资格由Owner或有资格独审人确认。
|门|冻结/关闭所需证据|依赖与执行责任|
|---|---|---|
|B01|完整API解析、唯一路由与Schema、ACL/handler、HTTP正负例|先冻结每切片API；Muse实现与测试；ChatGPT核证|
|B02|真实逐列DDL、FK/CHECK/索引、迁移回填、恢复及隔离MySQL结果|A0仅空库；A1起相关实体冻结后Muse执行，选型改变须Owner决定|
|B03|生产事务/consumer注册、版本映射、幂等乱序重放测试|相关API、实体、事件冻结后Muse执行，ChatGPT核证|
|B04|逐命令全局锁序及隐式锁、无环和双连接UNKNOWN恢复|相关实体/事务/事件合同后Muse执行|
|B05|144原动作逐意图schema、ACL、审批、计费、handler及正负例|对应切片合同和授权后Muse执行，独审高风险|
|B06|原50冲突逐项来源、决策、替代合同及验证；认证3冲突、Owner24另保留|ChatGPT先核旧规则和语义；遇政策冲突由Owner裁决；Muse验证，逐项关闭|
|B07|商户/支付/人员/数据合规、真实计量及独审资格|Owner及合规/独审资格确认后才允许实际商业测试；未授权不外呼|
|B08|59原页面族实际交互、状态、无障碍、跨设备验收；43属性待审|真实组件/API及切片合同后Muse执行；不以文案代替验收|
|B09|正式考纲、真题与许可、真实教学资产、独立模型与评分资格|内容来源与LEARN-CROSS先核，独立学科/质量审查后才发布|
|B10|真实隔离、部署、负载、恢复、故障注入、隐私清理与安全|A0先证明隔离和可重建；整系统按相关模块/发布权限另验|
十门均OPEN/NOT_RUN。A0只承担其原合同必要范围，不要求在空库基础工程前完成所有未来业务门。
## 5 后续执行批次（仅顺序候选，非新任务权威）
原AUTH顺序由IMPLEMENTATION-QUEUE唯一决定，不批量解锁。A0→A0-REVIEW→A1（需门及授权）→后续认证原切片。其余领域按照P8计划、P9学科学习、P10练测、P11 AI、P12知识管理、P13商业、P14服务、P15 Owner交接及P16跨域依赖，逐批冻结合同，独立核验权限、数据库与事件、运行与回归、最后发布；不强制按P编号线性实施，不把领域先后当依赖已满足。每批输入固定提交、原签核、开放门、真实验收断言、允许范围、禁止范围、完成证据、下一切片准入均明确后才可领取。旧历史任务池及旧START-HERE不覆盖现行队列。
## 6 结论与实际限制
P17准备产物须经远端逐字回读后才能登记VERIFIED；任何索引更新须保持队列blob不变、main不变。未实际运行Muse、构建、DDL、HTTP、并发、测试或生产操作。P17收敛的是可执行交接和未完成事项，不是把全系统工程合同标为已冻结。下一实际工作为Muse原AUTH-A0预检，不再新增研究任务。
