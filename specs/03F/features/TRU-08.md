# TRU-08 教学纠错、撤回与质量运营

## 1. 目标
教学纠错、撤回与质量运营是可信教学链的独立能力，服务可独立验证的学习，而非以生成量评价效果。

## 2. 范围与边界
限制操作同步完成权威阻断；恢复普通审批；通知失败不恢复错误内容。

## 3. 用户与交互流程
报告绑定实际delivery版本；严重错误权威停止并增加epoch；异步清理和通知，复核后新版本重新生成并审批；原测验结果不能静默改写。

## 4. UI布局
后台质量事件页显示错误等级、影响的答案版本、验证记录、阻断状态及复核人员；学生端显示纠错通知。

## 5. UX反馈
限制操作同步完成权威阻断；恢复普通审批；通知失败不恢复错误内容。 对用户区分不可用、需补条件、待核验和错误；不得将失败当已完成。

## 6. 前端
IncidentQueue、ImpactMap、CorrectionDiff、NoticeCard；权限隔离。

## 7. 服务
Core QualityIncidentService、ImpactResolver、Outbox；AI重建验证结果；02F独立批准。

## 8. API
POST /v3/teaching/deliveries/{id}/reports；POST /owner/v3/teaching/incidents/{id}/restrict；POST /owner/v3/teaching/policies；POST /owner/v3/teaching/policies/{id}/publish。详细请求/回执参见contracts/openapi.yaml；真实身份不由请求body自报。

## 9. 数据
复用quality_incidents，sw_teaching_incident_impacts、policy head；历史不可变。

## 10. 事务与不变量
限制操作同步完成权威阻断；恢复普通审批；通知失败不恢复错误内容。 冻结输入和回执；见INTEGRATION的锁序、幂等和权限线性化。

## 11. 算法与AI
统计错误放行、覆盖率、拒绝、引用质量；需独立标注和置信区间，03H正式实验。

## 12. 成本及调用
仅被授权的审核者读取最小证据，私人报告不得进入公共训练；不收学生纠错费。

## 13. 安全
限制操作同步完成权威阻断；恢复普通审批；通知失败不恢复错误内容。 未核验的资料和输出不能越权或直接作为已发布教学事实。

## 14. 异常恢复
报告绑定实际delivery版本；严重错误权威停止并增加epoch；异步清理和通知，复核后新版本重新生成并审批；原测验结果不能静默改写。 超时不视作PASS；失败保留原因与版本，重新执行需符合幂等和授权条件。

## 15. 测试证据
参考程序只覆盖特定离线样例；以下验收均需正式服务集成。

## 16. 验收标准
- TRU-08-AT01：重复报告 → 同一report requestKey幂等且异payload冲突。NOT_RUN。
- TRU-08-AT02：撤回旧答 → 已限制版本后读旧答拒绝。NOT_RUN。
- TRU-08-AT03：通知失败 → 通知失败保留阻断，异步重试。NOT_RUN。
- TRU-08-AT04：越权 → 越权人员不能看源或限制。NOT_RUN。
- TRU-08-AT05：未经批准恢复 → 无独立审批不能恢复。NOT_RUN。
- TRU-08-AT06：评测回归 → 回归未达资格门禁止新策略上线。NOT_RUN。
