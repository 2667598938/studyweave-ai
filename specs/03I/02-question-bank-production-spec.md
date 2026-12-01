# 题库与学习资源生产详细设计
## 1. 必须独立的资源类型
EXAM_PAPER_VERIFIED（已核历史真题）；EXAM_RECONSTRUCTED（回忆/重建）；SCHOOL_SAMPLE（院校样题）；TEXTBOOK_EXERCISE（教材习题）；COURSE_ASSIGNMENT（课程作业）；ORIGINAL_PRACTICE（原创练习）；AI_DRAFT（模型草稿）；MOCK_EXAM（模拟卷）；PRIVATE_UPLOAD（本人资料）；EVAL_HOLDOUT（独立盲测，隔离）。身份由可追溯来源决定而非题目长相，原创改编不能标真题；练习/真题/独立盲测物理或逻辑受控范围独立，EVAL_HOLDOUT禁止作为RAG/模型训练/提示样例。
## 2. 原件及逐题数据
ResourceRef: source_id, exact URL/path, publisher/author, version, published_at, discovered_at, license/approved_uses, access_policy, source_hash。
Paper: paper_id, exam_year, exam_date, subject_code, school_code?, program_scope?, paper_variant, source_ref, completeness, authenticity_review_state。
QuestionFamily: family_id, canonical_question_id, shared_passage_or_template, duplicate_cluster, appearance_refs, split_role。
QuestionVersion: question_id, revision, paper_id?/number?, group_id?, prompt, options, image/table/formula refs, source_locator, expected_answer_type, primary/secondary topic, scope_version, prerequisite_ids, task_intent, difficulty_estimate, quality_status, valid_from/until。原题不得被AI静默修改，勘误另建版本；题组共享语篇、题图及材料保留结构。
SolutionVersion: answer, answer_source_kind OFFICIAL/INSTRUCTOR/PLATFORM_REVIEWED/UNKNOWN, accepted_alternatives, stepwise_derivation, required_conditions, scoring_rubric, distractor_explanations, common_errors, evidence_refs, validation_method/version, independent_reviewer, state。不同答案来源可并存，争议不凭多数或模型同意裁决；无官方解析不写官方。
LearningResource: objective, topic_id, scope_version, source_ref, language, duration?, kind VIDEO/TEXT/ANIMATION/EXPERIMENT/NOTE/VOCABULARY, section locator, prerequisite, reading/interaction steps, accessibility, reviewed_status。外部资源入口与平台原创讲解分别显示。
## 3. 生产工序及拒收
发现→精确来源及权限核验→导入隔离区→OCR/版面解析→切题及题组关联→人工对原件→去重及题族→考纲与知识点映射→答案独立求解→证据与解析评审→原创变式生成及独立验算→审核/发布→纠错/撤回。
数学/控制保留原式、负号、上下标、定义域、单位、图轴及反馈符号；408保留伪代码、图结构、选项、字长、时序；英语保留段落顺序及否定转折词；政治保留原文时效。OCR置信度只是风险线索，无法确认处不得让AI猜测补字。答案缺失允许作为未发布草稿，不进入自动评分；题面不完整、来源未核、选项重复、答案冲突、知识点未知及权利不明各有阻断状态。通过结构核验不等于学科正确。
原创参数化题目：定义可行域与约束、生成候选参数、独立求解、判定解集完整及唯一性（题型要求时）、对边界/退化/干扰项复核；同一模板的不同参数归同题族。开放题不强制唯一字符串；用户作答单独保存。参考03H 06能力边界，确定性工具只在已声明任务域内验算；AI草稿永不自行发布。禁止将简单换数字的题伪称全新原创体系。
## 4. 教学完整性而不是题量
按正式考纲原子要求建立资源覆盖矩阵：每条分别统计权威依据、教学解释、例题、基础练习、综合练习、独立测验、延迟复测、交互实验（不适用须理由）。建议初期每个优先考点先建立1份审核知识讲解、1道讲解例题、2–4道独立练习和1道迁移/延迟题，实际数量按知识粒度调整，不是已完成指标，也不是正式考试题量。难度先为专家候选；取得实际匿名作答数据后再校准，不以AI估计当真实难度。
题库去重分三层：相同试卷题号/原件身份，文本/结构近重复，语义和解题模板题族；保留同一道题在多个年份/科目的出现信息，不跨来源合并权利。不同定义域/符号/题设约束不能误去重。年度套卷按原题顺序，章节练习按知识点；真题模考不得在同场展示答案，先前做过的题要提示曝光影响。
## 5. 示例（作者构造，不是真题）
知识点：408二叉树中序遍历。检索官方考纲范围及MOOC相关章节→定位教材中“左、根、右”定义→原创A根B左C右题→独立答案B,A,C→交互动画逐步展示→学员先预测后验证→变式不完整树/不同子树结构→延迟独立回忆。错误答案A,B,C标为混淆前序；没有必要为追求题量编造考试年份。原始学习资料、作者原创题、练习作答与盲测题四个身份分别保存。
## 6. 验收门（研究预期，未运行）
真题验收：年份、科目/院校代码、题号、原件定位、完整性、真实性、答案身份、用途状态齐全；否则明确降级。教学验收：逐条条件及证据、独立求解、评分规则、适用考纲、题目与目标一致。安全验收：盲测不出现在用户端和索引、独立考试不泄题、私人资料不公开、撤回及时阻断。数量口径：发现/已审核/已发布分别报告，未核正式考纲分母时覆盖率null。