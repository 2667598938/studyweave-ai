# P8-04 · 档案、诊断、计划、提醒和报告原权威对账（候选）
2026-12-04。P8-03已核验。只做已批准业务的工程准备；不发布接口/DDL、不改main、不实施、不扩大权限。实际测试全NOT_RUN。

## 固定证据
- R2 core_schema.sql 687ca265346686f236d31178a50ef6cffc52dbb2；R2 openapi.yaml e26b932ed4285204ecadcfe42cddb5c3692815a2（实际回读相关原DDL和操作）。
- S7/01-api-operation-inventory.csv e71e9dcfee4095b30cdac142d59de8811347cfb5；06-sql-table-inventory.csv ff96c814016e7a807a7c4a246ad8afe10a55d7d9；09-candidate-entity-crosswalk.csv f4974030bf3e6c99ab62faf673d8f791f4335d2e；08-event-inventory.csv 2273d3ad673eb50be469603d907e9a7552bea022。
- S5/15-agent-automation-sync-contract.md 5733c0fbc0331a6637d5937a9c27751bd90bf7ed。
- PLAN-01-R2.md f017dc3c0143d8a5cb38015dd1e3cd395845b2db；PLAN-02-R1.md 24f525178fafd821b817a9f77986b41da202b89c；PLAN-06-R1.md eb1a16ab6e7a9a476d19a4f395850543cadf5c83。PLAN01–06最终签核沿P8-01。
- 仅在已扫描清单中未定位某个接口，不等于全仓不存在；继续查原合同后才确定是否新增候选路径。下列逻辑操作名不是新注册API。

## 1. 档案和计划
|已读旧合同|后签规则差异|工程候选和实施阻断|
|---|---|---|
|GET/PUT /profile，readProfile/saveProfile；learner_profiles UQ(user_id)，exam_year NOT NULL|可无档、年份未定、招生年/初试年独立、一个当前主方案但多候选和历史|保持原档案读取兼容；一个主体当前头与版本化方案分离，不能直接删唯一约束导致并发双主；是否以原profile作主体头、方案另实体须核既有完整合同；不凭历史exam_year推断招生/初试字段|
|profile_subjects UQ(profile_id,subject_code)，target_score/baseline_score可空|官方事实与本人槽、范围版本分离，自评不等实际评分|保留原主体和槽引用；自定义学科不冒充受支持资源；旧baseline_score来源未知不得回填独立前测；科目代码与版本、来源另核|
|旧Profile GET要求profile对象|无正式档案仍可普通学习|无档响应需要显式版本化表达，不能制造空的假正式对象或破坏旧客户端；实际schema/兼容测试待做|
|plans/plan_tasks/plan_previews|正式方案与计划分别确认；首份计划、独立任务、候选及历史|既有计划CRUD及preview/commit复用唯一Core命令；首份预览与旧plan_previews.plan_id NOT NULL冲突需解决；先核旧审批审批run_id NOT NULL是否仅AI路径，普通手工确认不创建假AI run|
|旧plan_previews.args_hash/base_version/patch/expires_at；approvals.args_hash/object_version/expires_at|本人确认具体任务集、约束及影响|确认必须绑定实际选择、任务版本、目标及内容版本、硬约束/日历、失效水位；同一输入hash不拆两个权威；过期或变更重预览；提交未知查operation|

计划求解输出保留完整可行/部分可行/不可行/未知之分；可行不等最优、仅日预算不伪装时刻、不可拆模考及硬休息不得降级；任何新求解器配置均需真实验证。普通用户手工动作免费；主动智能路径D14计量，不能以调用AI即替代确认。旧签核中的候选数字不能写死。

## 2. 诊断与证据
R2 POST /attempts（attempt）已记录服务端assistance，独立期间不回显正确性；learning_attempts UQ(user_id,client_attempt_id)，question_version_id非空、session_id/ exam_item_id可空，answer非空，correct/score可空，grading_status独立。沿S5原答不可变、评分/证据修订以及曝光原事实。PLAN02前测不是第二评分权威：诊断蓝图与尝试引用固定适用范围/题族/版本；开始或恢复核资格、源锁及身份；跳过、放弃、未到达不产生错误原答；报告只消费合格证据。旧attempt响应score/correct若返回，必须依源策略在独立阶段抑制；不从空字段推断0。合成诊断、自评与游客体验不能升格。正式诊断会话、蓝图和报告版本的原实体/路由尚需逐源定位；当前S7过滤结果不足以确认不存在。PRACTICE/LEARN内容及评分门保持。

## 3. 提醒和自动化
R2 notifications旧表仅(user_id,dedup_key)唯一、kind、payload、read_at；旧GET /notifications与POST /notifications/{notification_id}/read只读/已读标记，缺送达与订阅语义。S5已有/automation/subscriptions、读取及transition候选；subscription+logical occurrence key唯一、取消epoch与领取同锁序。PLAN06/ACCOUNT06共同约束：通知权威管理偏好、投递及实际回执；PLAN06只提交或更新已授权提醒意图与事实引用，不再造投递器。
逻辑幂等键候选：认证主体、源域与对象、实际发生项/独立用户意图、用途、渠道；S5 subscription+occurrence与旧notification dedup须有一一语义映射，而非仅拿字符串拼接（碰撞/长度/版本边界待验）。明确区分源发生项、候选计划触发、投递尝试和已读；编辑未投递意图不得复制发生项，已投递历史不改。普通提醒无需模型或AI预算；涉及主动智能分析的订阅必须独立授权、计量、限范围。
优先顺序：当前撤权/对象无资格→考试隔离及必要义务分类→可选全局OFF→具体拒绝→渠道资格和用途许可→静默/频控/有效期→真实投递。仅必要服务义务沿ACCOUNT06独立政策，不能借此突破可选提醒关闭。运行前及交付前均重验；UNKNOWN先查原尝试。渠道未接入保持禁用；不存在“已读即任务完成”或“推迟即改复习due”写路径。

## 4. 学习报告和计划反馈
旧 GET /learning/report（learningReport）返回independent_count/assisted_count/mastery/duration，源表learning_attempts/mastery_states/focus_segments。新增来源维度不能破坏旧客户端；旧响应整数计数无法表达未知时禁止把缺失填0，采用显式版本兼容或停止不适用旧视图。旧reports表是举报，不作学习报告事实库。
报告逻辑读模型候选：subject、window_start/end（绝对区间）、report_timezone、as_of、source_version_refs、coverage（按区块）、revision、原发生项集合版本、有效时间来源策略。各区块包含实际分母、已核数值、未知数量/覆盖及合法下钻引用；无样本不造百分比。时间使用整数秒、半开区间裁剪并集，按科目争议及未分类桶核对总数，来源重叠不重复。日/周/月需统一时区及版本；实际旧日履行、迟到/新增、重排视图分离。源事实修订/撤回触发受控重算而非覆盖历史；旧版本只保留合法允许内容。图表是投影，非事实来源。建议独立草稿，记录依据版本、约束、可执行范围、估计/未知及替代项；确认复用PLAN03命令，不生成第二计划。
原PLAN06合成例参考判据（非软件测试）：20+4+2+1+2+1=30；证实下界20/30，上界21/30；新增2完成及过去积压1完成时本周实际23；四科420+360+300+120=1200；已核预算差1200−1440=−240，显式含非重叠已定位自报=1290，未定位45及待核60不得加入；1080−120−900=60，240−60=180未排下界。不据此宣称实际排程可行或学习效果。

## 5. PLAN06正文12场景逐条执行候选
以下编号L06-S01…12仅工程追踪，不冒充原产品验收ID。全部NOT_RUN。
|追踪ID|原场景及隔离环境操作|期望证据|
|---|---|---|
|L06-S01|无正式目标档案，创建本人普通自由提醒，查询U17|有提醒真实回执，无伪造档案或报告；查询档案/通知/报告源|
|L06-S02|仅有日期或预算的任务请求开始前15分钟触发，再改固定当地时间|缺实际开始时刻拒绝相对提醒；固定时间候选可核；原任务时间不改|
|L06-S03|先开启类别，再关闭全局可选，分别读取偏好并尝试领取|局部ON不实际生效；无可选投递；原偏好及过滤原因|
|L06-S04|静默22:00至08:00；22:30发生，23:30过期，次日恢复|过期不补发；任务事实不变；实际有效窗口、投递查询|
|L06-S05|同一任务已发或未发提醒后改日，重复源事件|未发重新判定、已发原记录保留、源due不改；唯一发生项及投递次数|
|L06-S06|考试锁ACTIVE，触发普通学习提醒及必要服务请求|可选干扰抑制且不泄题；必要安全/权利走原政策；锁及过滤回执|
|L06-S07|复习源不可核，触发到期摘要|不发送伪造到期数；源due不写；缺失标识|
|L06-S08|周报一源缺失，随后源修订并重查|已核区块可读、未知不填0、修订版本可追溯|
|L06-S09|取得计划调整预览后另一端修改约束，再确认旧预览|拒绝旧确认、要求重核；原计划版本及回执不假提交|
|L06-S10|AI停机、余额不足或外部渠道未接入，使用普通手工提醒及回顾|普通入口继续可用；无AI扣费；未接入不假成功|
|L06-S11|注销/撤权与待投递领取竞争|撤权后新普通提醒及旧访问禁止；必要合法权利独立；实际双连接/投递日志|
|L06-S12|撤回同意/资源后Owner回退模板版本并触发|旧同意与失效资源不复活；当前权限水位及manifest/原回执|
需结合ACCOUNT06原NOTIF实际合同、PRIV、考试锁及真实渠道测试；本表不关闭其门禁。

## 6. P8-04阶段结果及后续
完成旧profile/attempt/report/notification四组权威差异、计划审批语义缺口、PLAN06 12场景执行候选；实际schema/DDL、跨域原通知合同和来源资格未冻结。下一切片P8-05：将303原验收逐行保留并补可执行测试路由、源证据及门禁；完成PLAN03/目标/诊断源原文逐段回读、现有路由字段核对与全局跨域未决清单。P8仍不宣称全部准备完成。所有原实施权限及发布阻断保持，唯一AUTH-A0仍为Muse限定任务。
