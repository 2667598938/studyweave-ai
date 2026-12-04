# P11-02 · 全局AI、模型路由、计量与运行合同候选
2026-12-04。只准备不实施。原96条矩阵见P11-02-RUNTIME-ROUTING-TRACE.csv，提交2d20ba13531f15a8ae586aebb46879101f5ca934，blob 5c322c168b8bb3d477e5891cb465f7e0a68e3b59（14界面、33运行、4模式、10能力、35状态）。原AI01/02及AI06澄清以P11-01锁为准。R2 ai_schema cfd717a9a61c063faa9f132b6ff67b84352f5711；S5/02 3a6bc19e5e1fcafbb056382d1299c155b6f89e9c、06 b9f9e41070145d83dfbf179a2cf4687172d3e8fa、15 5733c0fbc0331a6637d5937a9c27751bd90bf7ed、21 75831751aa4a7531d1cb8192dad7c7647d7a819f；S7库存01 e71e9dcfee4095b30cdac142d59de8811347cfb5、06 ff96c814016e7a807a7c4a246ad8afe10a55d7d9。均非真实软件验收。
## 1. 同一运行时及实体差异
|现有表/约束|保留权威与候选缺口|
|---|---|
|AI conversations user_id,title,state,version；messages UQ(conversation_id,ordinal),user_id,content JSON|全局U18与各Copilot共用；主体/环境/会话归属服务端校验，已发消息编辑为新分支或版本，不能改原账。临时会话的实际保留及删除沿原权利；标题/历史读取也重验。|
|agent_runs UQ(request_id)，conversation_id可空，mode,selected_model,budget_id,state,deadline,context_snapshot|保留run身份，原selected_model营销字符串不能证明实际模型版本；请求键须绑定主体及hash；首期每会话一活跃生成需要权威活动守卫（现有索引并非唯一），新请求排队或本人停止后再开始。Core权限/计量/业务独立，AI快照非授权。|
|agent_steps UQ(run_id,step_key)，fence,attempts,args_hash；tool_runs UQ(step_id)|稳定step/operation/execution身份，尝试fence独立；DAG revision及旧步骤兼容、多个计费单元映射需正式DDL。工具回执不是LLM文本。|
|run_events UQ(run_id,seq)；model_calls UQ(request_id),provider/model_key非空，raw_usage/cost nullable|SSE按run单调seq；外部调用事实保留，不为本地确定性工具编造provider、模型Token或采购成本。UNKNOWN不填0；request_id只是尝试身份，不能当跨重试计费单元。|
|Core model_catalog/model_price_versions；02A provider_registry/authorization/credentials/bindings；02B release_controls/revisions/permits；02E evidence_cards|模型目录、发布资格、凭据、健康、证据、实际执行回执及费率版本正交。Owner凭据仅受控后端，不写日志、前端或LLM。旧admin/model与新Owner发布路径不能双写，S7合并保持一权威。|
|02C tariff_bindings/quotes/consents/reservations/settlements；S5 service_tariff_revisions/lines/external_links、billing_execution_units、execution_quotes/external、usage_lines、settlements|统一服务价目与稳定execution_id候选，旧外部型非空约束不能硬塞本地/Owner。禁止假reservation/permit/cost；学生正额才钱包预占，Owner与合法零价仍资源预算和真实计量。现有跨库ID为引用非真实FK，迁移以可证关系为准。|
## 2. 路由与可解释执行
强制规则及当前主体/环境/考试/ACL/用途/接收方/资格/预算/资源/健康/质量/计价上界先过滤，未知拒绝相应受保护步骤。后签AI06 A02澄清默认智能仅本地：旧AUTO只是路由偏好，不是外发授权；LOCAL_ONLY禁止全部第三方处理（OCR/ASR/embedding/rerank/审核亦同），不静默外发。SELECTED只约束确需模型推理部分，确定性本地足以满足时真实显示不调用所选模型。外部替代默认关闭，接收方、版本、用途、范围、期限、费用或payload变更重验及重报。目录浏览/选择不是模型调用。先区分确定性工具与推理，合法同级候选才排序，原RTE-03归一0..10000与权重和10000bps，示例5000/3000/2000非生产配置；未知指标不填0，排除或已有合格基线；稳定同分ID。不得把价格高、模型数量、自报能力或营销名作为质量资格。
O11管理接入/凭据/发布，O12路由/费率，O15独立评测，O18账本，O02审批。发布与健康轴独立；熔断恢复不自动恢复发布。草稿、预检、独审、灰度、实际生效、紧急停用、恢复按原合同。Owner学生预览仅合成身份，不冒充学生或默认读私人正文。未知供应商资格不调用；本轮不真实接入或购买。
## 3. 计量与交易边界
原S5候选统一执行类别TOOL/ALGORITHM/LOCAL_MODEL/EXTERNAL_MODEL。稳定(run_id,step_key,unit_ordinal)→execution_id；报价绑定target/version、实际规范payload_hash、计量维度和上限、费率/活动/发布世代、主体/用途/接收方/期限；确认授权后领取前再验。普通手工/导航/目录/准备报价/回放/安全/必要验证和权利免费；主动本地AI按有效价目（并非默认免费），合法活动按冻结有效规则，Owner工作AI记录真实用量及等效量、个人扣0、平台预算有效。原始模型用量、内部service_usage、采购成本及用户YC四者分离；无模型用量NOT_APPLICABLE，不等0 token。整数YC及microYC按S5/02候选，取整/优惠比较仍须与BILL后签及P13统一，不自行批准价格。
原S5量守恒B=promotion+cap_waiver+purpose_waiver+charged（仅已核量）；Owner charged=0但B及成本可UNKNOWN。每execution只一个有效结算，学生正额hold才写钱包；外部才需要真实接收方许可及permit/采购预算；本地不得伪造供应商permit。02C旧TASK授权单模型价目，混合工具/模型根预算迁移前逐步合法报价/确认；根预算仅上限非第二扣费。发送门后超时UNKNOWN，保留原hold并查原operation/execution/provider回执；无证明不释放/不盲重试。已成功的Core业务不因模型失败回滚；退款/免扣/纠错走既有BILL稳定救济身份及追加账目。实际全局锁图及交易验证留P13/P16，不持数据库锁外呼。
## 4. 流式与页面
AI01旧产品显示状态DRAFT/PREPARING/CLARIFY/AWAIT_CONSENT/AWAIT_QUOTE_CONFIRM等只投影到原run的reason/substate，不新增第二运行权威；PARTIAL独立明细；CANCELED/CANCELLED拼写及RECONCILING/UNKNOWN按原合同版本映射。业务operation ACCEPTED/COMMITTED/REJECTED/UNKNOWN、run、dispatch job、账本、交付状态分别真实。后签AI06 A03优先：核验前仅流状态/进度，不流未核教学正文、语音或可泄露答案；真实验证合格后才交付对应artifact。run_events.seq/Last-Event-ID去重、补缺、游标过期取权威snapshot；不重新调用、不重复计量。UTF8跨字节流解码与终态一致、公式/表格/引用安全渲染、降级文本；渲染失败不否定已核业务。关闭UI不取消；停止阻新领取，已发送成本和回执独立。全局及页面共享会话，路由切换不自动读新源/发模型/创建任务。真实键盘、读屏、移动、流量、重连、断线及权限撤回都NOT_RUN。
## 5. 接口及实测要求
原GET /models、GET /ai/conversations、/ai/runs/{run_id}/dispatch、02A/B注册发布及permit、02C/S5 POST /billing/quotes 与 /billing/quotes/{id}/confirm 发现同路径不同operationId，须S7唯一合并及旧DTO适配，禁止并行handler。P11候选不新增API。验收：普通手工与主动本地AI分别核真实费用；本地模式注入外部辅助服务/失败回退；已选模型无需推理显示本地；过期报价/变更payload/同key异参拒绝；Owner无学生钱包hold但真实资源账目；发送未知/重复回执不双扣；流断点/UTF8/撤权/考试并发核实际输出与账本。所有真实HTTP/MySQL、供应商、安全、性能、计量、发布均NOT_RUN。下一P11-03上下文与记忆。 
