# 03H 数据字典、阶段验收及交接
逻辑设计，不创建业务表或程序。引用02/05/06/07。
|记录|核心字段与不变量|
|---|---|
|SourceRegistry|source_id, upstream_version, hash, license_ref, allowed_uses, reviewer, review_at, status；按用途授权|
|CorpusSnapshot|snapshot_id, source_manifest_hash, authority_policy, parser/profile, index_generation, scope, created_at；不得混入未审源|
|QuestionFamily|family_id, source_lineage, template_id, similarity_cluster, subject_mappings, split；同组件一切分|
|Task|query_id, family_id, question_version, prompt_ref, subject, intent, as_of, task_policy, context_scope, rubric_id, provenance, review_state；明确闭卷/开卷/推理|
|Obligation|task_id, obligation_id, claim_type, required_conditions, accepted_expression, verifier_requirements, evidence_group_ids；组内AND/组间OR；任务内全义务AND|
|Qrel|task_id, source_revision/chunk_id, grade0..3, relation SUPPORT/CONTRADICT/UNCERTAIN, valid_scope, locator, reviewer；相关度与支持方向分开|
|Annotation|unit_id, rubric_version, reviewer_pseudonym, blind_label, rationale, timestamp；双标独立、不可覆盖|
|Adjudication|unit_id, original_annotation_ids, final_label, rationale, adjudicator, version；未决不作正式金标|
|EvalRun|run_id, frozen_manifest, model_fingerprints, split_hash, config, seed/repetition, actual_budget, status；不可就地修改历史|
|StageTrace|run_id, query_id, repetition, stage, input/output_ref+hash, status, missing_obligations, elapsed, actual_tokens/cost；最小日志|
|Judgment|run/task/attempt, draft_label, claim_verdicts, evidence_verdicts, actual_delivery, severity, cause_status, review_version；任务与草稿分层|
|EvalReport|run_set, metric_definition_version, numerator/denominator, intervals, slice, exclusions_with_reasons, publication_eligibility；无分母=N/A|
正式盲测题面、gold、可逆敏感引用均不上传公开仓库。公开设计和研究摘要可保留；评审身份与学生资料按最小权限。
## 研究验收
R1 已形成来源候选清单；数据未下载、逐条权利未确认。R2 已形成训练/检索污染防线；尚未运行近重复检查。R3 已形成学科验证矩阵；未实现或评估验证器。R4 已形成预算及功效设计；没有采购报价、真实耗时或标注人员。R5 逻辑记录设计已形成；正式接口、存储、统一视觉设计仍开放。R6 独立金标、实际运行与教育效果尚未开展。不能写“评测完成”。
下一研究输入：在不提前开发的前提下，细化评测工作台交互原型、人工标注裁决操作、模型/索引候选决策表及七科题族覆盖清单。03I可开始目录核验，但不得以候选概念数作为教学内容覆盖率。
