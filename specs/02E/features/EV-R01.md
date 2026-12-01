# EV-R01 · 评测实验登记、执行、预算与恢复
状态：L1候选设计；实现与业务验收未执行。关联 O15/A08；P29；02C/02D。

## 1. 产品目的与角色
实验负责人；实现固定样本、固定臂、重复次数、执行清单、逐样本结果与可审计失败。
## 2. 功能边界
登记方案属于本功能；不代替下一环节的独立审核或发布权限。实际状态由服务端证据决定。外部真实调用和生产变更不在本交付范围。
## 3. 操作流程
登记方案→冻结样本和分母→批准预算→入队→本地fixture或受控外呼→落结果→汇总→复核；取消停止新样本，在途仍结算；断线只重读运行；重试独立attempt且保留原失败，主指标采用预注册first-attempt。
## 4. UI与视觉
ExperimentBuilder：选数据版本/scope/实验臂/重复次数/预注册阈值（多个臂分别创建run）；右侧预计请求数和采购成本上限，标本地/外部；运行页矩阵显示planned、complete、unknown、cancelled，进度不能只数成功项；每行可查看脱敏trace。
## 5. UX及失败恢复
操作前展示当前环境与目标版本；读取失败保留上次成功结果并标时点，禁止把失败渲染为空数据。提交后返回资源ID或申请ID、状态和下一步；409需刷新版本，422定位字段，403不泄漏未授权对象。具体业务失败按下文与共享契约处理。
## 6. 前端组件与事件
ExperimentBuilder(datasetId,bundleIds), RunProgress(runId,cursor), CaseResultDrawer(runId,sampleKey), StopDialog(impact)；emit plan/start/cancel；查询进度用GET，不重发运行。
## 7. 后端服务与职责
EvalPlanner生成固定sample_key=case_id/arm/repetition的计划；EvalWorker通过现有dispatch调度，lease/fence保护本地任务；EvalResultWriter以唯一键保存每个计划结果；复用eval_runs与eval_results，不创建第二运行表。
## 8. API契约
createEvalPlan, startEvalRun, getEvalRun, cancelEvalRun, recordEvalResult；字段/状态见 contracts/openapi.yaml，写操作幂等键绑定actor、环境、操作与canonical body；请求主体由认证解析，不信任客户端角色。
## 9. 数据库与索引
eval_run_manifests与eval_case_plan绑定原eval_runs；eval_case_scores引用eval_results；计划、输出摘要、评分证据独立hash；不把模型内容放入指标日志。；DDL详见contracts，跨服务只传ID/hash/版本，不创建跨库外键。
## 10. 业务规则、事务与状态
登记方案→冻结样本和分母→批准预算→入队→本地fixture或受控外呼→落结果→汇总→复核；取消停止新样本，在途仍结算；断线只重读运行；重试独立attempt且保留原失败，主指标采用预注册first-attempt。。按共享契约执行版本检查，冻结对象不得直接编辑。涉及审批的写入先创建已有owner_change_requests，只有独立执行器可生效。
## 11. AI融合
实验负责人；实现固定样本、固定臂、重复次数、执行清单、逐样本结果与可审计失败。 管理助手只读已脱敏的证据摘要，可草拟申请；不得替代金标、签发质量资格或绕过外呼门。
## 12. 算法及验证
对照臂 B0原始、B1提示、B2 RAG、B3 RAG+工具、B4独立审查、M完整门控（逐臂固定模型及参数）；按同family配对，重复不增独立n；预先冻结样本选择、seed、执行环境；供应商seed不保证确定性。
## 13. 计费与资源
本批仅允许LOCAL_FIXTURE。真实上游、外部embedding、LLM judge均BLOCKED：02C通用平台许可未定义，不借学生额度、不伪装02A凭据探测。后续需预算/claim/结算专用安全设计。
## 14. 权限、隐私、安全
实验负责人角色最小权限；环境隔离、审计、对资源范围重新授权；数据集金标与生产用户内容不向普通运营公开。参见权限表与共同安全边界。
## 15. 验收测试
EV-R01-T01 无平台许可禁止云评测；T02 取消不改分母；T03 同sample重复写同hash幂等；T04 不同hash建冲突；T05 运行后改计划拒绝；T06 超时保留失败/UNKNOWN。
以上业务场景全部 NOT_RUN，参考数学/门控测试不能代替真实服务。
## 16. 交付证据
实际组件截图、API契约测试、SQL迁移与并发测试、完整版本化报告及审计关联；达到L3/L4须提供真实命令、版本、输入、输出及失败记录。
