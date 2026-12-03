# P10-02 · 题库、专项练习及套卷蓝图工程候选
2026-12-04；仅工程准备。原P01、P03签核及原合同见P10-01源锁；P03/04-source-and-blueprint.md blob a8254dae8e49c7998500a8358deaa0aaab4a67d1；R2 DDL 687ca265346686f236d31178a50ef6cffc52dbb2、OpenAPI e26b932ed4285204ecadcfe42cddb5c3692815a2；S5/13 5a16e527f199af892fd089e07d9d10004ef35ded。所有运行验收NOT_RUN。
## 1. 物理权威对账
|原对象|保留语义|缺口与候选调整|
|---|---|---|
|questions（id、knowledge_id非空、kind、status、current_version_id）|稳定逻辑题身份及有效版本头|单knowledge_id不满足跨学科/多目标/私人题未知知识；用受控映射补充，不复制逻辑题；原必填字段迁移需实际数据证据|
|question_versions（question_id,revision唯一；stem/answer_key/rubric JSON非空；source_id可空）|固定原题版本及引用|题面、答案、量表、材料版本分别具资格，发布快照绑定；无答案自学题不能靠空JSON伪造答案；服务端明确缺失语义，物理调整待冻结；答案字段不可进入学生独立载荷|
|03A source_registry桥接、manifest、rights head/snapshot|来源真实性、完整性、权利用途及当前epoch|转载是渠道非题型；AI原创不能标真题；公开展示、独立测验、评分、外发各有资格；缺原卷、未知答案或权利阻正式发布|
|exam_runs/exam_items|考试场次及冻结题序；exam+ordinal唯一|旧started_at必填与PREVIEW/READY不相容，预览保留独立候选而不造考试事实；旧points整数不证明所有规则精度，选做分母及年度规则另核；不直接扩写历史场次|
|learning_attempts|本人原答、原版本、user+client_attempt_id唯一|普通/独立/模考均复用原答权威；session_id与exam_item_id归属必须服务端核；修改已提交答案是新尝试；旧score/correct为当前兼容投影|
P03试卷逻辑身份候选为考试年度、科目代码、院校/专业适用范围、卷型及真实来源；试卷版本绑定题版本、材料组、原序、规则、量表、有效分值及工具许可。原R2相关表未见完整纸卷版本/蓝图字段，不据此宣称全仓没有既有候选；后续全局S7定位后再定物理名。七考试科目、十独立学科，408四子科独立入口及总览；一道综合题总量计一次，无审核拆分列跨科未分配。
## 2. 筛选、预览与确认
原GET /questions、POST /attempts、GET /attempts/{attempt_id}/feedback、POST /admin/questions/versions及publish、POST /exams等路径沿原处理器。逻辑命令候选：question.search、practice.prepare、practice.start、attempt.save/submit、paper.blueprint.preview、exam.start。先核当前主体/范围/题版本/权利及资格，再筛选和组卷；固定输入hash、种子、候选版本与材料组，记录未满足的硬约束和可放宽软偏好。独立/模考预览只返回元信息，不能返回题干/隐藏答案；普通专项预览依权限和曝光策略。本人确认具体快照，重验版本/资格及考试锁。缩量或调整硬约束必须新预览、明确确认；禁止暗补其他学科、跨范围、缺题或未审题。组卷失败、超时、UNKNOWN分开；求解器无证明不得宣称不可行或最优。AI预览不能代本人开始、作答、交卷。
普通专项PREVIEW→ACTIVE↔PAUSED→COMPLETED/ABANDONED；撤权BLOCKED。单题UNSEEN→DRAFT→SUBMITTED→FEEDBACK；草稿CAS、提交稳定键+规范化hash，同键同载荷原回执，异载荷拒绝；原答冻结后再做反馈。L1–L4请求级别与实际H0–H3分离。无答案自学只在本人显式选取时开放，不自动评分或计掌握度；题面不完整禁止正式训练。独立锁全域拒泄露。普通功能免费，主动AI沿D14授权、报价、真实计量，Owner个人扣0。
## 3. 套卷蓝图及分值参考判据
P03原合成A：DS/CO/OS/CN各2题×5分，再1综合题10分，9题50分；综合题不因多映射变成多题。CN只有1道合格题时原硬配额不满足，不能标原蓝图达标。原合成B：必答4×5，选做3选2×10，有效满分40，不是50；超选处理必须有冻结年度规则，否则阻正式模考。以上为原设计判据，不宣称实际求解器已通过。
## 4. 关键验收与开放门
按原P01/P03 ID追踪：AI生成/转载误标真题拒绝；缺原卷题图/选项/评分规则不能标完整模考；无答案自学无自动评分；跨科映射唯一且408汇总去重；种子与材料组恢复一致；不足硬配额显示真实差异、禁止自动扩范围；确认前源撤回或版本修改拒旧预览；旧版本保持原答；客户端独立载荷、缓存、读屏、搜索及反馈无答案泄露。需保存真实请求、源资格与权利、预览hash/版本、实际数据库快照、回执及响应；全部NOT_RUN。R2/S5物理Schema、完整OpenAPI、源撤回传播、全局锁图和真实内容资格仍开放。下一P10-03共享考试锁、写租约、计时及提交原子性。
