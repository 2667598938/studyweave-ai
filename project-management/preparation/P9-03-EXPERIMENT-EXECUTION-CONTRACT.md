# P9-03 · 场景、计算、动画与实验执行候选
2026-12-04；不实施、不启用、不发布。43场景逐项输入域及独立判据见P9-03-SCENE-EXECUTION-MATRIX.csv（0c07eccd83f5b86d8b86a8fed65cf40b1a129640，blob e39cb95b02500edd348bb8f8fc3064fbbd17de4e）；15原模型及22视觉门见P9-03-MODEL-VISUAL-TRACE.csv（34969fc58bb69a966837a81ed29f90099b71b91c，blob de9b826423b74c4e720e63fdeb9fe5163265b99f）。原件均NOT_RUN。参考重放P9-03-LRU-REFERENCE-RECHECK.json（7145e570a54c39beb12cf1f992cfcd8a1eda37e2，blob f03e701f125ae737fbed7380e4150cbad396ae9b）：根据原序列用最近访问时间戳独立复算，12/12步匹配，9缺页、5置换。不是浏览器或生产引擎实测，不替代原题资格。
来源：LEARN04原规范 bd909f5b7705658f9fd9cf48fc78b8f4d335ccfe、原43目录39c8bda75720fc4734a058ebaf6fddd108efe23c、R2模型526e192420fc419edfcb443524d0251b9448699b、视觉286fe246b4c7682935677422ba3c5a791dcd9d83、R11 LRU轨迹6bb19b2937f58f09001f659c1d58ea79dc6f208b、R2 OpenAPI e26b932ed4285204ecadcfe42cddb5c3692815a2、S5/20 0ee83638a5452fdbd6dad6c48673a37f90a8d8a4。
## 1. 既有接口与权威
|原路由|候选约束|差异|
|---|---|---|
|GET /experiments、GET /scenes/{scene_id}|仅当前可访问、具资格scene_versions；返回版本、假设、类型、参数schema和来源|旧Scene对象需对账实际schema；目录不是可用资格|
|POST /experiments/compute|原x-owner ai，白名单确定性组件零外部模型；Core核权限、场景版本、考试锁及当前世代，执行器只计算|旧result/engine_version/checksum不足以独立表达run_ref、输入版本、未知状态和轨迹；需统一响应适配，不另造第二执行器|
|POST /experiments/records|原Core learning_sessions/outbox；记录真实学习行为，幂等回执|accepted不等于计算正确、提交或独立掌握；防伪run_ref|
|POST /admin/scenes、/admin/scenes/{scene_id}/publish|原editor/reviewer，scene_versions/review_records；注册组件、学科及正确性性能证据、Owner change和来源资格|不能凭单Owner或旧published布尔绕独审|
物理实体：旧scene_versions唯一(component_key,knowledge_version_id,revision)，S5 scene_component_revisions候选唯一(component_key,revision)，含props/result schema、engine、verification policy、动作白名单及qualification；旧场景扩展component_revision_ref、objective_ref、engine_ref、manifest_hash、verifier_receipt_ref。保留原场景ID，不能从未知旧JSON自动迁移为具资格组件。run_ref物理存储、结果对象及FK/CAS字段尚待S7整合；不得凭候选名声称已建表。
## 2. 运行、播放、证据三轴
输入快照候选：scene_revision、component_revision、engine_revision、模型适用域、类型化参数及单位、generation、input_hash、必要seed/求解参数、主体和源会话引用；只接受已注册schema、有限动作和有界计算。不执行任意脚本/网络/表达式eval。未知或不支持域明确拒绝。
运行事实候选：ACCEPTED/RUNNING/SUCCEEDED/FAILED/CANCELLED/UNKNOWN（映射原receipt及job，非新状态权威）；只有实际核验结果和当前资格才可交付，结果包含run_ref、输入及输出hash、引擎及环境版本、轨迹或参考、误差/限制、实际终态。重试同语义同key查原回执；参数更改新generation，新旧结果分别保存；旧世代结果不得覆盖新参数；未知不得伪造失败或盲重跑。取消请求不证明执行器未产生结果。
播放投影：READY/PLAYING/PAUSED/ENDED/ERROR仅显示状态；单步、回退、倍速不修改轨迹、真实运行、曝光或计分。轨迹每步事件前后状态、序号、数值/单位、数据变化及解释引用；按同一权威结果渲染图/表/代码/文字，渲染失败用当前合法文本/表格；静态媒体、固定轨迹、真实参数计算明确区分。源撤回停止新读与运行，合法历史按原权利；缓存不能复活。
预测绑定固定输入与版本，保存真实本人预测；揭示和实际提示记原曝光，不靠回退清除。观看、播放结束、预测正确不等独立答题；U32/U34回流只凭源回执，PLAN任务按完成条件判断。普通非AI合格有界计算免费，主动AI解释/智能配置按D14，禁止把确定性计算混成外部模型调用。
## 3. 精度与实际验收
A离散模型逐状态、计数、身份和不变量精确；B数学/工程记录单位、步长、网格、误差界及适用域，优先解析或独立参考，容差必须随模型版本验证。R2二阶atol/rtol 1e-10仅样板候选，不能推广到所有模型；R2置换1–8帧候选与R11 1–64帧合同并存，生产限额不擅定，须设备及复杂度实测。C证据可视化字符跨度及来源准确，开放语义人工独审；D预制解释媒体只显示固定示例。参数错、过时generation、撤权竞争、断网、超时、非法环、随机seed、浮点非有限、无解/不稳定、缺参考及重放均必须隔离实测。视觉22项含320px/200%缩放、键盘、读屏、低运动、断点、弱网、深浅色、性能与教学评估；全部NOT_RUN。O07画布及分镜只配置注册能力；OWNER19自由编辑器和计算扩展须另按其原签核/安全门整合，不在此开放任意执行。所有真实运行及发布资格仍开放。
