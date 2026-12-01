# S5-D1 学习业务物理设计候选
基线 7e05f2416f4013a248dfed0f00d2b52e4e69dd83。实际核 R2 core_schema/ai_schema、R2 OpenAPI路由、02D ai_additive及事件、deep-binding 07/08、learning-science 02、horizontal-intelligence 02。13为字段级字典，非可执行DDL。
## C24/C37 任务身份
选择B：保留plan_tasks原表名、ID及focus_sessions.task_id FK，plan_id变可空；不创建隐藏容器计划。理由：独立待办不等于学习计划，避免伪造约束及计划统计。先扩展字段并检查旧读取依赖，再调整非空约束；原计划任务归属保持。跨用户plan/task引用通过服务事务及候选复合FK(user_id,plan_id)验证。duration_sec为预计时长，允许未知；target_quantity为数量，单位由注册类型确定；不拿100词当100秒。due_kind NONE/DATE/INSTANT；DATE仅本地日期和IANA时区，INSTANT使用UTC due_at与展示时区；scheduled_start/end与deadline独立。旧due_at仅保留原精度，无法证明全天时不猜。已有duration_sec=0不能自动认定未知。
任务状态候选 TODO/IN_PROGRESS/COMPLETED/CANCELLED；进度事件可独立记录，完成不产生掌握证据。允许TODO→IN_PROGRESS/COMPLETED/CANCELLED、IN_PROGRESS→COMPLETED/CANCELLED、COMPLETED→TODO仅明确重开且保留历史，CANCELLED不自动恢复；修改已完成任务需先重开或受控纠正。取消不删除历史专注。批量创建同一事务全成或全拒；任务变更与计划聚合version同步；计划预览冻结任务版本、硬约束、算法和输入hash，确认时重验，不能擅自放宽约束。旧计划提交及新任务命令走同一Core handler。
## C38 专注统计
候选每用户一个active head，RUNNING/PAUSED都占用；START仅空head，PAUSE关闭当前segment，RESUME新segment，END关闭有效segment并释放head。重复请求返回原回执。活动中跨设备不再开第二段；离线历史作为单独待核来源，不假装服务器实时记录。旧记录可能重叠，保留原始事实，按授权有效片段半开区间裁剪取并集。总时长与科目分桶按重叠分段分类：唯一已知科目且没有未知竞争→科目；全未知→未归类；多个不同科目或已知与未知重叠→争议。三类之和等于总并集；按服务器确认、手动、暂估分别标来源，只有明确口径才合并。报告as_of、coverage及证据refs；无完整性证据不显示确定0。科目快照不得由后续任务修改反向篡改。纠正追加事件、保留原片段、CAS重算投影。
## 学习证据
R2 learning_attempts含answer/correct/score，保留原答，后两者仅兼容当前评分投影；评分修订独立记录并核验归属，attempt有效证据版本引用具体评分、曝光、题族、技能映射及考纲范围。旧记录未证实H0或题族不得回填独立迁移。H0-H3最高已知帮助记录，答案交付前持久化曝光许可/尝试，网络未知不当未曝光；独立测试锁详见后续E合同。PENDING/UNKNOWN/DISPUTED/INVALID与错误独立。评分修订导致证据失效→同事务更新证据版本和generation→outbox重算→算法仅提交候选→Core按输入generation/hash/模型参数版本CAS应用；旧计算丢弃。BKT、FSRS状态不同，禁止合并为单分数。review_events原始评价不覆盖，修正通过revision重放；due_at是记忆推荐日期，不是计划预约。
## 数据迁移与费用
旧状态枚举逐个核实际数据后映射；未知隔离，不以TODO或0默认吞掉。用户普通按钮和AI使用同一命令；AI额外计量依D14–D17与S5-R2，业务提交与结算状态分开。普通手动、必要控制、例行内部算法费用尚待最终产品裁决，不暗扣。仅为设计，无实际数据库、正式实现或教学效果证据。
