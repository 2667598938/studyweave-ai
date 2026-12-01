# 接口实施补记
- 上述接口为新增候选，不是完整R2 OpenAPI替换；旧evalStart/evalResult必须代理新逻辑。`Resource`是受理回执，不包含完整样本正文。质量policy登记及独立审批暂走O02待实现适配；本包仅描述policy表，不提供可直接发布policy的API。完整列表分页、对象上传/下载、盲审任务分配、审批执行与流式进度尚需依赖O02/存储专项；不得用本包的读资源接口代替它们。
- dataset/case import 原文与gold仅经已授权对象服务；case输入的source_ref/rights_ref/hash不是授权证明，服务端验证。freezeDataset 创建审批申请，服务端重算manifest、许可及审核记录，不能由客户hash决定。
- createEvalPlan 每个run仅绑定一个bundle及arm，多个实验臂分别创建run并共享experiment_key和相同冻结样本计划；比较前核验同family与scope。bundle需在相应环境已批准。服务端冻结具体case清单、主family代表、预算、采样规则、manifest。RunView在PLAN状态返回plan hash；start只允许同hash。EXTERNAL尚未支持，返回422 PLATFORM_PERMIT_UNAVAILABLE；fixture不能签发资格。金额必须为0（fixture）或依实际已批准采购方案（后续）。
- recordEvalResult 的fence、plan_id、sample_key均验证；客户端或模型不能自报candidate_state为最终真值，worker写候选、独立scorer复核才参与汇总。原始结果hash冲突建案；score唯一键与证据版本绑定。CaseScore的N/A必须符合case rubric；不覆盖历史。
- ReportView是单scope和单bundle的报告视图；比较多个臂分别生成报告，report artifact携带全部样本、配对与scope映射。ReportBuild只允许固定终止运行及预登记policy，不能通过改变指标口径重算有利结果。高风险卡片与报告公开字段采用白名单。
- QualificationRequest不能直接批准，O02执行前复核证据来源、hash、版本、样本、门槛、独立审批和DB时间；ACTIVE还要真实灰度观察。撤销不等待第二审批，事后审查；恢复重新申请。Public card实时读资格有效性，若撤销/到期或未测则状态降级。
- 内部接口须mTLS+具体service scope+audience+环境+短期凭据；审批/减权操作要求step-up MFA。If-Match ETag与服务端版本对应；用户不得传actor。所有列表与内容权限服务端校验。
- MonitorView仅为归一化比例与p95 latency摘要；完整时序、币种费用、直方图等由可观测服务及后续接口提供。没有完整数据不得显示0。旧R2通用DTO的迁移、错误码统一、真实OpenAPI合并与网关鉴权均待实施。
