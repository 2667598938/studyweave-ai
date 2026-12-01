# TRU-02 结构化答案草稿与逐claim绑定

## 1. 目标
结构化答案草稿与逐claim绑定是可信教学链的独立能力，服务可独立验证的学习，而非以生成量评价效果。

## 2. 范围与边界
缺失、重复、额外claim及跨run均拒；同hash幂等，不同hash冲突。

## 3. 用户与交互流程
将每条实质结论绑定义务；冻结canonical manifest，提交新版本后重新验证；答案、推导、单位、引用不得藏在未绑定自由文本中。

## 4. UI布局
草稿审阅页左右分栏：左义务清单及覆盖，右逐claim编号、类型、条件、结构化值；移动端折叠；未验证内容用草稿水印。

## 5. UX反馈
缺失、重复、额外claim及跨run均拒；同hash幂等，不同hash冲突。 对用户区分不可用、需补条件、待核验和错误；不得将失败当已完成。

## 6. 前端
ClaimLedger、ObligationCoverage、DraftDiff；最终学生页仅接收已发布结构。

## 7. 服务
AI DraftAssembler只接收固定schema，校验类型和义务；独立coverage checker；Core持有taskHash。

## 8. API
POST /internal/v3/teaching/deliveries/{id}/drafts。详细请求/回执参见contracts/openapi.yaml；真实身份不由请求body自报。

## 9. 数据
sw_teaching_drafts、sw_teaching_claims；每次revision不可变。

## 10. 事务与不变量
缺失、重复、额外claim及跨run均拒；同hash幂等，不同hash冲突。 冻结输入和回执；见INTEGRATION的锁序、幂等和权限线性化。

## 11. 算法与AI
开放自然语言的claim抽取可能漏掉暗含事实，当前仅固定结构任务；不能通过把多个结论塞进一个字符串绕过。

## 12. 成本及调用
草稿状态可流式，不流正文；重试需新版本及预算。

## 13. 安全
缺失、重复、额外claim及跨run均拒；同hash幂等，不同hash冲突。 未核验的资料和输出不能越权或直接作为已发布教学事实。

## 14. 异常恢复
将每条实质结论绑定义务；冻结canonical manifest，提交新版本后重新验证；答案、推导、单位、引用不得藏在未绑定自由文本中。 超时不视作PASS；失败保留原因与版本，重新执行需符合幂等和授权条件。

## 15. 测试证据
参考程序只覆盖特定离线样例；以下验收均需正式服务集成。

## 16. 验收标准
- TRU-02-AT01：空claim → 拒绝空清单，artifact=null。NOT_RUN。
- TRU-02-AT02：漏义务 → 缺少任一义务不可冻结。NOT_RUN。
- TRU-02-AT03：重复claim → 重复claim key冲突。NOT_RUN。
- TRU-02-AT04：未验证正文 → 自由正文不进入artifact。NOT_RUN。
- TRU-02-AT05：不同任务输入 → 改变task输入hash拒绝。NOT_RUN。
- TRU-02-AT06：旧草稿回执 → 旧draftHash回执拒绝。NOT_RUN。
