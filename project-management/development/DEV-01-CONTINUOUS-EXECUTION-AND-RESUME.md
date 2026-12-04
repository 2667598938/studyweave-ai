# DEV-01 · Muse 自主连续开发与断点恢复规范
2026-12-04 / V1.0。适用已授权功能的实施；不是P18或新的全局准入门。Owner授权：[D0](../D0-MUSE-CONTINUOUS-DEVELOPMENT-20261204.md)，机器任务权威：[IMPLEMENTATION-QUEUE](../IMPLEMENTATION-QUEUE.json)。固定输入21bd8fbdee3b4e8512c91a1fce87bf39b17e832c；D0 blob 929ce9be96924334bbc042aa210fdeb836b5049c。复用P2、P4、P7、P17安全/源锁和验收规则，旧人工实施暂停已由D0覆盖。平台实际执行风险确认仍由用户在平台完成，文档不替代、不绕过。
## 1 单执行者及权限
Muse只在 development/muse-continuous-20261204 实施及普通推送；控制分支 research/archive-learn-cross-r1-r7-20261202 作为授权、队列和规范读取入口；main只读。单工作树/单主动切片，不因新对话重复执行。若发现其他执行者正在修改同一工作树或远端推进，先只读核对，保留所有成果；禁止reset/clean/强推、盲合并。每轮必须核新的Owner停令、真实远端分支与权限、工作树、源签核与隔离。
## 2 冷启动及新会话恢复
|顺序|必查|记录/行为|
|---|---|---|
|1|实际git remote、branch、HEAD、status、diff及控制分支最新头|记录控制SHA与工作SHA；仅fetch，不自动覆盖；脱敏|
|2|现行D0授权与任务池revision、依赖、最新DEV规范|读取控制分支原件，不使用聊天记忆代替；若规范比工作分支新，先只读对照，按安全非破坏性方式同步所需文档|
|3|开发分支最近实际提交、执行回执和未提交改动|找上次checkpoint、剩余操作及测试；未确认的副作用查询原回执，禁止盲重做|
|4|A0专用P2预检、私有原件、隔离及真实工具资格|缺失只阻对应操作，私人原件不得公开；严禁生产网络、数据与真实供应商|
|5|恢复同一切片或领取下一个合格任务|以实际证据为准，不把旧READY/聊天声称当通过|
建议在开发分支保存 delivery/<task-id>/<run-id>/checkpoint.json 与脱敏证据。checkpoint不是第二任务池或授权，最小字段：schema_version、task_id、slice_id、run_id、control_sha、work_sha、queue_revision、source_refs、phase、last_verified_step、next_action、working_tree_summary、dependencies、test_refs、blocked_reason、last_commit、remote_verified_sha、updated_at_utc；空值明确unknown。run_id唯一，slice_id稳定；中断后不以旧运行号覆盖新证据。不得含令牌、私有ZIP、真实用户信息。会话达到上限前能写则保存；新会话由Muse平台可用能力或用户开启，不能假设自动创建新会话已实现。
## 3 调度规则（队列仍唯一）
READY先执行A0实际预检；CONDITIONAL允许合同收敛/测试准备，真实依赖及本切片可测试合同满足才写相关业务代码。WAITING_EVIDENCE为独审等待，不由Muse自行关闭；IN_PROGRESS仅一个活动切片；BLOCKED_TECHNICAL记录具体阻断；VERIFIED仅真实验收证据、必要独审均满足。优先级是调度排序而非依赖：按原依赖过滤可执行切片，再按priority、稳定ID排序；不任意删除依赖。若A0/A1尚未接受，其他67族可做与未满足依赖无关的合同/静态测试准备，不提前执行被阻业务。共享Core身份、钱包、权限、考试锁、事件、计费等唯一权威，ACCOUNT-01复用AUTH。
每个领取记录任务及切片ID、范围、原签核/源blob、依赖证据、S7适用门、验收映射与允许环境；缺原合同先查原件，未知规则不发明。按可交付垂直切片实现（用户入口→服务→真实存储→回执→测试），避免全部页面先搭空壳。未批准Q7隔离、缺正式资源用合成测试，不影响无依赖工作。
## 4 执行与交付循环
合同收敛及源/需求/验收对账→实现→真实构建和测试→修复与复验→DEV-02证据登记→核DEV-03/04适用断言→审查diff与秘密→本地commit→核CI安全及push权限→普通push开发分支→fetch/核远端SHA与文件→更新checkpoint并自动领取下一合格切片。必要独审由独立方，A0-REVIEW原规则保持；等待期间继续独立准备。每次远端回读以真实commit而非分支浮动引用定位；不得把push成功当CI通过。未获push权限仅本地保存，不虚报远端。
同一失败原因最多3次修复尝试，每次附实际错误、修改差异、复验结果；持续失败改BLOCKED_TECHNICAL，记录影响范围/解除条件/下一可执行任务。全部可执行工作均阻断时报告，不假造进度。Owner仅在未批准产品政策、重大不可安全化解冲突、真实商用/生产授权、平台必要确认时介入；普通工程实现不重复问。
## 5 进度汇报与恢复测试
每个切片完成/阻断/会话切换都更新实际证据，按DEV-02分轴报告；用户请求进度时读远端而非估算。建议活跃执行时15分钟一次checkpoint；仅在平台支持实际计时或事件机制时启用，不宣称本文件启动定时任务。恢复演练：A 在未提交改动中断后保留diff；B 在已提交未推送时验证后仅push一次；C 在push响应未知时查远端；D 新Owner停令优先；E 独审等待不自批；F 连续3次失败切换；G 新会话不重复副作用。实际运行状态均NOT_RUN；此文件是执行规范而非平台功能已实现。
