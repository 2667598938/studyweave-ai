# API与事件契约

以下是候选OpenAPI的可读索引。路径统一前缀 `/api/v1`，内部服务不得通过公网暴露；前端禁止直连模型供应商。核心 API 由 Core 认证授权，AI 服务验证签发给其 audience 的短期凭证。cookie 模式补CSRF保护；浏览器访问令牌仅内存，刷新凭证 HttpOnly Secure SameSite 结合部署验证。GET不改变业务状态。写操作携带 Idempotency-Key，绑定用户、操作和请求哈希；不同内容复用键返回409。创建类异步任务只确认已受理，状态另查。

错误统一 `code,message,request_id,details`；客户端按code处理，不解析自然语言。SSE使用 fetch 读取流或短期订阅票据，禁止把长期token放URL；事件seq递增，断线重放，重复seq去重，慢客户端断开后恢复。状态终态只以服务端持久化事件为准。分页cursor不透明、含权限范围与稳定排序。

|页面|方法与路由|请求字段|响应字段|服务与表|授权及业务约束|
|---|---|---|---|---|---|
|U01|GET `/knowledge/public`|q:string?,cursor:string?|items:KnowledgeSummary[],next_cursor:string?|core / knowledge_points,knowledge_versions|public：公开已审核内容；不返回私有来源|
|U02|POST `/auth/register`|email:string,password:string,terms_version:string|user_id:id,verification_required:bool|core / users,consents|public：验证码/频控；不泄露已有账户|
|U02|POST `/auth/login`|email:string,password:string|access_token:string,expires_in:int,user_id:id|core / users,auth_sessions|public：刷新令牌 HttpOnly Secure cookie；错误统一|
|U02|POST `/auth/refresh`|无|access_token:string,expires_in:int|core / auth_sessions|refresh：轮换刷新令牌，重用检测撤销族|
|U02|POST `/auth/logout`|无|revoked:bool|core / auth_sessions|user：撤销当前会话|
|U02|POST `/auth/recovery`|email:string|accepted:bool|core / users|public：统一答复，受限渠道发送短期一次性令牌|
|U02|POST `/auth/recovery/confirm`|token:string,password:string|completed:bool|core / users,auth_sessions|public：凭证一次性；重置后撤销旧会话|
|U03|GET `/profile`|无|profile:Profile|core / learner_profiles,profile_subjects|user：仅本人|
|U03|PUT `/profile`|exam_year:int,target_school:string?,target_major:string?,subjects:string[],timezone:string,base_version:int|profile:Profile|core / learner_profiles,profile_subjects|user：CAS；允许未设置目标|
|U04|GET `/dashboard/today`|date:date?|day:date,active_seconds:int,tasks:Task[],due_count:int,continue_session_id:id?|core / focus_segments,plan_tasks,review_cards,learning_sessions|user：时区取授权档案；汇总本地数据|
|U04|GET `/learning/duration`|from:date,to:date|active_seconds:int,days:DurationDay[]|core / focus_sessions,focus_segments|user：区间限制；跨日按片段|
|U05|GET `/plans`|cursor:string?|items:Plan[],next_cursor:string?|core / plans|user：仅本人|
|U05|POST `/plans`|title:string,timezone:string,constraints:object|plan:Plan|core / plans|user：创建空计划不触发收费模型|
|U05|GET `/plans/{plan_id}/tasks`|无|items:Task[]|core / plans,plan_tasks|user：核验计划归属|
|U05|POST `/plans/preview`|plan_id:id,base_version:int,constraints:object|preview_id:id,base_version:int,feasible:bool,changes:object[],conflicts:string[],expires_at:dateTime|core / plans,plan_previews|user：调用CP-SAT；无解不修改原计划|
|U05|POST `/plans/{plan_id}/commit`|preview_id:id,base_version:int,confirmation_token:string|plan:Plan,applied:bool|core / plans,plan_previews,plan_tasks,approvals,outbox|user：确认绑定参数、版本及期限|
|U06|POST `/focus/sessions`|task_id:id?,started_at:dateTime?|session:Focus|core / focus_sessions,focus_segments|user：单活动会话；服务器时间校验|
|U06|POST `/focus/sessions/{session_id}/transition`|action:string,base_version:int,occurred_at:dateTime?|session:Focus|core / focus_sessions,focus_segments,outbox|user：状态机；不信任客户端时长|
|U07|GET `/subjects`|exam_year:int?,institution_code:string?|items:Subject[]|core / subjects,syllabus_mappings|user：考纲缺失明确unknown|
|U07|GET `/knowledge/search`|q:string,subject_code:string?,cursor:string?|items:KnowledgeSummary[],next_cursor:string?|core / knowledge_points,knowledge_versions|user：ACL先过滤；已发布版本|
|U08|GET `/knowledge/{knowledge_id}`|version_id:id?|knowledge:KnowledgeDetail|core / knowledge_points,knowledge_versions,knowledge_sources|user：未发布/撤回禁止读取|
|U09|GET `/experiments`|subject_code:string?,cursor:string?|items:Scene[],next_cursor:string?|core / scene_versions|user：只返回审核通过且兼容组件|
|U09|POST `/experiments/compute`|component_key:string,scene_version_id:id,parameters:object,seed:int?|result:object,engine_version:string,checksum:string|ai / scene_versions|user：白名单仿真、参数边界、零外部模型|
|U10|GET `/questions`|knowledge_id:id?,difficulty:string?,cursor:string?|items:QuestionPublic[],next_cursor:string?|core / questions,question_versions|user：不返回答案字段|
|U10|POST `/attempts`|question_version_id:id,client_attempt_id:id,answer:object,session_id:id?,exam_item_id:id?|attempt_id:id,grading_status:string,score:number?,correct:bool?|core / learning_attempts,outbox|user：辅助等级由服务端记录；独立测验中不回显正确性|
|U10|GET `/attempts/{attempt_id}/feedback`|无|grading_status:string,feedback:object?|core / learning_attempts,question_versions|user：考试锁解除后才返回解析|
|U11|POST `/exams`|subject_code:string,mode:string,question_version_ids:id[]|exam_id:id,state:string,deadline_at:dateTime?|core / exam_runs,exam_items|user：服务端选题/校验可访问版本；答案隔离|
|U11|GET `/exams/{exam_id}`|无|state:string,items:QuestionPublic[],deadline_at:dateTime?,version:int|core / exam_runs,exam_items|user：返回题目不返回答案；服务端截止时间|
|U11|POST `/exams/{exam_id}/submit`|base_version:int|exam_id:id,state:string,grading_status:string|core / exam_runs,learning_attempts,outbox|user：交卷幂等；关闭考试锁后方可反馈|
|U12|GET `/mistakes`|cause:string?,cursor:string?|items:Mistake[],next_cursor:string?|core / mistakes,learning_attempts|user：未诊断标未知|
|U12|PATCH `/mistakes/{mistake_id}`|cause:string?,status:string,base_version:int|mistake:Mistake|core / mistakes|user：用户纠正，保留来源|
|U13|GET `/notes`|q:string?,cursor:string?|items:Note[],next_cursor:string?|core / notes,resource_shares|user：本人或有效分享权限|
|U13|POST `/notes`|title:string,blocks:object[]|note:Note|core / notes,note_versions,sync_changes|user：块schema；纯文本/白名单渲染|
|U13|PATCH `/notes/{note_id}`|title:string,blocks:object[],base_version:int|note:Note|core / notes,note_versions,sync_changes|user：CAS，冲突保留双方|
|U13|DELETE `/notes/{note_id}`|base_version:int,confirmation_token:string|deleted:bool|core / notes,sync_changes,approvals|user：确认、墓碑、撤销索引|
|U14|POST `/documents/uploads`|name:string,media_type:string,byte_size:int,sha256:string|document_id:id,upload_url:string,expires_at:dateTime|core / documents|user：限制大小/MIME，短期签名URL|
|U14|POST `/documents/{document_id}/complete`|sha256:string|state:string|core / documents,outbox|user：核验对象哈希、隔离扫描后解析|
|U14|GET `/documents`|cursor:string?|items:Document[],next_cursor:string?|core / documents|user：不泄露对象存储内部路径|
|U15|GET `/knowledge/{knowledge_id}/graph`|depth:int?,edge_type:string?|nodes:KnowledgeSummary[],edges:Edge[]|core / knowledge_edges,knowledge_points|user：限制深度和节点数|
|U16|GET `/reviews/due`|limit:int?|items:ReviewCard[]|core / review_cards|user：顺序稳定，含版本|
|U16|POST `/reviews/{card_id}/rate`|client_event_id:id,rating:int,base_version:int,reviewed_at:dateTime|card:ReviewCard|core / review_cards,review_events,outbox|user：FSRS版本锁定、事件去重|
|U17|GET `/learning/report`|from:date,to:date|independent_count:int,assisted_count:int,mastery:Mastery[],duration:DurationDay[]|core / learning_attempts,mastery_states,focus_segments|user：样本不足标未知，不推断录取概率|
|U18|GET `/ai/conversations`|cursor:string?|items:Conversation[],next_cursor:string?|ai / conversations|user：本人会话|
|U18|POST `/ai/runs`|conversation_id:id?,message:string,mode:string,selected_model:string?,max_yc:int?,page_context:PageContext,authorization_id:id?|run_id:id,state:string,route:string,estimated_max_yc:int|ai / agent_runs,route_decisions|user：先本地路由；云端先授权预占|
|U18|GET `/ai/runs/{run_id}/events`|after_seq:int?|events:RunEvent[]|ai / run_events|user：SSE；Last-Event-ID续订，逐事件授权|
|U18|POST `/ai/runs/{run_id}/cancel`|无|state:string|ai / agent_runs,agent_steps|user：停止后续调用，已发生费用结算|
|U18|POST `/ai/runs/{run_id}/authorize`|max_yc:int,price_version_id:id,consent_scope:string,request_hash:string|authorization_id:id,expires_at:dateTime|core / approvals,task_budgets|user：绑定授权对象、价格、有效期|
|U19|GET `/ai/tasks`|cursor:string?|items:RunSummary[],next_cursor:string?|ai / agent_runs|user：本人任务、费用状态|
|U19|POST `/agent/runs/{run_id}/approve`|approval_id:id,args_hash:string,object_version:int,confirmation_token:string|approved:bool|core / approvals|user：一次性；防换参、重放、过期|
|U20|GET `/models`|无|items:Model[]|core / model_catalog,model_price_versions|user：只列获准且可用模型；不回显密钥|
|U21|GET `/products`|kind:string?|items:Product[]|core / products,product_versions|user：价格以服务端版本为准|
|U21|GET `/membership`|无|active:bool,ends_at:dateTime?,entitlements:object|core / memberships|user：权益来自账本/订单|
|U22|POST `/orders`|product_version_id:id|order_id:id,state:string,amount_minor:int,currency:string,expires_at:dateTime|core / orders,payments|user：真实支付默认禁用；价格快照|
|U22|GET `/orders/{order_id}`|无|state:string,payment_state:string,qr_url:string?|core / orders,payments|user：前端轮询，不以客户端回执认定成功|
|U23|GET `/quota/balance`|无|available:int,reserved:int,grants:Grant[]|core / quota_grants|user：过期批次按权威状态处理|
|U23|GET `/quota/ledger`|cursor:string?|items:LedgerItem[],next_cursor:string?|core / quota_ledger,quota_reservations|user：只读，不透露他人流水|
|U23|POST `/refunds`|order_id:id,amount_minor:int,reason:string|refund_id:id,state:string|core / refunds,orders|user：累计退款上限，异步审批|
|U24|GET `/admissions`|q:string?,exam_year:int?,cursor:string?|items:Admission[],next_cursor:string?|core / admission_snapshots,institutions|user：未披露不推断，来源与日期|
|U24|POST `/admissions/watches`|institution_id:id,program_code:string,exam_year:int|watch_id:id,state:string|core / admission_watches|user：提醒授权，去重|
|U25|GET `/retest/checklist`|institution_id:id,exam_year:int|facts:object,source_refs:string[],unknown_fields:string[]|core / admission_snapshots|user：基于官方快照；未知项保留|
|U26|GET `/groups`|cursor:string?|items:Group[],next_cursor:string?|core / groups,group_members|user：成员关系过滤|
|U26|POST `/groups`|title:string,visibility:string|group_id:id|core / groups,group_members|user：默认私密，创建者成员关系同事务|
|U26|POST `/groups/{group_id}/posts`|body:string|post_id:id,state:string|core / posts,group_members|user：成员鉴权、限流、审核|
|U26|POST `/shares`|resource_type:string,resource_id:id,grantee_id:id,permission:string,confirmation_token:string|share_id:id|core / resource_shares,approvals|user：用户确认范围及对象；默认拒绝|
|U26|DELETE `/shares/{share_id}`|无|revoked:bool|core / resource_shares,outbox|user：立即撤权，清理检索授权缓存|
|U27|GET `/privacy/consents`|无|items:Consent[]|core / consents|user：本人授权记录|
|U27|PUT `/privacy/consents`|scope:string,granted:bool,policy_version:string|effective_at:dateTime|core / consents,outbox|user：撤销后禁止后续传输|
|U27|POST `/privacy/requests`|kind:string,confirmation_token:string|request_id:id,state:string|core / audit_logs,outbox|user：导出/删除工作流；删除独立审批及回执|
|U28|GET `/notifications`|cursor:string?|items:Notification[],next_cursor:string?|core / notifications|user：只读本人|
|U28|POST `/notifications/{notification_id}/read`|无|read_at:dateTime|core / notifications|user：幂等标记|
|U29|POST `/multimodal/interpret`|document_id:id,region:object?,modality:string,authorization_id:id?|run_id:id,state:string|ai / agent_runs,model_calls|user：OCR/语音先本地，云端需授权；未确认转写不执行操作|
|U30|POST `/research/runs`|goal:string,source_scope:string[],max_yc:int,authorization_id:id|run_id:id,state:string|ai / agent_runs,agent_steps|user：来源白名单、预算、取消；输出草稿|
|U31|POST `/teacher/assignments`|group_id:id,title:string,question_version_ids:id[],due_at:dateTime?|assignment_id:id,state:string|core / assignments,group_members|teacher：教师/班组授权|
|U31|GET `/teacher/groups/{group_id}/summary`|无|sample_count:int,summary:object?,suppressed:bool|core / group_members,learning_attempts,consents|teacher：明确授权；小样本抑制|
|U32|POST `/learning/sessions`|knowledge_version_id:id,mode:string|session:LearningSession|core / learning_sessions|user：已发布版本、模式校验|
|U32|GET `/learning/sessions/{session_id}`|无|session:LearningSession|core / learning_sessions|user：断点恢复；过滤独立测验答案|
|U32|POST `/learning/sessions/{session_id}/advance`|base_version:int,action:string,interaction:object?|session:LearningSession|core / learning_sessions,outbox|user：服务端阶段机，不能伪造独立证据|
|U33|GET `/ai/runs/{run_id}/verification`|无|records:Verification[]|ai / verification_records|user：范围、版本、状态；不暴露私有推理|
|U33|POST `/quality/reports`|resource_type:string,resource_id:id,version_ref:string,description:string|incident_id:id,state:string|core / quality_incidents|user：保存证据，敏感内容脱敏|
|U34|GET `/scenes/{scene_id}`|无|scene:Scene|core / scene_versions|user：版本校验，参数schema|
|U34|POST `/experiments/records`|scene_version_id:id,seed:int,parameters:object,trace_hash:string|record_id:id,accepted:bool|core / learning_sessions,outbox|user：实验行为不等于掌握证据；本地记录可复现|
|U35|GET `/learning/evidence`|knowledge_id:id?,kind:string?,cursor:string?|items:Evidence[],next_cursor:string?|core / learning_attempts,mastery_states|user：辅助/独立/迁移/延迟区分|
|A01|GET `/admin/overview`|from:date,to:date|metrics:object,as_of:dateTime|core / outbox,orders,quality_incidents|ops：汇总指标不泄漏个人明细|
|A02|POST `/admin/sources`|uri:string,sha256:string,license_code:string,rights_status:string,metadata:object|source_id:id|core / source_registry|editor：未知权利禁止发布|
|A02|POST `/admin/knowledge/versions`|stable_code:string,title:string,blocks:object[],source_ids:id[]|version_id:id,content_hash:string,state:string|core / knowledge_points,knowledge_versions,knowledge_sources|editor：只能草稿；引用定位待核验|
|A02|POST `/admin/knowledge/{knowledge_id}/publish`|version_id:id,content_hash:string,review_id:id|published:bool|core / knowledge_versions,knowledge_points,review_records,outbox|reviewer：独立审核与许可校验；原子发布指针|
|A03|POST `/admin/questions/versions`|knowledge_id:id,stem:object,answer_key:object,rubric:object,source_id:id?|question_version_id:id,state:string|core / questions,question_versions|editor：候选题生成需审核|
|A03|POST `/admin/questions/{question_id}/publish`|version_id:id,review_id:id|published:bool|core / questions,question_versions,review_records|reviewer：题目验证通过且授权|
|A04|PUT `/admin/models/{model_id}`|capabilities:object,state:string,credential_ref:string?|model_id:id,state:string|core / model_catalog,audit_logs|ops：密钥引用非密钥值；发布审批|
|A05|POST `/admin/model-prices`|model_id:id,rate_json:object,effective_at:dateTime|price_version_id:id,state:string|core / model_price_versions|finance：草稿；不影响在途版本|
|A05|POST `/admin/model-prices/{price_id}/publish`|approval_id:id|published:bool|core / model_price_versions,approvals|finance_reviewer：双人审核、版本不可变|
|A06|GET `/admin/reconciliation`|state:string?,cursor:string?|items:object[],next_cursor:string?|core / reconciliation_cases|finance：禁止直接改历史账本|
|A06|POST `/admin/refunds/{refund_id}/approve`|approval_id:id|state:string|core / refunds,approvals,outbox|finance_reviewer：金额/权限复核；执行由worker|
|A07|GET `/admin/reports`|cursor:string?|items:object[],next_cursor:string?|core / reports|moderator：最小字段、审计|
|A07|POST `/admin/reports/{report_id}/resolve`|decision:string,reason:string|state:string|core / reports,audit_logs|moderator：保留申诉记录，角色分离|
|A08|POST `/admin/evaluations`|dataset_version:string,config:object|eval_run_id:id,state:string|ai / eval_runs|researcher：数据集隔离、版本固定|
|A08|GET `/admin/evaluations/{eval_id}`|无|state:string,metrics:object?,artifact_uri:string?|ai / eval_runs,eval_results|researcher：未完成不得展示虚构指标|
|A09|GET `/admin/health`|无|dependencies:object,as_of:dateTime|core / outbox|ops：不返回密钥、内部堆栈|
|A10|GET `/admin/growth`|from:date,to:date|metrics:object,sample_count:int|core / learning_attempts,orders|ops：明确口径与最小样本|
|A11|POST `/admin/scenes`|knowledge_version_id:id,component_key:string,scene:object|scene_id:id,state:string,checksum:string|core / scene_versions|editor：白名单DSL与参数验证|
|A11|POST `/admin/scenes/{scene_id}/publish`|review_id:id,checksum:string|published:bool|core / scene_versions,review_records|reviewer：正确性与性能证据必需|
|A12|GET `/admin/quality/incidents`|cursor:string?|items:object[],next_cursor:string?|core / quality_incidents|reviewer：按角色队列|
|A12|POST `/admin/quality/incidents/{incident_id}/resolve`|action:string,approval_id:id,impact:object|state:string|core / quality_incidents,outbox,approvals|reviewer：撤回/通知/回归证据|
|U27|POST `/sync/push`|operations:SyncOp[]|results:SyncResult[]|core / sync_ops,sync_heads,sync_changes|user：逐项幂等，409返回冲突|
|U27|GET `/sync/pull`|cursor:int,limit:int?|changes:SyncChange[],next_cursor:int,has_more:bool|core / sync_changes|user：游标过期要求快照|
|SYS|POST `/internal/quota/reserve`|user_id:id,request_id:id,budget_id:id?,price_version_id:id,max_yc:int,request_hash:string|reservation_id:id,state:string|core / quota_grants,quota_reservations,quota_allocations,quota_ledger|service：服务身份、事务预占|
|SYS|POST `/internal/quota/settle`|reservation_id:id,settlement_key:string,actual_yc:int,usage:object,provider_request_id:string?|state:string,actual_yc:int|core / quota_reservations,quota_allocations,quota_ledger|service：服务端重算YC；未知不得盲结|
|SYS|POST `/internal/quota/release`|reservation_id:id,release_key:string,evidence_ref:string|state:string|core / quota_reservations,quota_grants,quota_ledger|service：确认无消费才释放|
|SYS|POST `/payments/wechat/notify`|resource:object,id:string,event_type:string|code:string,message:string|core / payment_events,payments,orders,memberships,quota_grants|webhook：原始字节验签及解密；商户资质未确认不开启|
|SYS|POST `/admin/reviews`|resource_type:string,resource_id:id,resource_hash:string,verdict:string,evidence:object|review_id:id|core / review_records|reviewer：作者不得自审；实际证据绑定版本|

## 关键错误码与恢复
AUTH_EXPIRED → 刷新一次，仍失败回登录；FORBIDDEN → 不重试；VERSION_CONFLICT → 展示差异，重新预览；IDEMPOTENCY_CONFLICT → 不自动换键重试；VALIDATION_ERROR → 字段定位；EXAM_LOCKED → 禁止解题；BUDGET_REQUIRED → 展示上限与授权；QUOTA_INSUFFICIENT → 保留任务并提供本地替代；PROVIDER_UNKNOWN → 挂起对账；SYNC_RESET_REQUIRED → 获取快照；RATE_LIMITED → 遵守 Retry-After；DEPENDENCY_UNAVAILABLE → 退避且不盲重发副作用；CONTENT_WITHDRAWN → 旧缓存标撤回，通知受影响用户。

## 事件定义
公共信封：event_id、type、schema_version、aggregate_id、aggregate_version、occurred_at(UTC)、actor_ref(可空)、trace_id、payload。Outbox同业务事务写，投递至少一次；消费方在自身事务写 inbox 去重与业务副作用。按aggregate version 检查乱序，遇缺口重查权威快照。事件只含最小必要数据，不发送密码、密钥、完整聊天、答案密钥。事件保留策略须结合恢复窗口与隐私删除。
