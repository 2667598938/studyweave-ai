# PAR-02 · 解析任务调度、断点与失败恢复

## 1 产品目标与用户
支持几千页批量资料而不阻塞HTTP，并能定位解析失败的页。。使用场景：O05知识生产任务、U14资料进度。

## 2 功能边界
只管理解析，不重建03A采集任务或02D外呼队列；同一个来源可有多个解析profile版本；本地解析可重试，外部调用未知不得盲重试。

## 3 UI视觉与布局
JobMonitor 显示预检、排队、解析、复核及发布进度；总单元未知时显示不定进度，按页状态展示错误；取消与重试按钮分离。

## 4 UX与前端组件
JobMonitor {jobId}; useJobPoll(etag, cursor); cancel(expectedVersion), retry(failedUnitIds,expectedVersion); 错误详情只含安全错误码；刷新恢复状态。

## 5 后端服务与职责
Core ParseJobService 事务创建任务/单元；Worker claim/heartbeat/stage 按unit租约及fence；Core验证manifest再commit。对象先临时写入，DB提交后可读；孤儿对象由GC按保留期清理。

## 6 API接口
GET /parse/jobs/{jobId}; POST /parse/jobs/{jobId}/cancel; POST /parse/jobs/{jobId}/retry; POST /internal/parse/units/claim; POST /internal/parse/units/{unitId}/heartbeat; POST /internal/parse/units/{unitId}/commit。字段及错误响应见 contracts/openapi.yaml。

## 7 数据库与数据所有权
parse_jobs, parse_units, parse_revisions。Core权威写入，Python受控提交；表结构见SQL。

## 8 事务、状态及幂等
claim用短事务SELECT FOR UPDATE SKIP LOCKED，递增fence；lease到期旧worker禁止提交；同fence+hash重复返回已有回执，冲突409；取消先设置cancel_requested，运行单元协作退出；不发布半成品。

## 9 算法与处理策略
按页/章节分单元；大文件分页读取，指数退避+抖动，候选上限3次；失败分为输入永久错误、资源临时错误、待人工复核、外部费用UNKNOWN。进度=终态单元/已计划单元，计划冻结后才计算。

## 10 AI融合与费用
默认本地解析；仅明确需要模型推理的候选流程才走02F平台授权/预算/出站许可。私人资料的外部处理必须单独授权。 不依赖大模型即可完成本功能的基础路径。

## 11 安全、异常与恢复
服务身份绑定job/unit；限时对象URL；不写用户账本；外部模型必须走02F许可且当前阻断未解决时不调用。

## 12 验收用例
- PAR-02-T01：重复claim互斥；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-02-T02：过期fence拒绝；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-02-T03：commit重复幂等；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-02-T04：取消后禁止新claim；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-02-T05：单页失败可重试；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-02-T06：未知费用转对账。；测试环境执行，记录请求、结果和相关持久化证据。

## 13 交付证据与阶段
L1候选设计；正式代码需提供真实页面截图、API回执、SQL事务记录、错误回归及CI测试。参考解析器仅覆盖指定样板，不替代生产验收。
