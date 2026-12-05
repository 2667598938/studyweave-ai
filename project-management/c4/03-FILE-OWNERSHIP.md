# C6 文件归属

按 [C6 Owner 接管指令](../c6/01-AUTHORIZATION.md)及[77 项最新职责](02-TASK-OWNERSHIP.json)，Codex 在 `development/codex-c6-unified` 写入获准范围的应用、迁移、测试和交付文件。可分派给同一 Codex 任务的独立工作树，按文件隔离并在合并前核对真实差异。保留原作者、原合同、授权和验收记录。

ChatGPT 负责独立工程审计。独立审计报告、签核记录及发布批准由原权威维护。Codex 提供证据和整改，不代签。历史工作树及分支继续作为留档。

## C5 文件所有权与冲突控制（历史）
Owner 2026-12-05 确认更换执行模型，沿用2026-12-04批准的50/27分工。当前基线 51fde7a0009908ce09ba416e2bf492981c486b8b；依据 [02-TASK-OWNERSHIP.json](02-TASK-OWNERSHIP.json)。本次只改变工程责任，不改变原任务/合同/依赖/验收/启用权限；不覆盖未提交本地成果。原WorkBuddy及GLM应停止对同一工作树/共享文件的新增写入，Kuka-T接管与本地状态待实际核实，不以ACK作为开发审批。

|路径或职责|写入责任|
|---|---|
|apps/core/src/main/java/com/studyweave/a0/**、a1/**|Kuka-T，保留已存在成果|
|后续认证、账户安全、学习计划、知识中心、主动学习、错题复测、学情、个人图谱、可信答案、教学质量事故、版本管理及研发管理的任务专属实现和测试|Kuka-T，按原任务合同与实际目录划分；不能以目录猜测为由覆盖另一代理代码|
|apps/core/src/main/resources/**、apps/core/pom.xml、mvnw、.mvn/**、apps/web/**、infra/**、tests/evidence/**|Kuka-T主集成；ChatGPT核心变更通过独立分支或补丁交付，接口、依赖、迁移和应用集成统一由Kuka-T处理|
|apps/core/src/main/java/com/studyweave/domain/**|按当前77项任务归属拆分，Kuka-T负责50项的专属业务文件；ChatGPT负责27项中的核心领域文件，不将整个domain目录一刀切独占|
|packages/engines/**、knowledge-assets/**|ChatGPT主责专业动画、实验计算、知识资产核心标准和引擎；Kuka-T负责知识中心等获准任务的消费、适配及专属UI/API。共享知识资产/引擎文件保持单写者|
|AI核心协议转换、模型调度、深度工具绑定、复杂账本、支付、评分、同步、隐私等27项中的核心专属实现|ChatGPT；Kuka-T做适配、UI、集成及交叉验证|
|c4-preparation/WorkBuddy/**、c4-preparation/GLM/**|保留既有历史及证据；Kuka-T可在既有交接文档追加明确署名的进展或在c4-preparation/Kuka-T/**新建记录，不篡改原历史|
|tools/independent-audit/**、独立审计分支reports/**|ChatGPT独立审计职责；本次不修改审计工具或报告|
|engineering-spec/**、原任务池及原验收表|原合同保护，禁止未经授权更改|
|project-management/c4/**|已获准的责任与交接规范由协调者更新；其他控制文件保留历史，禁止双写或伪造ACK|

## 实施原则
- Kuka-T在现有获准分支 development/chatgpt-c4-core 继续，不重置、不强推、不写main。ChatGPT核心业务交付在独立开发分支/补丁中，不与Kuka-T同时写入共享业务文件。现有核心分支/补丁保留，核实实际HEAD后集成；本次不新建或改写任何核心开发分支。
- 责任以任务ID为准，目录是实际文件分工的辅助说明。每切片自动用git diff记录文件；没有真实重叠时不需要逐文件领取/审批。确有重叠，仅协调相同文件及共享接口的单一写者，其余工作继续。
- 跨领域合同由原权威约束，候选实现不得作为正式启用或验收。独立复验方不得对自己编写的代码自签；Kuka-T负责实现的任务由ChatGPT独立审核，ChatGPT负责实现的任务由Kuka-T交叉审核并保留Owner原最终验收权。
- 原控制账本和C4/C5旧身份检查工具是历史辅助，不是现行门禁；旧工具不认识Kuka-T，不得作为当前责任权威或强制执行。保留历史记录，不伪造ACK，不要求另建控制系统。
- 任何新任务ID、新产品能力、真实服务或生产授权均不由本文件产生。
