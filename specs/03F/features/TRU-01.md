# TRU-01 教学请求与义务清单

## 1. 目标
教学请求与义务清单是可信教学链的独立能力，服务可独立验证的学习，而非以生成量评价效果。

## 2. 范围与边界
UNKNOWN考试状态或题目权限不明立即BLOCKED；未审核任务仅sandbox。

## 3. 用户与交互流程
输入自然问题或指定题目ID；Core根据题目版本、独立考试session与服务端权限冻结义务清单；数学题义务至少含定义域、答案、题目要求的过程。用户补充条件创建新revision而非覆盖。

## 4. UI布局
教学端提问面板/目标任务卡；顶部当前知识、题型、模式，下方范围与显式条件；考试模式只有禁用说明。

## 5. UX反馈
UNKNOWN考试状态或题目权限不明立即BLOCKED；未审核任务仅sandbox。 对用户区分不可用、需补条件、待核验和错误；不得将失败当已完成。

## 6. 前端
TeachingIntentPanel、TaskConditions、ExamModeNotice；不能直接用客户端exam=false。

## 7. 服务
Core TeachingIntentService、ExamGate、ScopeResolver；AI只接收已冻结的taskHash、obligationsHash、snapshotRef。

## 8. API
POST /v3/teaching/deliveries；GET /v3/teaching/deliveries/{id}。详细请求/回执参见contracts/openapi.yaml；真实身份不由请求body自报。

## 9. 数据
sw_teaching_deliveries；复用考试session、03C read snapshot。

## 10. 事务与不变量
UNKNOWN考试状态或题目权限不明立即BLOCKED；未审核任务仅sandbox。 冻结输入和回执；见INTEGRATION的锁序、幂等和权限线性化。

## 11. 算法与AI
未知开放问题不能以模型自报的义务数作为完整性证据；独立义务提取器与专家审查后续。

## 12. 成本及调用
本地模式不外呼；学生外呼必须走02C/02D授权，平台工作走02F。

## 13. 安全
UNKNOWN考试状态或题目权限不明立即BLOCKED；未审核任务仅sandbox。 未核验的资料和输出不能越权或直接作为已发布教学事实。

## 14. 异常恢复
输入自然问题或指定题目ID；Core根据题目版本、独立考试session与服务端权限冻结义务清单；数学题义务至少含定义域、答案、题目要求的过程。用户补充条件创建新revision而非覆盖。 超时不视作PASS；失败保留原因与版本，重新执行需符合幂等和授权条件。

## 15. 测试证据
参考程序只覆盖特定离线样例；以下验收均需正式服务集成。

## 16. 验收标准
- TRU-01-AT01：客户端伪造模式 → 服务端独立考试阻断，0检索0外呼。NOT_RUN。
- TRU-01-AT02：跨用户task → 403且不返回题目/来源标识。NOT_RUN。
- TRU-01-AT03：请求重放 → 相同requestKey+hash返回原ID，异hash 409。NOT_RUN。
- TRU-01-AT04：题目版本更改 → 旧题目版本不允许新发布。NOT_RUN。
- TRU-01-AT05：缺条件 → 追问缺条件，artifact=null。NOT_RUN。
- TRU-01-AT06：快照过期 → 过期快照阻断，不能续用旧证据。NOT_RUN。
