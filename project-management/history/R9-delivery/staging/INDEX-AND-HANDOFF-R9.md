# R9 待授权的索引/任务池更新方案
父基线 d8dd03b5e69b848743f01923ca5deabeeeca6d7d。本文件只为入库计划，不能直接替代原文件。获明确GitHub授权后，读取当前main并校验仍为父基线；若变动先核冲突。以下所有原文件以精确blob归档至history，再作最小变更；不修改业务代码，不覆写历史。若原路径已存在且不同内容则停止。
1. engineering-spec/START_HERE.md（旧blob 0d6c289c4705f247cff11fcbb4745f0b959076cb）：追加R9链接，指向 project-management/rounds/20261202-R9.md、项目状态、稳定豆包入口和队列。说明R8历史状态不替代现行管理表。
2. product-freeze/START_HERE.md：追加NOTIF03待签、NOTIF04候选、AUTH研究进度；保持2/9与4/67，除非收到逐项签核。
3. project-management/PROJECT-STATUS.md（07832227dcc2464918bd857ada193ca9c0dcae7f）：R9，A0唯一READY、A0证据未见，A1候选未冻结、A2-3 R2研究，NOTIF04候选；未批准不计进度。新增30条通知验收，累计93条NOT_RUN（63+30）；A1 R9 22条、A2 R2 28条均为新增候选登记，不能算软件测试。
4. TASK-REGISTER.csv（21e4a7aad09031b9015101c912fbd5626fe88cfc）：AUTH-A1改RESEARCH_R9_BLOCKED，AUTH-A2改RESEARCH_R2，ACCOUNT06改RESEARCH_NOTIF04_NOTIF03_PENDING；授权/依赖不变。AUTHORIZATION-REGISTER.csv（4bd17bdcacb9e61eda49b441c3379f1a977a6a7d）仅更新研究证据指针；任何NOTIF签核按实际答复另写原始签核文件。
5. IMPLEMENTATION-QUEUE.json：对真实R8原件应用 staging/IMPLEMENTATION-QUEUE-R9.patch.json；仅revision、source_parent、A1/A2候选合同路径变动，READY集仍只有AUTH-A0。验证每条Git blob引用、依赖及授权；队列不能创造权限。
6. handoff/DOUBAO-START-HERE.md（33846c5fa0abeb2e207c9eed5be6fbbb4cfd915f）和 NEXT-TASKS.md：更新R9候选指针，保留稳定领取规则。R4历史ZIP措辞由现行Git分发规则裁决，私人G0证据仍需本地原件；不得误称已经收到。CONTRACT-INDEX.csv保留历史标签，新增R9活动索引而非替换旧合同。
7. 发布后重新读取实际main，逐文件比对本地原始字节的Git blob及SHA256，核对队列唯一READY与所有链接。未完成前只说候选，不能声称已经入库。staging/内计划与patch不直接作为活动合同。
