# 数据库物理设计与迁移

## 统一约束
MySQL 8候选DDL在 contracts/core_schema.sql 和 ai_schema.sql，分别应用于空的 yanshi_core 与 yanshi_ai 开发库。禁止 Python 写 Java 库，禁止跨库外键。ULID 由服务端生成，字符串采用二进制比较；日期保存 UTC，客户端以用户时区显示，按当地日界切分跨午夜专注片段。所有 JSON 字段须在服务层执行版本化结构校验，禁止用 JSON 替代可检索的核心关系。计数与费用使用整数，成本小数仅用于内部核算。更新采用 version CAS，写失败返回409和当前版本，不默默覆盖。软删除仅适用于仍需同步的对象，隐私删除另有保留与擦除策略。

## 物理字段与所有权
下表逐列对应DDL；`?`代表可空。通用 id / created_at / updated_at 不再重复列出。业务状态枚举由服务层及测试约束；DDL没有覆盖全部跨行条件。

|表|写入域|字段（类型见DDL）|约束索引|
|---|---|---|---|
|`users`|core/identity|email:v255?, password_hash:v255?, status:v24, locale:v16, timezone:v64, version:n|UNIQUE KEY uq_email (email)|
|`roles`|core/identity|code:v48, label:v100|UNIQUE KEY uq_code (code)|
|`user_roles`|core/identity|user_id:id, role_id:id|UNIQUE KEY uq_user_role (user_id,role_id); FOREIGN KEY (user_id) REFERENCES users(id); FOREIGN KEY (role_id) REFERENCES roles(id)|
|`auth_sessions`|core/identity|user_id:id, refresh_hash:hash, family_id:id, expires_at:dt, revoked_at:dt?, replaced_by:id?|UNIQUE KEY uq_refresh (refresh_hash); KEY ix_session_user (user_id,expires_at); FOREIGN KEY (user_id) REFERENCES users(id)|
|`consents`|core/identity|user_id:id, scope:v80, policy_version:v32, granted:b, effective_at:dt|KEY ix_consent (user_id,scope,effective_at,id); FOREIGN KEY (user_id) REFERENCES users(id)|
|`learner_profiles`|core/identity|user_id:id, exam_year:i, target_school:v200?, target_major:v200?, preferences:j, version:n|UNIQUE KEY uq_profile (user_id); FOREIGN KEY (user_id) REFERENCES users(id)|
|`profile_subjects`|core/identity|profile_id:id, subject_code:v32, target_score:i?, baseline_score:i?|UNIQUE KEY uq_profile_subject (profile_id,subject_code); FOREIGN KEY (profile_id) REFERENCES learner_profiles(id)|
|`subjects`|core/knowledge|code:v32, title:v100, discipline:v32|UNIQUE KEY uq_subject (code)|
|`source_registry`|core/knowledge|uri:v1000, sha256:hash, license_code:v64, rights_status:v24, retrieved_at:dt, metadata:j|KEY ix_source_sha (sha256); KEY ix_source_rights (rights_status)|
|`knowledge_points`|core/knowledge|stable_code:v120, discipline:v32, status:v24, current_version_id:id?|UNIQUE KEY uq_knowledge_code (stable_code)|
|`knowledge_versions`|core/knowledge|knowledge_id:id, revision:i, title:v255, blocks:j, review_status:v24, content_hash:hash, created_by:id, published_at:dt?|UNIQUE KEY uq_knowledge_rev (knowledge_id,revision); FOREIGN KEY (knowledge_id) REFERENCES knowledge_points(id); FOREIGN KEY (created_by) REFERENCES users(id)|
|`knowledge_sources`|core/knowledge|knowledge_version_id:id, source_id:id, locator:v255, claim_key:v100|UNIQUE KEY uq_claim_source (knowledge_version_id,source_id,claim_key,locator); FOREIGN KEY (knowledge_version_id) REFERENCES knowledge_versions(id); FOREIGN KEY (source_id) REFERENCES source_registry(id)|
|`syllabus_mappings`|core/knowledge|subject_id:id, exam_year:i, institution_code:v64, exam_code:v32, knowledge_id:id, scope_status:v24, source_id:id|UNIQUE KEY uq_mapping (subject_id,exam_year,institution_code,exam_code,knowledge_id); FOREIGN KEY (subject_id) REFERENCES subjects(id); FOREIGN KEY (knowledge_id) REFERENCES knowledge_points(id); FOREIGN KEY (source_id) REFERENCES source_registry(id)|
|`knowledge_edges`|core/knowledge|from_id:id, to_id:id, edge_type:v32, source_id:id|UNIQUE KEY uq_edge (from_id,to_id,edge_type); FOREIGN KEY (from_id) REFERENCES knowledge_points(id); FOREIGN KEY (to_id) REFERENCES knowledge_points(id); FOREIGN KEY (source_id) REFERENCES source_registry(id)|
|`review_records`|core/knowledge|resource_type:v32, resource_id:id, reviewer_id:id, verdict:v24, evidence:j, resource_hash:hash|KEY ix_review (resource_type,resource_id,resource_hash); FOREIGN KEY (reviewer_id) REFERENCES users(id)|
|`scene_versions`|core/knowledge|component_key:v100, revision:i, knowledge_version_id:id, scene:j, status:v24, checksum:hash|UNIQUE KEY uq_scene (component_key,knowledge_version_id,revision); FOREIGN KEY (knowledge_version_id) REFERENCES knowledge_versions(id)|
|`plans`|core/learning|user_id:id, title:v255, version:n, status:v24, timezone:v64, constraints_json:j|KEY ix_plan_user (user_id,status); FOREIGN KEY (user_id) REFERENCES users(id)|
|`plan_tasks`|core/learning|plan_id:id, user_id:id, knowledge_id:id?, title:v255, due_at:dt?, duration_sec:i, status:v24, version:n|KEY ix_tasks_day (user_id,due_at,status); FOREIGN KEY (plan_id) REFERENCES plans(id); FOREIGN KEY (knowledge_id) REFERENCES knowledge_points(id); FOREIGN KEY (user_id) REFERENCES users(id)|
|`plan_previews`|core/learning|user_id:id, plan_id:id, base_version:n, patch:j, args_hash:hash, expires_at:dt, status:v24|FOREIGN KEY (plan_id) REFERENCES plans(id); FOREIGN KEY (user_id) REFERENCES users(id)|
|`focus_sessions`|core/learning|user_id:id, task_id:id?, started_at:dt, ended_at:dt?, active_seconds:i, state:v24, version:n|KEY ix_focus_user (user_id,started_at); FOREIGN KEY (user_id) REFERENCES users(id); FOREIGN KEY (task_id) REFERENCES plan_tasks(id)|
|`focus_segments`|core/learning|session_id:id, started_at:dt, ended_at:dt?|KEY ix_segment (session_id,started_at); FOREIGN KEY (session_id) REFERENCES focus_sessions(id)|
|`learning_sessions`|core/learning|user_id:id, knowledge_version_id:id, mode:v24, stage:v32, state:v24, version:n, progress_json:j|KEY ix_learn_user (user_id,state); FOREIGN KEY (user_id) REFERENCES users(id); FOREIGN KEY (knowledge_version_id) REFERENCES knowledge_versions(id)|
|`questions`|core/learning|knowledge_id:id, kind:v24, status:v24, current_version_id:id?|FOREIGN KEY (knowledge_id) REFERENCES knowledge_points(id)|
|`question_versions`|core/learning|question_id:id, revision:i, stem:j, answer_key:j, rubric:j, status:v24, source_id:id?|UNIQUE KEY uq_question_rev (question_id,revision); FOREIGN KEY (question_id) REFERENCES questions(id); FOREIGN KEY (source_id) REFERENCES source_registry(id)|
|`exam_runs`|core/learning|user_id:id, mode:v24, state:v24, started_at:dt, deadline_at:dt?, submitted_at:dt?, version:n|KEY ix_exam_user (user_id,state); FOREIGN KEY (user_id) REFERENCES users(id)|
|`exam_items`|core/learning|exam_id:id, question_version_id:id, ordinal:i, points:i|UNIQUE KEY uq_exam_order (exam_id,ordinal); FOREIGN KEY (exam_id) REFERENCES exam_runs(id); FOREIGN KEY (question_version_id) REFERENCES question_versions(id)|
|`learning_attempts`|core/learning|user_id:id, question_version_id:id, exam_item_id:id?, session_id:id?, client_attempt_id:id, answer:j, assistance:v24, evidence_kind:v24, grading_status:v24, correct:b?, score:dec?, submitted_at:dt|UNIQUE KEY uq_attempt (user_id,client_attempt_id); KEY ix_attempt_user (user_id,submitted_at); FOREIGN KEY (user_id) REFERENCES users(id); FOREIGN KEY (question_version_id) REFERENCES question_versions(id); FOREIGN KEY (exam_item_id) REFERENCES exam_items(id); FOREIGN KEY (session_id) REFERENCES learning_sessions(id)|
|`mastery_states`|core/learning|user_id:id, knowledge_id:id, model_version:v40, evidence_cutoff:dt, evidence_count:i, probability:dec?, version:n|UNIQUE KEY uq_mastery (user_id,knowledge_id,model_version); FOREIGN KEY (user_id) REFERENCES users(id); FOREIGN KEY (knowledge_id) REFERENCES knowledge_points(id)|
|`review_cards`|core/learning|user_id:id, knowledge_id:id?, payload:j, due_at:dt, scheduler_version:v40, scheduler_state:j, version:n|KEY ix_due (user_id,due_at); FOREIGN KEY (user_id) REFERENCES users(id); FOREIGN KEY (knowledge_id) REFERENCES knowledge_points(id)|
|`review_events`|core/learning|user_id:id, card_id:id, client_event_id:id, rating:i, reviewed_at:dt, scheduler_version:v40|UNIQUE KEY uq_review_event (user_id,client_event_id); FOREIGN KEY (card_id) REFERENCES review_cards(id); FOREIGN KEY (user_id) REFERENCES users(id)|
|`mistakes`|core/learning|user_id:id, attempt_id:id, cause:v48?, user_confirmed:b, status:v24, version:n|UNIQUE KEY uq_mistake (user_id,attempt_id); FOREIGN KEY (user_id) REFERENCES users(id); FOREIGN KEY (attempt_id) REFERENCES learning_attempts(id)|
|`notes`|core/personal|user_id:id, title:v255, blocks:j, version:n, deleted_at:dt?|KEY ix_note (user_id,updated_at); FOREIGN KEY (user_id) REFERENCES users(id)|
|`note_versions`|core/personal|note_id:id, revision:n, blocks:j, editor_id:id|UNIQUE KEY uq_note_rev (note_id,revision); FOREIGN KEY (note_id) REFERENCES notes(id); FOREIGN KEY (editor_id) REFERENCES users(id)|
|`documents`|core/personal|user_id:id, name:v255, object_key:v512, sha256:hash, media_type:v120, byte_size:n, status:v24, version:n, deleted_at:dt?|KEY ix_doc (user_id,status); FOREIGN KEY (user_id) REFERENCES users(id)|
|`resource_shares`|core/personal|owner_id:id, grantee_id:id, resource_type:v32, resource_id:id, permission:v24, revoked_at:dt?|UNIQUE KEY uq_share (owner_id,grantee_id,resource_type,resource_id); FOREIGN KEY (owner_id) REFERENCES users(id); FOREIGN KEY (grantee_id) REFERENCES users(id)|
|`sync_ops`|core/personal|user_id:id, client_op_id:id, resource_type:v32, resource_id:id, request_hash:hash, result:j|UNIQUE KEY uq_sync (user_id,client_op_id); FOREIGN KEY (user_id) REFERENCES users(id)|
|`sync_heads`|core/personal|user_id:id, sequence_no:n|UNIQUE KEY uq_sync_head (user_id); FOREIGN KEY (user_id) REFERENCES users(id)|
|`sync_changes`|core/personal|user_id:id, sequence_no:n, resource_type:v32, resource_id:id, resource_version:n, tombstone:b, payload:j|UNIQUE KEY uq_sync_seq (user_id,sequence_no); FOREIGN KEY (user_id) REFERENCES users(id)|
|`groups`|core/community|owner_id:id, title:v120, visibility:v24, state:v24|FOREIGN KEY (owner_id) REFERENCES users(id)|
|`group_members`|core/community|group_id:id, user_id:id, role:v24, state:v24|UNIQUE KEY uq_group_member (group_id,user_id); FOREIGN KEY (group_id) REFERENCES `groups`(id); FOREIGN KEY (user_id) REFERENCES users(id)|
|`posts`|core/community|group_id:id, author_id:id, body:t, state:v24, version:n|KEY ix_group_post (group_id,created_at); FOREIGN KEY (group_id) REFERENCES `groups`(id); FOREIGN KEY (author_id) REFERENCES users(id)|
|`reports`|core/community|reporter_id:id, resource_type:v32, resource_id:id, reason:v255, status:v24|KEY ix_report_queue (status,created_at); FOREIGN KEY (reporter_id) REFERENCES users(id)|
|`assignments`|core/community|group_id:id, teacher_id:id, title:v255, question_ids:j, due_at:dt?, status:v24|FOREIGN KEY (group_id) REFERENCES `groups`(id); FOREIGN KEY (teacher_id) REFERENCES users(id)|
|`institutions`|core/admissions|code:v64, title:v255|UNIQUE KEY uq_school (code)|
|`admission_snapshots`|core/admissions|institution_id:id, exam_year:i, program_code:v64, source_id:id, content_hash:hash, facts:j, published_at:dt?|KEY ix_school_year (institution_id,exam_year,program_code); FOREIGN KEY (institution_id) REFERENCES institutions(id); FOREIGN KEY (source_id) REFERENCES source_registry(id)|
|`admission_watches`|core/admissions|user_id:id, institution_id:id, program_code:v64, exam_year:i, state:v24|UNIQUE KEY uq_watch (user_id,institution_id,program_code,exam_year); FOREIGN KEY (user_id) REFERENCES users(id); FOREIGN KEY (institution_id) REFERENCES institutions(id)|
|`products`|core/commerce|sku:v64, kind:v24, title:v120, state:v24|UNIQUE KEY uq_sku (sku)|
|`product_versions`|core/commerce|product_id:id, revision:i, amount_minor:n, currency:v3, grant_yc:n, period_days:i?, terms:j, state:v24|UNIQUE KEY uq_product_rev (product_id,revision); FOREIGN KEY (product_id) REFERENCES products(id)|
|`orders`|core/commerce|user_id:id, product_version_id:id, client_key:v100, amount_minor:n, currency:v3, state:v24, expires_at:dt|UNIQUE KEY uq_order_key (user_id,client_key); KEY ix_order_state (state,expires_at); FOREIGN KEY (user_id) REFERENCES users(id); FOREIGN KEY (product_version_id) REFERENCES product_versions(id)|
|`payments`|core/commerce|order_id:id, provider:v32, provider_trade_id:v128?, amount_minor:n, state:v24, paid_at:dt?|UNIQUE KEY uq_trade (provider,provider_trade_id); KEY ix_payment_order (order_id); FOREIGN KEY (order_id) REFERENCES orders(id)|
|`payment_events`|core/commerce|provider:v32, provider_event_id:v128, payload_hash:hash, payment_id:id?, status:v24|UNIQUE KEY uq_payment_event (provider,provider_event_id); FOREIGN KEY (payment_id) REFERENCES payments(id)|
|`refunds`|core/commerce|order_id:id, request_key:v100, provider_refund_id:v128?, amount_minor:n, state:v24, reason:v255|UNIQUE KEY uq_refund (order_id,request_key); UNIQUE KEY uq_provider_refund (provider_refund_id); FOREIGN KEY (order_id) REFERENCES orders(id)|
|`memberships`|core/commerce|user_id:id, order_id:id, starts_at:dt, ends_at:dt, state:v24|UNIQUE KEY uq_membership_order (order_id); KEY ix_membership_user (user_id,ends_at); FOREIGN KEY (user_id) REFERENCES users(id); FOREIGN KEY (order_id) REFERENCES orders(id)|
|`model_catalog`|core/commerce|model_key:v100, provider:v40, capabilities:j, state:v24|UNIQUE KEY uq_model (model_key)|
|`model_price_versions`|core/commerce|model_id:id, revision:i, rate_json:j, effective_at:dt, state:v24|UNIQUE KEY uq_model_price (model_id,revision); FOREIGN KEY (model_id) REFERENCES model_catalog(id)|
|`quota_grants`|core/commerce|user_id:id, grant_key:v128, issued:n, available:n, reserved:n, consumed:n, expired:n, revoked:n, expires_at:dt?, grant_type:v24|UNIQUE KEY uq_grant (grant_key); KEY ix_grant_spend (user_id,expires_at,id); FOREIGN KEY (user_id) REFERENCES users(id); CHECK (issued=available+reserved+consumed+expired+revoked)|
|`task_budgets`|core/commerce|user_id:id, task_key:id, max_yc:n, allocated_yc:n, settled_yc:n, state:v24|UNIQUE KEY uq_task_budget (task_key); FOREIGN KEY (user_id) REFERENCES users(id); CHECK (allocated_yc+settled_yc<=max_yc)|
|`quota_reservations`|core/commerce|user_id:id, request_id:id, budget_id:id?, price_version_id:id, max_yc:n, actual_yc:n?, state:v24, request_hash:hash|UNIQUE KEY uq_reserve (request_id); FOREIGN KEY (user_id) REFERENCES users(id); FOREIGN KEY (budget_id) REFERENCES task_budgets(id); FOREIGN KEY (price_version_id) REFERENCES model_price_versions(id); CHECK (actual_yc IS NULL OR actual_yc<=max_yc)|
|`quota_allocations`|core/commerce|reservation_id:id, grant_id:id, reserved_yc:n, consumed_yc:n, released_yc:n|UNIQUE KEY uq_alloc (reservation_id,grant_id); FOREIGN KEY (reservation_id) REFERENCES quota_reservations(id); FOREIGN KEY (grant_id) REFERENCES quota_grants(id); CHECK (consumed_yc+released_yc<=reserved_yc)|
|`quota_ledger`|core/commerce|user_id:id, grant_id:id, reservation_id:id?, idempotency_key:v160, kind:v24, delta_available:s, delta_reserved:s, delta_consumed:s, delta_expired:s, delta_revoked:s, delta_issued:s|UNIQUE KEY uq_ledger (idempotency_key); KEY ix_ledger_user (user_id,created_at); FOREIGN KEY (user_id) REFERENCES users(id); FOREIGN KEY (grant_id) REFERENCES quota_grants(id); FOREIGN KEY (reservation_id) REFERENCES quota_reservations(id); CHECK (delta_issued=delta_available+delta_reserved+delta_consumed+delta_expired+delta_revoked)|
|`reconciliation_cases`|core/commerce|kind:v32, external_ref:v128, local_ref:id?, difference:j, state:v24, resolved_by:id?|KEY ix_recon (state,created_at); FOREIGN KEY (resolved_by) REFERENCES users(id)|
|`approvals`|core/platform|user_id:id, run_id:id, nonce_hash:hash, action:v100, args_hash:hash, object_version:n, expires_at:dt, state:v24|UNIQUE KEY uq_nonce (nonce_hash); FOREIGN KEY (user_id) REFERENCES users(id)|
|`notifications`|core/platform|user_id:id, dedup_key:v128, kind:v32, payload:j, read_at:dt?|UNIQUE KEY uq_notification (user_id,dedup_key); FOREIGN KEY (user_id) REFERENCES users(id)|
|`quality_incidents`|core/platform|resource_type:v32, resource_id:id, version_ref:v100, severity:v24, state:v24, impact:j|KEY ix_incident (state,severity)|
|`audit_logs`|core/platform|actor_id:id?, action:v100, object_type:v32, object_id:id?, request_id:id, outcome:v24, detail:j|KEY ix_audit (object_type,object_id,created_at); KEY ix_audit_req (request_id)|
|`outbox`|core/platform|event_key:id, event_type:v100, aggregate_id:id, aggregate_version:n, payload:j, state:v24, lease_until:dt?, attempts:i|UNIQUE KEY uq_event (event_key); KEY ix_outbox (state,lease_until,created_at)|
|`inbox`|core/platform|consumer:v64, event_key:id, processed_at:dt|UNIQUE KEY uq_inbox (consumer,event_key)|
|`idempotency_records`|core/platform|user_id:id, scope:v80, client_key:v128, request_hash:hash, response:j?, state:v24, expires_at:dt|UNIQUE KEY uq_idem (user_id,scope,client_key); KEY ix_idem_expiry (expires_at)|
|`conversations`|ai/ai|user_id:id, title:v255, state:v24, version:n|KEY ix_conversation (user_id,updated_at)|
|`messages`|ai/ai|conversation_id:id, user_id:id, ordinal:n, role:v24, content:j, state:v24|UNIQUE KEY uq_msg_ord (conversation_id,ordinal); FOREIGN KEY (conversation_id) REFERENCES conversations(id)|
|`agent_runs`|ai/ai|user_id:id, conversation_id:id?, request_id:id, mode:v24, selected_model:v100?, budget_id:id?, state:v24, deadline_at:dt, context_snapshot:j|UNIQUE KEY uq_run_request (request_id); KEY ix_run_user (user_id,state); FOREIGN KEY (conversation_id) REFERENCES conversations(id)|
|`agent_steps`|ai/ai|run_id:id, step_key:v100, state:v24, args_hash:hash, lease_until:dt?, fence:n, result:j?, attempts:i|UNIQUE KEY uq_step (run_id,step_key); KEY ix_step_lease (state,lease_until); FOREIGN KEY (run_id) REFERENCES agent_runs(id)|
|`run_events`|ai/ai|run_id:id, seq:n, event_type:v48, payload:j|UNIQUE KEY uq_run_event (run_id,seq); FOREIGN KEY (run_id) REFERENCES agent_runs(id)|
|`model_calls`|ai/ai|run_id:id, request_id:id, reservation_id:id?, provider_request_id:v160?, provider:v40, model_key:v100, price_version_id:id?, state:v24, raw_usage:j?, cost_minor:dec?|UNIQUE KEY uq_call_request (request_id); KEY ix_call_unknown (state,updated_at); FOREIGN KEY (run_id) REFERENCES agent_runs(id)|
|`memory_items`|ai/ai|user_id:id, kind:v24, payload:j, provenance:j, confirmed:b, consent_scope:v80, deleted_at:dt?, version:n|KEY ix_memory_user (user_id,kind,deleted_at)|
|`retrieval_chunks`|ai/ai|owner_id:id?, source_version_ref:v160, chunk_no:i, content:t, checksum:hash, visibility:v24, index_state:v24|UNIQUE KEY uq_chunk (source_version_ref,chunk_no); KEY ix_chunk_owner (owner_id,visibility)|
|`verification_records`|ai/ai|run_id:id, claim_key:v100, verifier:v80, verifier_version:v40, verdict:v24, scope:j, evidence:j|KEY ix_verify (run_id,claim_key); FOREIGN KEY (run_id) REFERENCES agent_runs(id)|
|`tool_runs`|ai/ai|run_id:id, step_id:id, tool_key:v100, args_hash:hash, state:v24, receipt:j?|UNIQUE KEY uq_tool_step (step_id); FOREIGN KEY (run_id) REFERENCES agent_runs(id); FOREIGN KEY (step_id) REFERENCES agent_steps(id)|
|`route_decisions`|ai/ai|run_id:id, router_version:v40, intent:v100, route:v24, decision_reason:v100, external_allowed:b, evidence:j|KEY ix_route_run (run_id); FOREIGN KEY (run_id) REFERENCES agent_runs(id)|
|`eval_runs`|ai/ai|dataset_version:v100, config:j, state:v24, artifact_uri:v512?, metrics:j?|KEY ix_eval_state (state,created_at)|
|`eval_results`|ai/ai|eval_run_id:id, sample_key:v128, result:j, verdict:v24|UNIQUE KEY uq_eval_sample (eval_run_id,sample_key); FOREIGN KEY (eval_run_id) REFERENCES eval_runs(id)|
|`ai_inbox`|ai/ai|consumer:v64, event_key:id, processed_at:dt|UNIQUE KEY uq_ai_inbox (consumer,event_key)|

## 事务与隔离
专注：锁会话；仅 RUNNING 可暂停，关闭当前片段并累计有效秒数；仅 PAUSED 可继续并插入片段。重复 idempotency key 返回原回执。跨日统计按片段交集计算，不能直接按 started_at 汇总。每用户是否允许多设备同时计时由产品决定；默认只允许一个活动会话，通过锁 users 行串行建立。课程：锁 learning_sessions，按状态与版本验证步骤，提交首次独立作答、证据事件和 outbox 同一事务，异步 BKT/FSRS 消费者按事件去重并记录版本。题目答案不下发给独立测验客户端；评分服务读取已固定 question_version。

同步：锁 sync_heads 行，分配单用户递增序号，变更记录与资源同事务写入；客户端持久化 outbox 与游标，pull 只读 `sequence_no>cursor`，按序分页。避免使用全局 auto_increment 当作提交顺序。删除用 tombstone，过期游标返回 RESET_REQUIRED，重新全量快照并保留未提交草稿。冲突记录双方版本。索引使用 EXPLAIN ANALYZE 在真实规模验证，不以DDL宣称性能。

账本：先锁 task_budgets，再按 (expires_at IS NULL, expires_at,id) 固定顺序锁可用 grant 行，写 reservation、allocations、ledger、outbox。父预算 allocated+settled<=max，父预算仅逻辑限制，不重复占用 grant。结算核对 provider 用量与固定 price_version，actual<=max，更新批次与分配；已到期释放转 expired。未知调用不自动释放；重复 key 检查 payload hash，不一致409。所有资金变更追加流水；重建余额时累加 delta 并与 grant 对照。支付回调锁订单，验签后校验金额、币种、商户、订单，唯一 grant_key `order:<id>` 防重复发放；退款锁订单与退款累计金额，补偿流水不删除历史。

## 迁移实施
P00 导出旧 SQLite/MySQL schema、记录行数/空值/重复键/孤儿外键，建立旧ID到ULID映射。测试库进行全量迁移→增量追赶→只读对比→小流量切换→验证；迁移保留原记录及版本，旧 BYOK 凭据禁止迁入并在审批后撤销/清理。兼容期旧库只读或单一权威写入，不双写。回滚需预先确定写入切换点与反向同步/冻结方案；不可逆变更使用 expand-contract。Flyway 管 core，Alembic 管 ai，CI 校验迁移版本与 checksum。生产执行须审批和恢复演练。
