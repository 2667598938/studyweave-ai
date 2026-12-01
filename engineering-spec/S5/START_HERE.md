# S5 R1 统一工程契约
00权威与迁移→01全部50项冲突分派→02统一计费→03配置发布→04七项合成算术检查→05十八项待验收。固定基线 6730cd175ff84fd8343a5cf45300e8229c6c84d9。本轮只补逻辑合同与准确定位旧SQL限制，不生成可执行DDL或完整OpenAPI，未关闭冲突、未运行数据库/生产测试。下一批：逐表/接口差异、物理迁移设计与状态/事件合同；其后统一任务、学习、隐私、内容及全域动作。

R2：[物理实体字典](06-physical-entity-dictionary.csv)、[迁移设计](07-physical-migration-design.md)、[OpenAPI片段](08-billing-config.openapi.json)、[事件Schema片段](09-integration-events.schema.json)、[迁移追踪](10-migration-crosswalk.csv)、[结构检查](11-contract-structural-checks.json)、[合并说明](12-interface-event-merge-notes.md)。无可执行DDL及生产变更，非完整API；修正02F bundle_id nullable及R2订单无order_line事实。

R3：[学习与运行实体字典](13-learning-runtime-entity-dictionary.csv)、[任务与证据](14-learning-task-and-evidence-contract.md)、[Agent/订阅/同步](15-agent-automation-sync-contract.md)、[API片段](16-learning-runtime.openapi.json)、[事件](17-learning-runtime-events.schema.json)、[结构检查](18-learning-runtime-checks.json)、[迁移与验收](19-learning-runtime-migration-and-acceptance.md)。选择保留plan_tasks身份并允许独立任务；均候选，未运行DDL、接口或并发测试。

R4：[安全/隐私/教学实体字典](20-security-privacy-teaching-entities.csv)、[考试与权限](21-authority-exam-and-dispatch-gates.md)、[私人资料及记忆](22-private-data-memory-and-withdrawal.md)、[教学可信](23-teaching-integrity-and-content-release.md)、[动作安全矩阵](24-action-security-policy.csv)、[API](25-security-privacy.openapi.json)、[事件](26-security-privacy-events.schema.json)、[合成检查](27-security-synthetic-checks.json)、[验收](28-security-acceptance.csv)、[13冲突及出口](29-security-migration-and-exit.md)。仅候选，未生产验证。
