# C5 自主研发协同调整（历史归档）

执行方分配已由 [C6 Owner 接管指令](../c6/01-AUTHORIZATION.md)继承并更新。下列 C5 执行方、分支和交叉分工用于追溯。原合同、安全、技术依赖和验收边界继续按当前 C6 入口执行。
生效原则：开发阶段放权，验收与上线继续严格；本文件覆盖 C4 中额外的领取/等待/登记阻断，不覆盖原产品授权、安全边界和正式验收条件。77项原任务池不变；Owner于2026-12-05确认Kuka-T继承GLM原50项，ChatGPT保持27项；此前GLM 50/ChatGPT 27及WorkBuddy 32/ChatGPT 45均为历史责任。以02-TASK-OWNERSHIP.json当前版本为准。本次核实 C4 基线 c68934fe7be1cd34d1192ad34670b7977542733a；原控制账本不重置、不伪造 ACK、不删除既有记录。
- 已分配且已授权的任务由各自自主安排顺序、自主编写代码/测试/整改，无需对方 ACK、领取审批、全局合同冻结或前一任务独审完成。BOTH_ACK_REQUIRED、STALE_HANDOFF、仅A0 IMPLEMENT 白名单不再作为开发准入条件。C4 control.mjs、preflight.mjs 及 CONTROL-STATE.json 保留历史和可选交接用途，其非零退出不得单独阻断 C5 自主开发；不要求运行旧工具。
- 原实际技术依赖及合同不变量仍有效：尚未满足的部分可在隔离环境编写候选实现、模拟接口、禁用默认功能及测试，禁止将候选接入真实不安全路径、启用依赖未满足的功能或标记验收通过。A0 真实环境安全预检仍必需；A0 未独立验收不阻无依赖的开发或隔离候选，不得跳过 A1 实际集成/启用的原依赖。未知关键业务规则须登记，不能猜测并启用。OWNER-02 Q7、真实外呼/收费/生产仍未授权。
- 文件归属保留：自己负责的文件直接开发；git diff 自动记录实际变更，不必逐文件预领。共享或新路径先检查已有工作与归属，真实重叠只暂停冲突文件，其他工作继续。未知对方工作树不等于允许覆盖；不重置、不强推、不写 main，不擅改原合同、验收表或权限。新文件目录可按实际架构协调，不把旧候选路径当全仓白名单。
- Kuka-T继承GLM及WorkBuddy已有成果及工作分支 development/chatgpt-c4-core，作为现阶段集成交接入口。ChatGPT后续核心业务改动采用独立开发分支/补丁交付，不与Kuka-T同时写共享文件。原Muse分支作为历史与审计对照，不能用其无变化判断无开发。正式分支整合须核真实HEAD与文件冲突，不盲合并。
- 每切片实测、提交、回读，读取审计分支 audit/e01-e03-20261204/reports/ 新报告，适用问题直接整改，P0/严重安全风险阻断受影响启用或不安全执行，P1影响验收则保持开放；其他无依赖工作继续。正式独立审计仍由另一代理负责，不得自批。未通过项保留真实状态。
- 预算纠正：300元人民币模型调用额度，旧账本40000积分仅历史误设，不作为有效预算，不换算成固定Token；实际扣费未知，按真实计费单位记录，240元预警，避免重复阅读研究及无效测试。成本记录不是开发门禁。
- 历史可选工具：tools/c4/c5-advisory.mjs及旧C4工具仍按旧身份和旧责任表设计，本次不修改其源码或账本。新分工后不得用其旧输出判定现行授权，不需要运行或迁移旧工具。原历史使用说明（不再适用当前身份）：node tools/c4/c5-advisory.mjs --selftest 或 INPUT.json。输入 task/actor/files/stopChecked/stopped/isolated/noLiveServices/a0Preflight，选填 peerFiles、contractReady/dependenciesReady/actualAcceptance/independentReview。仅自报辅助检查，不是身份鉴权或自动审批；不需要双ACK、claim或人工逐任务签发。输出永远不授予启用/上线权限；未知新路径及对方状态为提醒，真实冲突/越权/停止/不安全环境为阻断。
- 本轮15项新工具合成断言在JS执行环境通过（no peer ACK；later assigned task without A0 closure；ChatGPT assigned core；wrong actor；actual stop；unknown stop；unsafe environment；live service；A0 preflight absent；protected spec；peer-owned path；real overlap；traversal；audit not development；never grants activation）；未运行Node CLI、未联调WorkBuddy客户端、未验证生产，不作为软件验收。现有 C4 历史工具和账本保留，不新增管理阶段。优先直接推进实际软件开发。


## Owner 2026-12-04 分工增补（历史记录；2026-12-05仅更换执行模型）
GLM主责50项、ChatGPT主责27项，额外转交18项见02表；文件边界见03，交接见04。保留原C5自主开发，原安全、实际依赖、验收和正式启用要求不变；不新增领取、ACK或逐轮审批。历史工具测试结果仅对应原版本，不视为当前分工工具通过。预算300元人民币保持不变，实际扣费未知。


## Owner 2026-12-05 执行模型更换（C5 历史记录）
Kuka-T完整继承GLM的50项主责、文件边界及集成交接职责；ChatGPT保留27项主责和独立审计。原任务编号、范围、真实依赖及正式验收不变，不新增管理门禁。以02/03/04当前内容为准。现有核心开发成果、历史审计、GLM本地未提交工作均不得覆盖。原300元预算不自动增加或转移；Kuka-T平台额度和实际扣费以可见服务记录为准，未知不估算。旧控制工具继续仅作历史辅助，不要求运行。此登记不代表TRAE客户端已实际切换、读取或运行。
