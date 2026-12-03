# P10-04 · 评分、复评与重评权威工程候选
2026-12-04。仅工程准备，不启动真实评分服务。原10科rubric与24条状态转换逐行保留于P10-04-GRADING-RUBRIC-STATE-TRACE.csv，提交c65dfb4c2e8456132eb1dba1c9e0cf741fb2f535，blob 7ea174ab9ba7be53df18d2aa6d48cbcb292d6712。来源：P04原合同1d7a48a01f020058703d4e92769a224a73106c2b，rubric 598592d094f898c101d67d7cd4ba61a38f657d69，state 1e27c149a4069930e8217e1897f2bebaa27da3c3，reference arithmetic 5fedf1ecb245caee53f4fce7ec86e9f13f821b33，source/gates 854c7e03c4bed0a7f0c23790376a1b75a5018288；R2 DDL及S5/13沿P10-02锁。所有运行验收NOT_RUN。
## 1. 原答与评分修订
P02/P03冻结原提交及真实持久化草稿水位，P04只读原答、题/答案/量表/规则/范围版本及response_digest。旧learning_attempts.score DECIMAL(20,8) nullable、correct nullable为兼容有效确认投影，不再作原始评分写权。S5 attempt_grading_revisions 原UQ(attempt_id,revision)，包含rubric_version_ref/status/score/max_score/correct/evidence_ref/supersedes_id；扩展稳定评分记录身份、冻结提交引用、grading_generation、score_kind/publication_state/review_case_state及证据有效性；物理名和字段未冻结。必须区分同一题多次尝试、同一尝试多个评分修订、跨科映射和评分点。当前确认头唯一，旧revision仅合法历史；新revision/有效头/证据generation及outbox同事务，消费者按稳定身份和修订替换有效贡献。缺原答、题图、答案、量表、评分资格/许可，结果待评/阻断，不以0掩盖未知。旧status映射必须有历史证据；不由旧correct猜独立或正式评分。
## 2. 确定性与开放评分
单选稳定选项ID；多选集合及本题已核规则；数字精确整数或有版本的绝对/相对容差、单位及量纲，拒非法NaN/Inf（除另获准表达式规则）；符号题检查原定义域、解集、参数分支、积分常数，CAS未知待评，有限样本不证明恒等。rubric版本固定评分点、依赖、互斥、封顶、允许替代路径及舍入规则。分数定点整数刻度/精确decimal候选映射旧DECIMAL，禁止float累计；具体刻度、转换精度、溢出及舍入待规则冻结。原图、OCR候选、确认转录分别保存，关键符号不清待核。普通评阅不执行任意代码。开放主观题AI只能估分或草稿，合格人工独审后才确认；未具备真实人工能力明确待评。模型须独立题族切分、双标裁决、严重误判/MAE/一致率/kappa/覆盖/弃权和分组不确定性评估；实际阈值和生产资格未确定，不因模型自报置信或两模型一致放行。
## 3. 总分、选做与显示
确认得分、已确认满分、待评满分、无效满分、估分及规则有效总满分独立；仅可核规则定义的实际空白才可0，缺文件/未同步未知不计零。有效分母变化按冻结政策及真实审批，选做按允许组数量，不把全部候选满分相加；不均摊综合题的分数。确认率/分值率用对应已确认分母，不拿部分成绩冒充完整考卷；历史争议分与当前有效状态分开，修订替换贡献而非累加。P04原12项参考检查仅旧报告，不是本轮运行测试或评分器资格。
## 4. 复评与事故
复评草稿由本人确认；request key绑定主体、稳定评分记录、revision、规范化争议内容。案件DRAFT/SUBMITTED/ACCEPTED/REVIEWING/ADJUDICATION/RESOLVED/CLOSED/REOPENED及REJECTED沿原24状态矩阵；案件进度不是分数发布。作者、独立审核、裁决分权；客服与Owner不自动拥有改分资格。原答不可换；新增说明标为非原答；独审默认隔离身份、会员和原AI评分。可升降维持撤销。7天/2与5工作日为候选服务目标，不承诺真实SLA；平台错误、无障碍及长期未评例外保留，必要纠错及已签基础评分/复评免费。O06/O08事故先冻结新用，按受影响提交/目标版本/incident ID幂等重评；实质题面变更不可拿新题评旧答，走获准作废/免扣/重考政策。旧generation或版本不得覆盖新确认；部分失败保持待处理，不批量给0。结论发布与通知分属真实回执。
## 5. API、事务及事件边界
原POST /attempts、GET /attempts/{attempt_id}/feedback、P02/P03原提交；读反馈须原考试锁安全结束且当前源/用户授权，隐藏评分密钥不进入载荷。复评/评分发布原路由需S7全量定位后冻结，不创平行评分权威。ACT024只读证据及复评预览、O06-ACT04审批预览，不授评分发布权限。主动AI额外解释依D14报价与外发许可；系统基础及必要纠错不暗扣。锁序候选：当前主体安全头→原attempt/提交→当前评分头与证据generation→按序评分点/案件；事故批处理按稳定ID逐项，跨域通知/学情不持锁同步写。实际全局锁图、CAS、幂等、事务失败注入及schema合并未验证。版本化事件含score_record_id、revision、previous_revision、submission_ref、rubric/rule_version、reason、evidence validity、published_at；对账原事件封装后再注册，P05/P06消费者不得自行改分。
## 6. 隔离验收候选（NOT_RUN）
- 未冻结/缺图/答案未知→阻正式评分，确认空白与未同步分别验证；检查真实原答、规则、回执及NULL/0差异。
- 重排选项、重复/非法选项、单位错误、边界值、CAS超时和开放多解→按审核规则评分或待评；保留独立判据、原始输入和真实输出。
- 同一尝试同时产生估分和确认分、部分待评、选做组/跨学科题→确认总分及有效分母不重复，估分独列。
- 同键重复复评、异载荷、非本人、无资格审核、利益冲突→只受理一次；原分及原答不改；真实ACL、案件与审计。
- 事故重评、两worker竞态、重复/乱序事件→唯一最新有效修订与证据generation；旧分合法历史，下游不累加。
- 考试ACTIVE中尝试读取反馈及评分、权限撤回、外部模型不可用→全域阻泄露，普通必要服务可用且无暗扣，真实拒绝/账本/回执。
原77条验收逐例仍待P10-06执行路由及实际测试。实际MySQL/HTTP/评分器、学科独审、题库与服务资格未验，S7和LEARN-CROSS保持。下一P10-05。
