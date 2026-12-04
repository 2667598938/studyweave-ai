# C5 自主研发协同调整（Owner 2026-12-04 确认 OK）
生效原则：开发阶段放权，验收与上线继续严格；本文件覆盖 C4 中额外的领取/等待/登记阻断，不覆盖原产品授权、安全边界和正式验收条件。原77任务责任表不变（WorkBuddy 32、ChatGPT 45）。本次核实 C4 基线 c68934fe7be1cd34d1192ad34670b7977542733a；原控制账本不重置、不伪造 ACK、不删除既有记录。
- 已分配且已授权的任务由各自自主安排顺序、自主编写代码/测试/整改，无需对方 ACK、领取审批、全局合同冻结或前一任务独审完成。BOTH_ACK_REQUIRED、STALE_HANDOFF、仅A0 IMPLEMENT 白名单不再作为开发准入条件。C4 control.mjs、preflight.mjs 及 CONTROL-STATE.json 保留历史和可选交接用途，其非零退出不得单独阻断 C5 自主开发；不要求运行旧工具。
- 原实际技术依赖及合同不变量仍有效：尚未满足的部分可在隔离环境编写候选实现、模拟接口、禁用默认功能及测试，禁止将候选接入真实不安全路径、启用依赖未满足的功能或标记验收通过。A0 真实环境安全预检仍必需；A0 未独立验收不阻无依赖的开发或隔离候选，不得跳过 A1 实际集成/启用的原依赖。未知关键业务规则须登记，不能猜测并启用。OWNER-02 Q7、真实外呼/收费/生产仍未授权。
- 文件归属保留：自己负责的文件直接开发；git diff 自动记录实际变更，不必逐文件预领。共享或新路径先检查已有工作与归属，真实重叠只暂停冲突文件，其他工作继续。未知对方工作树不等于允许覆盖；不重置、不强推、不写 main，不擅改原合同、验收表或权限。新文件目录可按实际架构协调，不把旧候选路径当全仓白名单。
- WorkBuddy 已在 development/chatgpt-c4-core 提交实际成果；保留该分支现有工作，作为现阶段集成交接读取入口。ChatGPT 后续核心业务改动采用独立开发分支/补丁交付，不与WorkBuddy同时写共享文件。原Muse分支作为历史与审计对照，不能用其无变化判断无开发。正式分支整合须核真实HEAD与文件冲突，不盲合并。
- 每切片实测、提交、回读，读取审计分支 audit/e01-e03-20261204/reports/ 新报告，适用问题直接整改，P0/严重安全风险阻断受影响启用或不安全执行，P1影响验收则保持开放；其他无依赖工作继续。正式独立审计仍由另一代理负责，不得自批。未通过项保留真实状态。
- 预算纠正：300元人民币模型调用额度，旧账本40000积分仅历史误设，不作为有效预算，不换算成固定Token；实际扣费未知，按真实计费单位记录，240元预警，避免重复阅读研究及无效测试。成本记录不是开发门禁。
- 可选轻量工具：node tools/c4/c5-advisory.mjs --selftest 或 INPUT.json。输入 task/actor/files/stopChecked/stopped/isolated/noLiveServices/a0Preflight，选填 peerFiles、contractReady/dependenciesReady/actualAcceptance/independentReview。仅自报辅助检查，不是身份鉴权或自动审批；不需要双ACK、claim或人工逐任务签发。输出永远不授予启用/上线权限；未知新路径及对方状态为提醒，真实冲突/越权/停止/不安全环境为阻断。
- 本轮15项新工具合成断言在JS执行环境通过（no peer ACK；later assigned task without A0 closure；ChatGPT assigned core；wrong actor；actual stop；unknown stop；unsafe environment；live service；A0 preflight absent；protected spec；peer-owned path；real overlap；traversal；audit not development；never grants activation）；未运行Node CLI、未联调WorkBuddy客户端、未验证生产，不作为软件验收。现有 C4 历史工具和账本保留，不新增管理阶段。优先直接推进实际软件开发。
