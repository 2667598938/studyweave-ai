# 来源与验证边界
远端固定基线：https://github.com/2667598938/studyweave-ai/commit/17ba2b5660213fa101e941616a8489b9f44d49c8
本轮实际读取下列研究分支文件（共同前缀 research-archive/product-mainline/）：
- OWNER-19-R2-fullstack-R2/owner-signoff.md — b52a3083388308d0f9d1cc432b22477c8e4c5fcc；批准边界与149项NOT_RUN。
- OWNER-19-R2-fullstack-R2/original/01-data-query-contract.md — 0c72792c4539695c6831a36060e9b159a93bf82b；T1基线。
- OWNER-19-R2-fullstack-R2/original/04-workflow-event-contract.md — 4e970dd916e3bf03aa53204b782076771d1520b3；T2基线。
- OWNER-19-R2-fullstack-R2/original/06-frontend-studio-contract.md — e00a86f95cfcda2b235da4d07dad534240c48e3b；T3基线。
- OWNER-19-R2-fullstack-R2/original/02-field-types.csv、03-query-operators.csv、05-workflow-node-catalog.csv、07-material-contract.csv、08-studio-interaction.csv、12-source-register.md — 本轮回读文本，未重新计算全套原ZIP SHA256。
- OWNER-19-R2-fullstack-R2/original/10-owner-cross-overlay.csv — 40733a781082912f503f2921698e92d9fafc591d。
- OWNER-CROSS-R2/original/01-remediation-contract.csv — 40a70bd05cff1533fb85049167864a88440d0b57。
- OWNER-02-Q7-R2/owner-signoff.md — d1e2a8a108692fe83316430d515b87602e9ee689。
外部公开参考（2026-12-04查询到官方页面；仅借鉴通用原则，不代表选型、集成实测或合规认证）：
- JSON Schema object: https://json-schema.org/understanding-json-schema/reference/object — 对象额外字段约束、required及null/缺失区分；映射J06/T1.02。
- Temporal Workflow Definition: https://docs.temporal.io/workflow-definition — 工作流历史重放与版本兼容；映射J05/T2.04，不意味着采用Temporal。
- Temporal Activity Definition: https://docs.temporal.io/activity-definition — 外部动作可能重试，幂等须由调用者设计；StudyWeave进一步按业务义务而非run/step识别，映射T2.02。
- W3C WAI APG Modal Dialog Pattern: https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/ — 焦点、键盘退出与模态行为；映射T3.04，实际读屏测试NOT_RUN。
- WCAG 2.2 Focus Not Obscured: https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum — 编辑器固定控件不遮挡焦点，映射T3.01。
局限：未逐一回读67个产品族全文、未核完实际页面构建/全部物料属性、未跑真实迁移/事务/网络/浏览器/读屏/负载，不选择物理数据库、工作流框架或渲染框架，不发布生产配置。
