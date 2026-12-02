# 豆包唯一正式研发入口
当前已授权任务：AUTH-A0 隔离基础工程；实际交付尚未收到。AUTH-A1 未授权编码。
先 fetch origin main，检查实际 HEAD、工作树和远程；勿覆盖本地未提交工作。本文创建于规范基线 2ffba88d96a2735d021f979ff0f926fb1e9df257 之后的纯文档提交。该基线必须为当前实施起点的祖先；核查后续差异，不盲目重置。
## 必读顺序
1. [项目状态](../project-management/PROJECT-STATUS.md)、[任务表](../project-management/TASK-REGISTER.csv)、[授权表](../project-management/AUTHORIZATION-REGISTER.csv)。
2. [A0实施合同](../engineering-spec/product-freeze/reviews/AUTH-A0-implementation-handoff-R4.md)、[Owner实施授权](../engineering-spec/product-freeze/reviews/AUTH-A0-owner-authorization.md)、[12项验收](../engineering-spec/product-freeze/reviews/AUTH-A0-acceptance-R4.csv)。
3. [原始规范索引及Git blob](CONTRACT-INDEX.csv)、[G0审查](../engineering-spec/product-freeze/reviews/AUTH-G0-review-R4.md)、[历史冲突表](../engineering-spec/product-freeze/reviews/AUTH-G0-conflict-crosswalk-R4.csv)、[工程入口](../engineering-spec/START_HERE.md)。阅读原AUTH01–20、整体签核、S1/S2/S5/S7及架构、R3/R4/R5；索引不是原文的替代。
4. [A1 R4索引](../engineering-spec/product-freeze/reviews/AUTH-A1-R4-index.md)、[R5增量审查](../engineering-spec/product-freeze/reviews/AUTH-A1-R5-review.md) 仅供衔接，不得编码A1。
## 分发澄清
GitHub 中已核验的原始合同文件是正式交接来源，不再将本地ZIP是否存在作为分发前提。R4合同中旧提交号及下载解压描述属于历史交付方式，业务/安全/实施边界不变。G0原始报告由豆包沿用自己的本地原件，不公开入库；若缺失影响某项实际核验，列出具体缺失证据，不能自行猜测或宣称已读。若合同文件缺失、摘要不符或存在实质冲突，停止受影响切片并报告，不阻断无依赖任务。
## 实施边界
只做A0：Java Spring Boot、Vue3/TS、隔离MySQL、依赖构建、基础shell、真实health/readiness、空库迁移工具演练与测试。可本地分支提交；禁止自行推送、合并、认证业务、真实邮件、支付、生产数据、外部AI及正式迁移。交付代码差异、版本锁、真实构建/测试命令日志退出码、截图、12项验收及未运行事项。A1待A0验收及另行授权。
