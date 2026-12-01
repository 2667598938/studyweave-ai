# 基线核对

实际读取R2工程目录中的 `01_FRONTEND_PAGES.md`、`page_traceability.csv`、`04_API.md`、两份SQL及OpenAPI。A01–A12已存在，非完全缺失；主要是通用页面模板、简略读写接口和分散治理。R3保留原ZIP字节不变，提供47页面差距表与40专项追踪；原36工作包保持不变。O01–O24是细化的控制台业务空间，不等于24个新增独立服务或全部正式页面。

本批新增所有者统一入口、全平台经营数据口径、独立审批与访问边界、研发证据、模型成本、内容与资产治理、真实数据质量状态。尚未逐条完成昨日所有细分需求的实现级契约；R3按批推进，不能以文件数量替代覆盖。旧R2中仍有宽泛对象和待细化状态，不在本批强行覆盖；后续需完整合并API/迁移并做版本兼容。

---

# Yanshi Owner Console — 平台所有者总控架构

## 1. 目标与边界
创始人拥有全平台经营与治理视图；日常只读，变更通过域服务、审批和审计。学生端 `/today`、教师端 `/teacher`、运营端 `/admin` 不再混成一个角色。原 A01–A12 逐步迁移为 `/owner/oXX` 的授权子模块，旧路径可在授权后重定向，严禁重复维护两套账本或CMS。部署建议独立 Vue3 应用 `yanshi-console`，共享设计Token和认证协议，不共享学生端权限缓存。通过专用入口、独立会话 audience、MFA 与按环境授权访问；隐藏URL不是安全手段。无需在初期拆成24个微服务。

## 2. 工程拓扑
Browser → Nginx → Core OwnerController → AuthorizationPolicy → OwnerReadService / ChangeRequestService → 业务域服务；AI 数据经服务身份内网读接口返回脱敏聚合，Core 不直接读写 AI schema。Prometheus、CI、对象存储只提供受限读适配；外部不可用显示 UNKNOWN/STALE，绝不显示健康或0。Redis缓存键含环境、角色范围、指标版本；撤权主动失效并在每次请求校验；禁止缓存含密钥的响应。交易/审批用MySQL强一致读，分析读模型允许延迟且返回 as_of。

## 3. 核心组件
OwnerShell（导航、环境、当前操作者、告警、全局搜索）；MetricCard（value/unit/as_of/source/status，null 与0分离）；ScopedTable（columns/rows/cursor/permissions，服务端分页）；EvidenceDrawer（脱敏来源、版本、哈希、trace）；ChangeDiff（before/after/impact）；ApprovalDialog（理由、MFA、版本、到期）；AuditTimeline（只读）；HealthBadge（freshness）；NoDataPanel（未接入、无样本、加载失败区分）。组件不承担授权，API必须复核。宽屏侧栏240px，内容区自适应；复杂表格提供列隐藏与横滚；390px采用列表加抽屉，危险审批仍要求完整差异可读。默认浅色、深色可选，图表少而有用，财务表不以彩色遮盖精确数值。

## 4. 经营数据口径
所有日期按选定经营时区转UTC半开区间；人民币使用分为整数，币种不同分别统计。实收为成功结算支付的金额，退款为成功退款金额；净实收=实收−退款（不等于会计收入或利润）。供应商成本从真实用量和固定价格版本计算并按账单核对，未知为null，汇率换算需版本。活跃学习者=区间内存在合规有效学习事件的去重用户，注册或打开页面不自动算学习。有效学习闭环=完成独立检测且有合格作答证据；本地完成率=纯本地成功请求/全部成功智能请求，混合路径含云调用不能算纯本地。成功请求、失败请求、拒绝请求、请求数与模型调用数分开。教学质量显示正确率、覆盖率、错误放行率、严重错误数量与样本量；评测指标按模型、科目、版本分层，禁止仅以拒答抬高正确率。无真实数据时不展示伪造数字。留存按固定入组日同一队列计算；小样本阈值与隐私规则由配置版本控制，n<20 默认不展示百分比。

## 5. 变更状态机
PENDING → APPROVED / REJECTED / EXPIRED / CANCELLED；APPROVED → EXECUTING → SUCCEEDED / FAILED / UNKNOWN。只有服务端执行器可以进入 EXECUTING；UNKNOWN 进入对账，禁止自动当作失败重试。请求创建时 canonical payload hash、操作者、环境、目标版本、理由、风险、有效期绑定。默认申请有效期15分钟（候选，长流程可重新预览）。审核者与申请者必须不同，验证权限和MFA新鲜度，重算payload hash及版本，原子写审核记录、更新状态、写Outbox。执行时重新检查撤权、过期、目标版本与业务条件；若版本变化则失败并要求重新预览。域服务使用 change_id 作为幂等键，结果与域事件同事务；跨服务不假装全局事务。副作用结果不确定时保留预占与记录。退款、价格、权限、额度人工补偿、发布以及生产开关需要独立审核。紧急只允许限制性止损（暂停模型、新写入），恢复走审批；紧急路径需事先受限授权、限时MFA、审计和事后复核，不得扩大数据权限或改账本。

## 6. 单人创始人启动方案
开发/测试环境允许明确标注的单人沙盒审批演练；生产财务、权限提升、公开内容发布等双人流程必须配置第二名独立审核人。没有第二审核者时生产相关操作保持待审批或禁用，不得为同一个人创建两个账号伪造分权。所有者不持有数据库 root、模型明文密钥、私密学习记录的默认可见权限。首次 OWNER 账号由离线受控初始化脚本建立，无公开注册自提权；至少一个硬件密钥或TOTP，恢复凭据离线保管，初始化事件审计。

## 7. 首期真实纵向切片
先实现 O01 真实数据总览（空数据库显示未知/空），O02 审批，O11 模型停用，O18 只读账本，O19 功能开关，O22 审计。真实测试中创建两个不同操作者，申请停用测试模型，复核、提交Outbox、由AI网关接收版本、发出成功结果、验证模型不可用但历史会话保留；重复消息不重复执行。随后接入内容发布、支付对账和其余空间。首期不连接真实生产支付或供应商密钥。

## 8. 你作为所有者的AI助手
自然语言查询经营指标先走本地指标查询，0外部Token；只允许白名单 metric_key、日期和范围，不允许SQL生成直连数据库。复杂经营分析在授权预算内由模型处理脱敏聚合；显示使用模型、成本与证据。生成变更建议只产出预览，禁止自动审批、自动执行财务/安全/发布操作。所有者助手成本计入平台成本，不扣学生额度。私有资料不发模型；用户支持需限定工单授权并有审计。

---

# O01 · 经营总览

- 所属空间：经营分析；原页面：A01 A10；前端路由 `/owner/o01`。
- 数据所有权：Core 管理授权、交易和发布；AI 域拥有运行数据；控制台只读投影，禁止跨库写。来源：`orders,payments,refunds,model_calls,learning_attempts`（部分为本批新增候选表）。
- 权限：`owner.o01.read`；写操作需专项 request/review 权限与对象范围。

## 任务和交互
- 按日期/科目/环境筛选。
- 下钻来源。
- 查看成本缺失。
- 保存筛选。

## 前端实施
采用独立 OwnerShell；顶部环境与数据时间标签，主工作区采用本模块业务列表与详情抽屉，审批在独立对话框展示目标、原版本、变更差异、风险和理由。以 TanStack Query 或统一请求层管理 cursor、筛选、取消请求及403/409/429/503；返回列表恢复筛选和滚动。敏感数据不落 IndexedDB，不允许在浏览器缓存中持久化密钥。页面未接真实数据则显示未接入，不能以模拟值充当经营指标。

## 读取契约
`GET /owner/o01`；环境必填，日期、cursor、limit 可选；返回 typed items、next_cursor、as_of、freshness、environment、currency。候选行字段：
- `paid_minor`：int
- `refund_minor`：int
- `provider_cost_minor`：int
- `active_learners`：int
- `local_completed`：int
- `cloud_completed`：int
- `open_incidents`：int

## 写入路径与失败
本批仅定义只读投影；编辑、审核、导出等沿用对应 R2 域接口或列为待细化，不提供通用写接口。
审批与版本冲突必须刷新并重新申请；网络失败查询申请ID及状态，不自动重发副作用请求；执行器以变更ID幂等，UNKNOWN进入人工对账。未实现的动作不能在生产界面显示为可执行。

## 特有验收
- O01-T01：无数据与零区分。
- O01-T02：人民币与其他币种不得相加。
- O01-T03：测试订单排除。
- O01-T04：本地率分母一致。
- O01-T90：未授权角色、过期会话、环境错配都拒绝；审计中不出现凭据与私人全文。

## 边界
只读；实际成本未对账标记暂估。

## 完成状态
L1 候选工程设计；未实现真实前端、业务服务、数据投影或测试。非本批动作尚待补齐详细接口。

---

# O02 · 全局待办与审批

- 所属空间：审批治理；原页面：A01 A05 A06 A09 A12；前端路由 `/owner/o02`。
- 数据所有权：Core 管理授权、交易和发布；AI 域拥有运行数据；控制台只读投影，禁止跨库写。来源：`owner_change_requests,owner_change_reviews`（部分为本批新增候选表）。
- 权限：`owner.o02.read`；写操作需专项 request/review 权限与对象范围。

## 任务和交互
- 查看差异和证据。
- 批准/驳回。
- 撤回未执行申请。
- 追踪执行。

## 前端实施
采用独立 OwnerShell；顶部环境与数据时间标签，主工作区采用本模块业务列表与详情抽屉，审批在独立对话框展示目标、原版本、变更差异、风险和理由。以 TanStack Query 或统一请求层管理 cursor、筛选、取消请求及403/409/429/503；返回列表恢复筛选和滚动。敏感数据不落 IndexedDB，不允许在浏览器缓存中持久化密钥。页面未接真实数据则显示未接入，不能以模拟值充当经营指标。

## 读取契约
`GET /owner/o02`；环境必填，日期、cursor、limit 可选；返回 typed items、next_cursor、as_of、freshness、environment、currency。候选行字段：
- `change_id`：id
- `action`：str
- `state`：str
- `risk`：str
- `expires_at`：datetime

## 写入路径与失败
本批仅定义只读投影；编辑、审核、导出等沿用对应 R2 域接口或列为待细化，不提供通用写接口。
审批与版本冲突必须刷新并重新申请；网络失败查询申请ID及状态，不自动重发副作用请求；执行器以变更ID幂等，UNKNOWN进入人工对账。未实现的动作不能在生产界面显示为可执行。

## 特有验收
- O02-T01：自审拒绝。
- O02-T02：过期或版本变化拒绝。
- O02-T03：重复审批不重复执行。
- O02-T90：未授权角色、过期会话、环境错配都拒绝；审计中不出现凭据与私人全文。

## 边界
不允许以总控权限跳过双人审批。

## 完成状态
L1 候选工程设计；未实现真实前端、业务服务、数据投影或测试。非本批动作尚待补齐详细接口。

---

# O03 · 用户与账号

- 所属空间：用户治理；原页面：A07；前端路由 `/owner/o03`。
- 数据所有权：Core 管理授权、交易和发布；AI 域拥有运行数据；控制台只读投影，禁止跨库写。来源：`users,auth_sessions,user_roles,learner_profiles`（部分为本批新增候选表）。
- 权限：`owner.o03.read`；写操作需专项 request/review 权限与对象范围。

## 任务和交互
- 搜索脱敏账号。
- 冻结/解冻申请。
- 撤销会话。
- 查看账户变更历史。

## 前端实施
采用独立 OwnerShell；顶部环境与数据时间标签，主工作区采用本模块业务列表与详情抽屉，审批在独立对话框展示目标、原版本、变更差异、风险和理由。以 TanStack Query 或统一请求层管理 cursor、筛选、取消请求及403/409/429/503；返回列表恢复筛选和滚动。敏感数据不落 IndexedDB，不允许在浏览器缓存中持久化密钥。页面未接真实数据则显示未接入，不能以模拟值充当经营指标。

## 读取契约
`GET /owner/o03`；环境必填，日期、cursor、limit 可选；返回 typed items、next_cursor、as_of、freshness、environment、currency。候选行字段：
- `user_id`：id
- `masked_email`：str
- `status`：str
- `created_at`：datetime
- `active_session_count`：int

## 写入路径与失败
- POST `/owner/changes/freeze-user`：user_id:id,freeze:bool，加 target_version / reason；返回申请ID而非执行成功。
审批与版本冲突必须刷新并重新申请；网络失败查询申请ID及状态，不自动重发副作用请求；执行器以变更ID幂等，UNKNOWN进入人工对账。未实现的动作不能在生产界面显示为可执行。

## 特有验收
- O03-T01：冻结立即阻止新访问。
- O03-T02：撤销令牌生效。
- O03-T03：搜索不能返回密码或私人资料。
- O03-T90：未授权角色、过期会话、环境错配都拒绝；审计中不出现凭据与私人全文。

## 边界
无默认私人学习内容权限；冻结不销毁数据。

## 完成状态
L1 候选工程设计；未实现真实前端、业务服务、数据投影或测试。非本批动作尚待补齐详细接口。

---

# O04 · 客服与申诉

- 所属空间：用户治理；原页面：A07 A10；前端路由 `/owner/o04`。
- 数据所有权：Core 管理授权、交易和发布；AI 域拥有运行数据；控制台只读投影，禁止跨库写。来源：`owner_support_cases,reports`（部分为本批新增候选表）。
- 权限：`owner.o04.read`；写操作需专项 request/review 权限与对象范围。

## 任务和交互
- 分派、回复草稿、转交、关闭、重开。
- 用户申诉。
- 退款申请转财务。

## 前端实施
采用独立 OwnerShell；顶部环境与数据时间标签，主工作区采用本模块业务列表与详情抽屉，审批在独立对话框展示目标、原版本、变更差异、风险和理由。以 TanStack Query 或统一请求层管理 cursor、筛选、取消请求及403/409/429/503；返回列表恢复筛选和滚动。敏感数据不落 IndexedDB，不允许在浏览器缓存中持久化密钥。页面未接真实数据则显示未接入，不能以模拟值充当经营指标。

## 读取契约
`GET /owner/o04`；环境必填，日期、cursor、limit 可选；返回 typed items、next_cursor、as_of、freshness、environment、currency。候选行字段：
- `case_id`：id
- `category`：str
- `state`：str
- `assignee_id`：id
- `updated_at`：datetime

## 写入路径与失败
本批仅定义只读投影；编辑、审核、导出等沿用对应 R2 域接口或列为待细化，不提供通用写接口。
审批与版本冲突必须刷新并重新申请；网络失败查询申请ID及状态，不自动重发副作用请求；执行器以变更ID幂等，UNKNOWN进入人工对账。未实现的动作不能在生产界面显示为可执行。

## 特有验收
- O04-T01：两人并发认领仅一人成功。
- O04-T02：回复脱敏。
- O04-T03：申诉可追踪。
- O04-T90：未授权角色、过期会话、环境错配都拒绝；审计中不出现凭据与私人全文。

## 边界
客服不直接退款、不读取原始密钥。

## 完成状态
L1 候选工程设计；未实现真实前端、业务服务、数据投影或测试。非本批动作尚待补齐详细接口。

---

# O05 · 七科知识CMS

- 所属空间：教学内容；原页面：A02；前端路由 `/owner/o05`。
- 数据所有权：Core 管理授权、交易和发布；AI 域拥有运行数据；控制台只读投影，禁止跨库写。来源：`subjects,knowledge_points,knowledge_versions,source_registry,review_records`（部分为本批新增候选表）。
- 权限：`owner.o05.read`；写操作需专项 request/review 权限与对象范围。

## 任务和交互
- 按考纲检查覆盖。
- 编辑草稿。
- 审核。
- 版本比较。
- 撤回。
- 重建索引。

## 前端实施
采用独立 OwnerShell；顶部环境与数据时间标签，主工作区采用本模块业务列表与详情抽屉，审批在独立对话框展示目标、原版本、变更差异、风险和理由。以 TanStack Query 或统一请求层管理 cursor、筛选、取消请求及403/409/429/503；返回列表恢复筛选和滚动。敏感数据不落 IndexedDB，不允许在浏览器缓存中持久化密钥。页面未接真实数据则显示未接入，不能以模拟值充当经营指标。

## 读取契约
`GET /owner/o05`；环境必填，日期、cursor、limit 可选；返回 typed items、next_cursor、as_of、freshness、environment、currency。候选行字段：
- `knowledge_id`：id
- `subject_code`：str
- `version_id`：id
- `state`：str
- `license_status`：str

## 写入路径与失败
本批仅定义只读投影；编辑、审核、导出等沿用对应 R2 域接口或列为待细化，不提供通用写接口。
审批与版本冲突必须刷新并重新申请；网络失败查询申请ID及状态，不自动重发副作用请求；执行器以变更ID幂等，UNKNOWN进入人工对账。未实现的动作不能在生产界面显示为可执行。

## 特有验收
- O05-T01：许可未知阻断。
- O05-T02：发布指针与outbox同事务。
- O05-T03：旧版引用可追溯。
- O05-T90：未授权角色、过期会话、环境错配都拒绝；审计中不出现凭据与私人全文。

## 边界
作者不得审核自己的版本；正式内容人工复核。

## 完成状态
L1 候选工程设计；未实现真实前端、业务服务、数据投影或测试。非本批动作尚待补齐详细接口。

---

# O06 · 题库与模考运营

- 所属空间：教学内容；原页面：A03；前端路由 `/owner/o06`。
- 数据所有权：Core 管理授权、交易和发布；AI 域拥有运行数据；控制台只读投影，禁止跨库写。来源：`questions,question_versions,exam_runs,review_records`（部分为本批新增候选表）。
- 权限：`owner.o06.read`；写操作需专项 request/review 权限与对象范围。

## 任务和交互
- 导入合法题。
- 去重。
- 设置评分规则。
- 组卷蓝图。
- 撤题。

## 前端实施
采用独立 OwnerShell；顶部环境与数据时间标签，主工作区采用本模块业务列表与详情抽屉，审批在独立对话框展示目标、原版本、变更差异、风险和理由。以 TanStack Query 或统一请求层管理 cursor、筛选、取消请求及403/409/429/503；返回列表恢复筛选和滚动。敏感数据不落 IndexedDB，不允许在浏览器缓存中持久化密钥。页面未接真实数据则显示未接入，不能以模拟值充当经营指标。

## 读取契约
`GET /owner/o06`；环境必填，日期、cursor、limit 可选；返回 typed items、next_cursor、as_of、freshness、environment、currency。候选行字段：
- `question_id`：id
- `version_id`：id
- `subject_code`：str
- `state`：str
- `verification_status`：str

## 写入路径与失败
本批仅定义只读投影；编辑、审核、导出等沿用对应 R2 域接口或列为待细化，不提供通用写接口。
审批与版本冲突必须刷新并重新申请；网络失败查询申请ID及状态，不自动重发副作用请求；执行器以变更ID幂等，UNKNOWN进入人工对账。未实现的动作不能在生产界面显示为可执行。

## 特有验收
- O06-T01：错误答案阻断。
- O06-T02：独立考试固定版本。
- O06-T03：撤题影响评分走复核。
- O06-T90：未授权角色、过期会话、环境错配都拒绝；审计中不出现凭据与私人全文。

## 边界
不将生成题冒充真题；禁止泄漏在考答案。

## 完成状态
L1 候选工程设计；未实现真实前端、业务服务、数据投影或测试。非本批动作尚待补齐详细接口。

---

# O07 · 动画与视觉资产工厂

- 所属空间：教学内容；原页面：A11 A02；前端路由 `/owner/o07`。
- 数据所有权：Core 管理授权、交易和发布；AI 域拥有运行数据；控制台只读投影，禁止跨库写。来源：`scene_versions,knowledge_versions,owner_asset_registry`（部分为本批新增候选表）。
- 权限：`owner.o07.read`；写操作需专项 request/review 权限与对象范围。

## 任务和交互
- 上传原创素材。
- 预览分镜。
- 参数Schema。
- 性能测试。
- 版本发布。

## 前端实施
采用独立 OwnerShell；顶部环境与数据时间标签，主工作区采用本模块业务列表与详情抽屉，审批在独立对话框展示目标、原版本、变更差异、风险和理由。以 TanStack Query 或统一请求层管理 cursor、筛选、取消请求及403/409/429/503；返回列表恢复筛选和滚动。敏感数据不落 IndexedDB，不允许在浏览器缓存中持久化密钥。页面未接真实数据则显示未接入，不能以模拟值充当经营指标。

## 读取契约
`GET /owner/o07`；环境必填，日期、cursor、limit 可选；返回 typed items、next_cursor、as_of、freshness、environment、currency。候选行字段：
- `asset_id`：id
- `asset_kind`：str
- `version_id`：id
- `state`：str
- `license_status`：str

## 写入路径与失败
- POST `/owner/changes/withdraw-asset`：asset_id:id，加 target_version / reason；返回申请ID而非执行成功。
审批与版本冲突必须刷新并重新申请；网络失败查询申请ID及状态，不自动重发副作用请求；执行器以变更ID幂等，UNKNOWN进入人工对账。未实现的动作不能在生产界面显示为可执行。

## 特有验收
- O07-T01：错误DSL阻断。
- O07-T02：无许可阻断。
- O07-T03：旧场景可重放。
- O07-T04：计算与渲染分离。
- O07-T90：未授权角色、过期会话、环境错配都拒绝；审计中不出现凭据与私人全文。

## 边界
禁止任意JS；素材登记不等于获准发布。

## 完成状态
L1 候选工程设计；未实现真实前端、业务服务、数据投影或测试。非本批动作尚待补齐详细接口。

---

# O08 · 教学质量事故

- 所属空间：教学内容；原页面：A12；前端路由 `/owner/o08`。
- 数据所有权：Core 管理授权、交易和发布；AI 域拥有运行数据；控制台只读投影，禁止跨库写。来源：`quality_incidents,review_records,notifications`（部分为本批新增候选表）。
- 权限：`owner.o08.read`；写操作需专项 request/review 权限与对象范围。

## 任务和交互
- 核实错误。
- 冻结知识发布。
- 影响分析。
- 通知预览。
- 复测。
- 关闭。

## 前端实施
采用独立 OwnerShell；顶部环境与数据时间标签，主工作区采用本模块业务列表与详情抽屉，审批在独立对话框展示目标、原版本、变更差异、风险和理由。以 TanStack Query 或统一请求层管理 cursor、筛选、取消请求及403/409/429/503；返回列表恢复筛选和滚动。敏感数据不落 IndexedDB，不允许在浏览器缓存中持久化密钥。页面未接真实数据则显示未接入，不能以模拟值充当经营指标。

## 读取契约
`GET /owner/o08`；环境必填，日期、cursor、limit 可选；返回 typed items、next_cursor、as_of、freshness、environment、currency。候选行字段：
- `incident_id`：id
- `severity`：str
- `state`：str
- `affected_count`：int
- `updated_at`：datetime

## 写入路径与失败
- POST `/owner/changes/contain-incident`：incident_id:id，加 target_version / reason；返回申请ID而非执行成功。
审批与版本冲突必须刷新并重新申请；网络失败查询申请ID及状态，不自动重发副作用请求；执行器以变更ID幂等，UNKNOWN进入人工对账。未实现的动作不能在生产界面显示为可执行。

## 特有验收
- O08-T01：错误影响可追踪。
- O08-T02：去重通知。
- O08-T03：通知失败重试。
- O08-T04：未修复不得关闭。
- O08-T90：未授权角色、过期会话、环境错配都拒绝；审计中不出现凭据与私人全文。

## 边界
仅访问必要脱敏证据；重大错误优先停用。

## 完成状态
L1 候选工程设计；未实现真实前端、业务服务、数据投影或测试。非本批动作尚待补齐详细接口。

---

# O09 · 院校与考纲情报

- 所属空间：教学内容；原页面：A02 A10；前端路由 `/owner/o09`。
- 数据所有权：Core 管理授权、交易和发布；AI 域拥有运行数据；控制台只读投影，禁止跨库写。来源：`institutions,admission_snapshots,admission_watches`（部分为本批新增候选表）。
- 权限：`owner.o09.read`；写操作需专项 request/review 权限与对象范围。

## 任务和交互
- 登记官方源。
- 比较招生版本。
- 复核变更。
- 发送订阅提醒。

## 前端实施
采用独立 OwnerShell；顶部环境与数据时间标签，主工作区采用本模块业务列表与详情抽屉，审批在独立对话框展示目标、原版本、变更差异、风险和理由。以 TanStack Query 或统一请求层管理 cursor、筛选、取消请求及403/409/429/503；返回列表恢复筛选和滚动。敏感数据不落 IndexedDB，不允许在浏览器缓存中持久化密钥。页面未接真实数据则显示未接入，不能以模拟值充当经营指标。

## 读取契约
`GET /owner/o09`；环境必填，日期、cursor、limit 可选；返回 typed items、next_cursor、as_of、freshness、environment、currency。候选行字段：
- `institution_id`：id
- `snapshot_id`：id
- `year`：int
- `source_url`：str
- `state`：str

## 写入路径与失败
本批仅定义只读投影；编辑、审核、导出等沿用对应 R2 域接口或列为待细化，不提供通用写接口。
审批与版本冲突必须刷新并重新申请；网络失败查询申请ID及状态，不自动重发副作用请求；执行器以变更ID幂等，UNKNOWN进入人工对账。未实现的动作不能在生产界面显示为可执行。

## 特有验收
- O09-T01：官网解析失败不作变更。
- O09-T02：同哈希不重复通知。
- O09-T03：年份科目隔离。
- O09-T90：未授权角色、过期会话、环境错配都拒绝；审计中不出现凭据与私人全文。

## 边界
无来源不发布；不编造录取概率。

## 完成状态
L1 候选工程设计；未实现真实前端、业务服务、数据投影或测试。非本批动作尚待补齐详细接口。

---

# O10 · 社区与教师生态

- 所属空间：用户治理；原页面：A07 A10；前端路由 `/owner/o10`。
- 数据所有权：Core 管理授权、交易和发布；AI 域拥有运行数据；控制台只读投影，禁止跨库写。来源：`groups,group_members,reports,assignments`（部分为本批新增候选表）。
- 权限：`owner.o10.read`；写操作需专项 request/review 权限与对象范围。

## 任务和交互
- 举报处置。
- 教师角色审批。
- 班组权限。
- 申诉。
- 共享范围治理。

## 前端实施
采用独立 OwnerShell；顶部环境与数据时间标签，主工作区采用本模块业务列表与详情抽屉，审批在独立对话框展示目标、原版本、变更差异、风险和理由。以 TanStack Query 或统一请求层管理 cursor、筛选、取消请求及403/409/429/503；返回列表恢复筛选和滚动。敏感数据不落 IndexedDB，不允许在浏览器缓存中持久化密钥。页面未接真实数据则显示未接入，不能以模拟值充当经营指标。

## 读取契约
`GET /owner/o10`；环境必填，日期、cursor、limit 可选；返回 typed items、next_cursor、as_of、freshness、environment、currency。候选行字段：
- `report_id`：id
- `group_id`：id
- `state`：str
- `category`：str

## 写入路径与失败
本批仅定义只读投影；编辑、审核、导出等沿用对应 R2 域接口或列为待细化，不提供通用写接口。
审批与版本冲突必须刷新并重新申请；网络失败查询申请ID及状态，不自动重发副作用请求；执行器以变更ID幂等，UNKNOWN进入人工对账。未实现的动作不能在生产界面显示为可执行。

## 特有验收
- O10-T01：教师只能读取授权班组。
- O10-T02：撤销分享后缓存同步失效。
- O10-T03：封禁可申诉。
- O10-T90：未授权角色、过期会话、环境错配都拒绝；审计中不出现凭据与私人全文。

## 边界
不能代替学生提交作答；群组私人资料默认隔离。

## 完成状态
L1 候选工程设计；未实现真实前端、业务服务、数据投影或测试。非本批动作尚待补齐详细接口。

---

# O11 · 模型供应商与密钥

- 所属空间：AI与算法；原页面：A04；前端路由 `/owner/o11`。
- 数据所有权：Core 管理授权、交易和发布；AI 域拥有运行数据；控制台只读投影，禁止跨库写。来源：`model_catalog,owner_provider_configs`（部分为本批新增候选表）。
- 权限：`owner.o11.read`；写操作需专项 request/review 权限与对象范围。

## 任务和交互
- 登记供应商。
- 能力探测。
- 密钥轮换。
- 灰度接入。
- 停用。
- 检查授权。

## 前端实施
采用独立 OwnerShell；顶部环境与数据时间标签，主工作区采用本模块业务列表与详情抽屉，审批在独立对话框展示目标、原版本、变更差异、风险和理由。以 TanStack Query 或统一请求层管理 cursor、筛选、取消请求及403/409/429/503；返回列表恢复筛选和滚动。敏感数据不落 IndexedDB，不允许在浏览器缓存中持久化密钥。页面未接真实数据则显示未接入，不能以模拟值充当经营指标。

## 读取契约
`GET /owner/o11`；环境必填，日期、cursor、limit 可选；返回 typed items、next_cursor、as_of、freshness、environment、currency。候选行字段：
- `provider_id`：id
- `provider_key`：str
- `state`：str
- `credential_ref`：str
- `health_state`：str

## 写入路径与失败
- POST `/owner/changes/disable-provider`：provider_id:id，加 target_version / reason；返回申请ID而非执行成功。
审批与版本冲突必须刷新并重新申请；网络失败查询申请ID及状态，不自动重发副作用请求；执行器以变更ID幂等，UNKNOWN进入人工对账。未实现的动作不能在生产界面显示为可执行。

## 特有验收
- O11-T01：密钥不可回显。
- O11-T02：探测失败禁用。
- O11-T03：切换不丢学习状态。
- O11-T04：禁止BYOK。
- O11-T90：未授权角色、过期会话、环境错配都拒绝；审计中不出现凭据与私人全文。

## 边界
密钥保存在专用密钥管理服务；仅写入口受限。

## 完成状态
L1 候选工程设计；未实现真实前端、业务服务、数据投影或测试。非本批动作尚待补齐详细接口。

---

# O12 · 模型路由与成本

- 所属空间：AI与算法；原页面：A04 A05；前端路由 `/owner/o12`。
- 数据所有权：Core 管理授权、交易和发布；AI 域拥有运行数据；控制台只读投影，禁止跨库写。来源：`model_catalog,model_price_versions,model_calls,owner_policy_versions`（部分为本批新增候选表）。
- 权限：`owner.o12.read`；写操作需专项 request/review 权限与对象范围。

## 任务和交互
- 配置路由白名单。
- 限额。
- 预算。
- 本地优先。
- 故障降级。
- 成本对比。

## 前端实施
采用独立 OwnerShell；顶部环境与数据时间标签，主工作区采用本模块业务列表与详情抽屉，审批在独立对话框展示目标、原版本、变更差异、风险和理由。以 TanStack Query 或统一请求层管理 cursor、筛选、取消请求及403/409/429/503；返回列表恢复筛选和滚动。敏感数据不落 IndexedDB，不允许在浏览器缓存中持久化密钥。页面未接真实数据则显示未接入，不能以模拟值充当经营指标。

## 读取契约
`GET /owner/o12`；环境必填，日期、cursor、limit 可选；返回 typed items、next_cursor、as_of、freshness、environment、currency。候选行字段：
- `policy_id`：id
- `revision`：int
- `state`：str
- `local_rate_basis_points`：int
- `cloud_cost_minor`：int

## 写入路径与失败
- POST `/owner/changes/change-route-cap`：policy_id:id,max_yc:int，加 target_version / reason；返回申请ID而非执行成功。
审批与版本冲突必须刷新并重新申请；网络失败查询申请ID及状态，不自动重发副作用请求；执行器以变更ID幂等，UNKNOWN进入人工对账。未实现的动作不能在生产界面显示为可执行。

## 特有验收
- O12-T01：本地路径外部调用为0。
- O12-T02：指定模型不静默替换。
- O12-T03：超预算不调用。
- O12-T04：价格快照固定。
- O12-T90：未授权角色、过期会话、环境错配都拒绝；审计中不出现凭据与私人全文。

## 边界
成本缺失不能当0；修改价格走审批。

## 完成状态
L1 候选工程设计；未实现真实前端、业务服务、数据投影或测试。非本批动作尚待补齐详细接口。

---

# O13 · Agent与任务控制

- 所属空间：AI与算法；原页面：A09 A08；前端路由 `/owner/o13`。
- 数据所有权：Core 管理授权、交易和发布；AI 域拥有运行数据；控制台只读投影，禁止跨库写。来源：`agent_runs,tool_runs,owner_policy_versions`（部分为本批新增候选表）。
- 权限：`owner.o13.read`；写操作需专项 request/review 权限与对象范围。

## 任务和交互
- 筛选失败任务。
- 取消。
- 查看脱敏trace。
- 安全重试。
- 停用工具。

## 前端实施
采用独立 OwnerShell；顶部环境与数据时间标签，主工作区采用本模块业务列表与详情抽屉，审批在独立对话框展示目标、原版本、变更差异、风险和理由。以 TanStack Query 或统一请求层管理 cursor、筛选、取消请求及403/409/429/503；返回列表恢复筛选和滚动。敏感数据不落 IndexedDB，不允许在浏览器缓存中持久化密钥。页面未接真实数据则显示未接入，不能以模拟值充当经营指标。

## 读取契约
`GET /owner/o13`；环境必填，日期、cursor、limit 可选；返回 typed items、next_cursor、as_of、freshness、environment、currency。候选行字段：
- `run_id`：id
- `state`：str
- `step_count`：int
- `updated_at`：datetime

## 写入路径与失败
- POST `/owner/changes/cancel-agent`：run_id:id，加 target_version / reason；返回申请ID而非执行成功。
审批与版本冲突必须刷新并重新申请；网络失败查询申请ID及状态，不自动重发副作用请求；执行器以变更ID幂等，UNKNOWN进入人工对账。未实现的动作不能在生产界面显示为可执行。

## 特有验收
- O13-T01：UNKNOWN不盲重试。
- O13-T02：取消不重复扣费。
- O13-T03：测验隔离跨会话。
- O13-T04：危险工具仍需用户确认。
- O13-T90：未授权角色、过期会话、环境错配都拒绝；审计中不出现凭据与私人全文。

## 边界
不直接修改运行状态；通过runtime命令执行。

## 完成状态
L1 候选工程设计；未实现真实前端、业务服务、数据投影或测试。非本批动作尚待补齐详细接口。

---

# O14 · RAG与记忆治理

- 所属空间：AI与算法；原页面：A02 A09；前端路由 `/owner/o14`。
- 数据所有权：Core 管理授权、交易和发布；AI 域拥有运行数据；控制台只读投影，禁止跨库写。来源：`knowledge_versions,documents,owner_policy_versions`（部分为本批新增候选表）。
- 权限：`owner.o14.read`；写操作需专项 request/review 权限与对象范围。

## 任务和交互
- 重建公共索引。
- 查看检索质量。
- 删除索引任务。
- 校验ACL。
- 回滚。

## 前端实施
采用独立 OwnerShell；顶部环境与数据时间标签，主工作区采用本模块业务列表与详情抽屉，审批在独立对话框展示目标、原版本、变更差异、风险和理由。以 TanStack Query 或统一请求层管理 cursor、筛选、取消请求及403/409/429/503；返回列表恢复筛选和滚动。敏感数据不落 IndexedDB，不允许在浏览器缓存中持久化密钥。页面未接真实数据则显示未接入，不能以模拟值充当经营指标。

## 读取契约
`GET /owner/o14`；环境必填，日期、cursor、limit 可选；返回 typed items、next_cursor、as_of、freshness、environment、currency。候选行字段：
- `index_id`：id
- `revision`：int
- `state`：str
- `document_count`：int
- `as_of`：datetime

## 写入路径与失败
本批仅定义只读投影；编辑、审核、导出等沿用对应 R2 域接口或列为待细化，不提供通用写接口。
审批与版本冲突必须刷新并重新申请；网络失败查询申请ID及状态，不自动重发副作用请求；执行器以变更ID幂等，UNKNOWN进入人工对账。未实现的动作不能在生产界面显示为可执行。

## 特有验收
- O14-T01：撤回内容不再检索。
- O14-T02：私人索引隔离。
- O14-T03：删除同步到缓存。
- O14-T04：版本切换原子。
- O14-T90：未授权角色、过期会话、环境错配都拒绝；审计中不出现凭据与私人全文。

## 边界
所有者不默认查看私人记忆或文档。

## 完成状态
L1 候选工程设计；未实现真实前端、业务服务、数据投影或测试。非本批动作尚待补齐详细接口。

---

# O15 · 模型与算法评测

- 所属空间：AI与算法；原页面：A08；前端路由 `/owner/o15`。
- 数据所有权：Core 管理授权、交易和发布；AI 域拥有运行数据；控制台只读投影，禁止跨库写。来源：`eval_runs,eval_results`（部分为本批新增候选表）。
- 权限：`owner.o15.read`；写操作需专项 request/review 权限与对象范围。

## 任务和交互
- 配置实验。
- 固定版本。
- 比较成本、正确率和覆盖率。
- 错误分析。

## 前端实施
采用独立 OwnerShell；顶部环境与数据时间标签，主工作区采用本模块业务列表与详情抽屉，审批在独立对话框展示目标、原版本、变更差异、风险和理由。以 TanStack Query 或统一请求层管理 cursor、筛选、取消请求及403/409/429/503；返回列表恢复筛选和滚动。敏感数据不落 IndexedDB，不允许在浏览器缓存中持久化密钥。页面未接真实数据则显示未接入，不能以模拟值充当经营指标。

## 读取契约
`GET /owner/o15`；环境必填，日期、cursor、limit 可选；返回 typed items、next_cursor、as_of、freshness、environment、currency。候选行字段：
- `run_id`：id
- `state`：str
- `dataset_version`：str
- `sample_count`：int

## 写入路径与失败
本批仅定义只读投影；编辑、审核、导出等沿用对应 R2 域接口或列为待细化，不提供通用写接口。
审批与版本冲突必须刷新并重新申请；网络失败查询申请ID及状态，不自动重发副作用请求；执行器以变更ID幂等，UNKNOWN进入人工对账。未实现的动作不能在生产界面显示为可执行。

## 特有验收
- O15-T01：训练测试去重。
- O15-T02：失败样本计入。
- O15-T03：无数据不显示0分。
- O15-T04：保存复现配置。
- O15-T90：未授权角色、过期会话、环境错配都拒绝；审计中不出现凭据与私人全文。

## 边界
禁止伪造指标；真实学习实验需同意。

## 完成状态
L1 候选工程设计；未实现真实前端、业务服务、数据投影或测试。非本批动作尚待补齐详细接口。

---

# O16 · 会员与价格商品

- 所属空间：财务商业；原页面：A05；前端路由 `/owner/o16`。
- 数据所有权：Core 管理授权、交易和发布；AI 域拥有运行数据；控制台只读投影，禁止跨库写。来源：`products,product_versions,model_price_versions`（部分为本批新增候选表）。
- 权限：`owner.o16.read`；写操作需专项 request/review 权限与对象范围。

## 任务和交互
- 草拟套餐。
- 模拟毛利。
- 设置有效期。
- 上架。
- 下架。
- 版本比较。

## 前端实施
采用独立 OwnerShell；顶部环境与数据时间标签，主工作区采用本模块业务列表与详情抽屉，审批在独立对话框展示目标、原版本、变更差异、风险和理由。以 TanStack Query 或统一请求层管理 cursor、筛选、取消请求及403/409/429/503；返回列表恢复筛选和滚动。敏感数据不落 IndexedDB，不允许在浏览器缓存中持久化密钥。页面未接真实数据则显示未接入，不能以模拟值充当经营指标。

## 读取契约
`GET /owner/o16`；环境必填，日期、cursor、limit 可选；返回 typed items、next_cursor、as_of、freshness、environment、currency。候选行字段：
- `product_id`：id
- `revision`：int
- `price_minor`：int
- `currency`：str
- `state`：str

## 写入路径与失败
- POST `/owner/changes/publish-product`：product_version_id:id，加 target_version / reason；返回申请ID而非执行成功。
审批与版本冲突必须刷新并重新申请；网络失败查询申请ID及状态，不自动重发副作用请求；执行器以变更ID幂等，UNKNOWN进入人工对账。未实现的动作不能在生产界面显示为可执行。

## 特有验收
- O16-T01：在途订单原价。
- O16-T02：已购权益不被随意追溯修改。
- O16-T03：双审。
- O16-T90：未授权角色、过期会话、环境错配都拒绝；审计中不出现凭据与私人全文。

## 边界
禁止直接修改用户余额；真实定价需成本数据。

## 完成状态
L1 候选工程设计；未实现真实前端、业务服务、数据投影或测试。非本批动作尚待补齐详细接口。

---

# O17 · 订单退款与对账

- 所属空间：财务商业；原页面：A06；前端路由 `/owner/o17`。
- 数据所有权：Core 管理授权、交易和发布；AI 域拥有运行数据；控制台只读投影，禁止跨库写。来源：`orders,payments,refunds,reconciliation_cases`（部分为本批新增候选表）。
- 权限：`owner.o17.read`；写操作需专项 request/review 权限与对象范围。

## 任务和交互
- 检索订单。
- 对账差异。
- 退款申请。
- 催查支付状态。
- 导出脱敏账单。

## 前端实施
采用独立 OwnerShell；顶部环境与数据时间标签，主工作区采用本模块业务列表与详情抽屉，审批在独立对话框展示目标、原版本、变更差异、风险和理由。以 TanStack Query 或统一请求层管理 cursor、筛选、取消请求及403/409/429/503；返回列表恢复筛选和滚动。敏感数据不落 IndexedDB，不允许在浏览器缓存中持久化密钥。页面未接真实数据则显示未接入，不能以模拟值充当经营指标。

## 读取契约
`GET /owner/o17`；环境必填，日期、cursor、limit 可选；返回 typed items、next_cursor、as_of、freshness、environment、currency。候选行字段：
- `order_id`：id
- `state`：str
- `paid_minor`：int
- `refund_minor`：int
- `currency`：str

## 写入路径与失败
- POST `/owner/changes/request-refund`：refund_id:id,amount_minor:int,currency:str，加 target_version / reason；返回申请ID而非执行成功。
审批与版本冲突必须刷新并重新申请；网络失败查询申请ID及状态，不自动重发副作用请求；执行器以变更ID幂等，UNKNOWN进入人工对账。未实现的动作不能在生产界面显示为可执行。

## 特有验收
- O17-T01：重复回调不重复发货。
- O17-T02：金额与币种核对。
- O17-T03：UNKNOWN待查。
- O17-T04：退款不越额。
- O17-T90：未授权角色、过期会话、环境错配都拒绝；审计中不出现凭据与私人全文。

## 边界
禁止直接改历史交易；退款执行独立worker。

## 完成状态
L1 候选工程设计；未实现真实前端、业务服务、数据投影或测试。非本批动作尚待补齐详细接口。

---

# O18 · YC账本与额度

- 所属空间：财务商业；原页面：A05 A06；前端路由 `/owner/o18`。
- 数据所有权：Core 管理授权、交易和发布；AI 域拥有运行数据；控制台只读投影，禁止跨库写。来源：`quota_grants,quota_reservations,quota_allocations,quota_ledger,task_budgets`（部分为本批新增候选表）。
- 权限：`owner.o18.read`；写操作需专项 request/review 权限与对象范围。

## 任务和交互
- 按账户查余额。
- 对账。
- 人工补偿申请。
- 冻结异常调用。
- 额度到期追踪。

## 前端实施
采用独立 OwnerShell；顶部环境与数据时间标签，主工作区采用本模块业务列表与详情抽屉，审批在独立对话框展示目标、原版本、变更差异、风险和理由。以 TanStack Query 或统一请求层管理 cursor、筛选、取消请求及403/409/429/503；返回列表恢复筛选和滚动。敏感数据不落 IndexedDB，不允许在浏览器缓存中持久化密钥。页面未接真实数据则显示未接入，不能以模拟值充当经营指标。

## 读取契约
`GET /owner/o18`；环境必填，日期、cursor、limit 可选；返回 typed items、next_cursor、as_of、freshness、environment、currency。候选行字段：
- `user_id`：id
- `available_yc`：int
- `reserved_yc`：int
- `used_yc`：int
- `unknown_reservation_count`：int

## 写入路径与失败
- POST `/owner/changes/grant-compensation`：user_id:id,amount_yc:int，加 target_version / reason；返回申请ID而非执行成功。
审批与版本冲突必须刷新并重新申请；网络失败查询申请ID及状态，不自动重发副作用请求；执行器以变更ID幂等，UNKNOWN进入人工对账。未实现的动作不能在生产界面显示为可执行。

## 特有验收
- O18-T01：总额守恒。
- O18-T02：并发不超扣。
- O18-T03：补偿追加记录。
- O18-T04：未知调用不盲释放。
- O18-T90：未授权角色、过期会话、环境错配都拒绝；审计中不出现凭据与私人全文。

## 边界
禁止UPDATE历史账本；按授权范围导出。

## 完成状态
L1 候选工程设计；未实现真实前端、业务服务、数据投影或测试。非本批动作尚待补齐详细接口。

---

# O19 · 产品功能与版本

- 所属空间：产品研发；原页面：A09；前端路由 `/owner/o19`。
- 数据所有权：Core 管理授权、交易和发布；AI 域拥有运行数据；控制台只读投影，禁止跨库写。来源：`owner_feature_flags,owner_policy_versions`（部分为本批新增候选表）。
- 权限：`owner.o19.read`；写操作需专项 request/review 权限与对象范围。

## 任务和交互
- 按环境配置开关。
- 灰度。
- 维护公告。
- 回滚。
- 版本发布。

## 前端实施
采用独立 OwnerShell；顶部环境与数据时间标签，主工作区采用本模块业务列表与详情抽屉，审批在独立对话框展示目标、原版本、变更差异、风险和理由。以 TanStack Query 或统一请求层管理 cursor、筛选、取消请求及403/409/429/503；返回列表恢复筛选和滚动。敏感数据不落 IndexedDB，不允许在浏览器缓存中持久化密钥。页面未接真实数据则显示未接入，不能以模拟值充当经营指标。

## 读取契约
`GET /owner/o19`；环境必填，日期、cursor、limit 可选；返回 typed items、next_cursor、as_of、freshness、environment、currency。候选行字段：
- `flag_key`：str
- `revision`：int
- `state`：str
- `rollout_basis_points`：int

## 写入路径与失败
- POST `/owner/changes/set-feature-flag`：flag_id:id,enabled:bool,rollout_basis_points:int，加 target_version / reason；返回申请ID而非执行成功。
审批与版本冲突必须刷新并重新申请；网络失败查询申请ID及状态，不自动重发副作用请求；执行器以变更ID幂等，UNKNOWN进入人工对账。未实现的动作不能在生产界面显示为可执行。

## 特有验收
- O19-T01：关闭后服务端拒绝。
- O19-T02：依赖未通过禁止发布。
- O19-T03：并发版本冲突。
- O19-T90：未授权角色、过期会话、环境错配都拒绝；审计中不出现凭据与私人全文。

## 边界
开关不能绕过安全门；不执行任意脚本。

## 完成状态
L1 候选工程设计；未实现真实前端、业务服务、数据投影或测试。非本批动作尚待补齐详细接口。

---

# O20 · 研发进度与验收

- 所属空间：产品研发；原页面：A01 A09；前端路由 `/owner/o20`。
- 数据所有权：Core 管理授权、交易和发布；AI 域拥有运行数据；控制台只读投影，禁止跨库写。来源：`owner_work_items,owner_delivery_evidence`（部分为本批新增候选表）。
- 权限：`owner.o20.read`；写操作需专项 request/review 权限与对象范围。

## 任务和交互
- 查看P00–P35。
- 需求覆盖。
- 关联CI。
- 记录缺陷。
- 提交验收。

## 前端实施
采用独立 OwnerShell；顶部环境与数据时间标签，主工作区采用本模块业务列表与详情抽屉，审批在独立对话框展示目标、原版本、变更差异、风险和理由。以 TanStack Query 或统一请求层管理 cursor、筛选、取消请求及403/409/429/503；返回列表恢复筛选和滚动。敏感数据不落 IndexedDB，不允许在浏览器缓存中持久化密钥。页面未接真实数据则显示未接入，不能以模拟值充当经营指标。

## 读取契约
`GET /owner/o20`；环境必填，日期、cursor、limit 可选；返回 typed items、next_cursor、as_of、freshness、environment、currency。候选行字段：
- `work_id`：str
- `package_id`：str
- `level`：str
- `commit_sha`：str
- `evidence_count`：int

## 写入路径与失败
- POST `/owner/changes/accept-work`：work_id:id,expected_level:str,commit_sha:str,evidence_id:id，加 target_version / reason；返回申请ID而非执行成功。
审批与版本冲突必须刷新并重新申请；网络失败查询申请ID及状态，不自动重发副作用请求；执行器以变更ID幂等，UNKNOWN进入人工对账。未实现的动作不能在生产界面显示为可执行。

## 特有验收
- O20-T01：没有证据不得晋级L3+。
- O20-T02：提交SHA与测试证据一致。
- O20-T03：失败回退。
- O20-T90：未授权角色、过期会话、环境错配都拒绝；审计中不出现凭据与私人全文。

## 边界
不把文档/Mock当生产完成；只读连接仓库默认。

## 完成状态
L1 候选工程设计；未实现真实前端、业务服务、数据投影或测试。非本批动作尚待补齐详细接口。

---

# O21 · 平台系统监控

- 所属空间：系统安全；原页面：A09；前端路由 `/owner/o21`。
- 数据所有权：Core 管理授权、交易和发布；AI 域拥有运行数据；控制台只读投影，禁止跨库写。来源：`outbox,owner_incidents`（部分为本批新增候选表）。
- 权限：`owner.o21.read`；写操作需专项 request/review 权限与对象范围。

## 任务和交互
- 服务健康。
- SLO。
- 队列积压。
- 日志trace。
- 告警认领。
- 恢复跟踪。

## 前端实施
采用独立 OwnerShell；顶部环境与数据时间标签，主工作区采用本模块业务列表与详情抽屉，审批在独立对话框展示目标、原版本、变更差异、风险和理由。以 TanStack Query 或统一请求层管理 cursor、筛选、取消请求及403/409/429/503；返回列表恢复筛选和滚动。敏感数据不落 IndexedDB，不允许在浏览器缓存中持久化密钥。页面未接真实数据则显示未接入，不能以模拟值充当经营指标。

## 读取契约
`GET /owner/o21`；环境必填，日期、cursor、limit 可选；返回 typed items、next_cursor、as_of、freshness、environment、currency。候选行字段：
- `incident_id`：id
- `service`：str
- `state`：str
- `severity`：str
- `as_of`：datetime

## 写入路径与失败
本批仅定义只读投影；编辑、审核、导出等沿用对应 R2 域接口或列为待细化，不提供通用写接口。
审批与版本冲突必须刷新并重新申请；网络失败查询申请ID及状态，不自动重发副作用请求；执行器以变更ID幂等，UNKNOWN进入人工对账。未实现的动作不能在生产界面显示为可执行。

## 特有验收
- O21-T01：超时显示stale。
- O21-T02：无数据不显示健康。
- O21-T03：日志脱敏。
- O21-T04：告警去重。
- O21-T90：未授权角色、过期会话、环境错配都拒绝；审计中不出现凭据与私人全文。

## 边界
不能从网页执行shell或数据库命令。

## 完成状态
L1 候选工程设计；未实现真实前端、业务服务、数据投影或测试。非本批动作尚待补齐详细接口。

---

# O22 · 权限与安全审计

- 所属空间：系统安全；原页面：A07 A09；前端路由 `/owner/o22`。
- 数据所有权：Core 管理授权、交易和发布；AI 域拥有运行数据；控制台只读投影，禁止跨库写。来源：`roles,user_roles,auth_sessions,audit_logs,owner_role_grants`（部分为本批新增候选表）。
- 权限：`owner.o22.read`；写操作需专项 request/review 权限与对象范围。

## 任务和交互
- 权限申请。
- 短时授权。
- 会话撤销。
- 审计查询。
- 紧急访问复核。

## 前端实施
采用独立 OwnerShell；顶部环境与数据时间标签，主工作区采用本模块业务列表与详情抽屉，审批在独立对话框展示目标、原版本、变更差异、风险和理由。以 TanStack Query 或统一请求层管理 cursor、筛选、取消请求及403/409/429/503；返回列表恢复筛选和滚动。敏感数据不落 IndexedDB，不允许在浏览器缓存中持久化密钥。页面未接真实数据则显示未接入，不能以模拟值充当经营指标。

## 读取契约
`GET /owner/o22`；环境必填，日期、cursor、limit 可选；返回 typed items、next_cursor、as_of、freshness、environment、currency。候选行字段：
- `grant_id`：id
- `principal_id`：id
- `role_code`：str
- `scope`：str
- `state`：str

## 写入路径与失败
- POST `/owner/changes/revoke-grant`：grant_id:id，加 target_version / reason；返回申请ID而非执行成功。
审批与版本冲突必须刷新并重新申请；网络失败查询申请ID及状态，不自动重发副作用请求；执行器以变更ID幂等，UNKNOWN进入人工对账。未实现的动作不能在生产界面显示为可执行。

## 特有验收
- O22-T01：自升权拒绝。
- O22-T02：权限撤销即时生效。
- O22-T03：审计不可静默删除。
- O22-T04：导出审计。
- O22-T90：未授权角色、过期会话、环境错配都拒绝；审计中不出现凭据与私人全文。

## 边界
所有者MFA；紧急访问限时、范围、理由、复核。

## 完成状态
L1 候选工程设计；未实现真实前端、业务服务、数据投影或测试。非本批动作尚待补齐详细接口。

---

# O23 · 数据治理与隐私

- 所属空间：系统安全；原页面：A09 A10；前端路由 `/owner/o23`。
- 数据所有权：Core 管理授权、交易和发布；AI 域拥有运行数据；控制台只读投影，禁止跨库写。来源：`consents,documents,owner_privacy_requests`（部分为本批新增候选表）。
- 权限：`owner.o23.read`；写操作需专项 request/review 权限与对象范围。

## 任务和交互
- 受理访问/导出/删除请求。
- 合法保留判断。
- 删除传播。
- 保留期限配置。

## 前端实施
采用独立 OwnerShell；顶部环境与数据时间标签，主工作区采用本模块业务列表与详情抽屉，审批在独立对话框展示目标、原版本、变更差异、风险和理由。以 TanStack Query 或统一请求层管理 cursor、筛选、取消请求及403/409/429/503；返回列表恢复筛选和滚动。敏感数据不落 IndexedDB，不允许在浏览器缓存中持久化密钥。页面未接真实数据则显示未接入，不能以模拟值充当经营指标。

## 读取契约
`GET /owner/o23`；环境必填，日期、cursor、limit 可选；返回 typed items、next_cursor、as_of、freshness、environment、currency。候选行字段：
- `request_id`：id
- `user_id`：id
- `kind`：str
- `state`：str
- `due_at`：datetime

## 写入路径与失败
- POST `/owner/changes/process-privacy`：request_id:id，加 target_version / reason；返回申请ID而非执行成功。
审批与版本冲突必须刷新并重新申请；网络失败查询申请ID及状态，不自动重发副作用请求；执行器以变更ID幂等，UNKNOWN进入人工对账。未实现的动作不能在生产界面显示为可执行。

## 特有验收
- O23-T01：撤回同意阻止新处理。
- O23-T02：删除任务覆盖索引缓存。
- O23-T03：导出短期签名。
- O23-T04：法定保留明确。
- O23-T90：未授权角色、过期会话、环境错配都拒绝；审计中不出现凭据与私人全文。

## 边界
私人资料不因管理员身份自动开放。

## 完成状态
L1 候选工程设计；未实现真实前端、业务服务、数据投影或测试。非本批动作尚待补齐详细接口。

---

# O24 · 用户增长与实验

- 所属空间：经营分析；原页面：A10；前端路由 `/owner/o24`。
- 数据所有权：Core 管理授权、交易和发布；AI 域拥有运行数据；控制台只读投影，禁止跨库写。来源：`learning_attempts,orders,owner_growth_experiments`（部分为本批新增候选表）。
- 权限：`owner.o24.read`；写操作需专项 request/review 权限与对象范围。

## 任务和交互
- 同队列漏斗。
- 留存。
- 反馈聚类。
- A/B分组。
- 停止实验。
- 分析结果。

## 前端实施
采用独立 OwnerShell；顶部环境与数据时间标签，主工作区采用本模块业务列表与详情抽屉，审批在独立对话框展示目标、原版本、变更差异、风险和理由。以 TanStack Query 或统一请求层管理 cursor、筛选、取消请求及403/409/429/503；返回列表恢复筛选和滚动。敏感数据不落 IndexedDB，不允许在浏览器缓存中持久化密钥。页面未接真实数据则显示未接入，不能以模拟值充当经营指标。

## 读取契约
`GET /owner/o24`；环境必填，日期、cursor、limit 可选；返回 typed items、next_cursor、as_of、freshness、environment、currency。候选行字段：
- `experiment_id`：id
- `state`：str
- `eligible_count`：int
- `assigned_count`：int
- `metric_key`：str

## 写入路径与失败
- POST `/owner/changes/stop-experiment`：experiment_id:id，加 target_version / reason；返回申请ID而非执行成功。
审批与版本冲突必须刷新并重新申请；网络失败查询申请ID及状态，不自动重发副作用请求；执行器以变更ID幂等，UNKNOWN进入人工对账。未实现的动作不能在生产界面显示为可执行。

## 特有验收
- O24-T01：固定分组。
- O24-T02：分母公开。
- O24-T03：小样本隐藏。
- O24-T04：禁止同一用户跨组。
- O24-T05：不以Token量衡量学习。
- O24-T90：未授权角色、过期会话、环境错配都拒绝；审计中不出现凭据与私人全文。

## 边界
隐私最小化；实验不能降低教学正确性。

## 完成状态
L1 候选工程设计；未实现真实前端、业务服务、数据投影或测试。非本批动作尚待补齐详细接口。

---

# Owner API 与数据实施说明

`owner_openapi.yaml` 为 R2 的新增契约，不覆盖已有 `/admin` 业务接口。新增24个只读摘要和14类具体变更申请，1个审批操作。每个读取对象有明确字段；部分复杂详情（例如订单完整明细、客服消息、RAG索引记录）尚需后续专题扩展。查询的 `currency` 分区与 environment 必须由服务端绑定，返回时间格式UTC；不支持跨币种混合汇总。请求体拒绝额外字段。摘要ID指对应业务实体或投影标识，正式实现前需核对实际来源列和聚合逻辑。现有接口负责内容发布等域业务，必须经控制台审批协调层调用，不开放不受控写入路径。

`owner_additive.sql` 是14张候选新增表，按依赖顺序放在R2 Core SQL之后执行。没有 DROP/ALTER、没有生产迁移。owner_change_requests 仍需在正式迁移中补 environment 字段或按环境物理隔离（本批建议每环境独立数据库；请求/审计绑定环境）；审批申请中保存 canonical payload，敏感凭据不允许存入。状态枚举在应用层 enforce，后续加DB CHECK或字典。JSON policy body 必须按 schema_key 的专用Schema校验，未定义的 policy 禁止发布。R2 approvals 属于用户Agent确认；owner_change_requests 是后台操作审批，二者不同，不能互相授权。owner_role_grants 与R2 user_roles 的关系：普通用户角色沿用 user_roles，管理角色授权范围以新grant为准；迁移前禁止重复赋权。审计沿用 audit_logs 并使用追加写权限；跨环境、审批和账本测试须补完整。

拟定 Java 模块 `owner.api`, `owner.application`, `owner.domain`, `owner.infrastructure`, `owner.projection`；Controller不直接访问Repository；`OwnerReadService.query(scope, query)`、`OwnerChangeService.request(principal, typedCommand)`、`OwnerReviewService.review(principal, id, hash, version)`、`DomainChangeExecutor.execute(changeId)`；全部由Spring Security与域权限双重校验。读模型不绕过数据所有权；Python 提供内部脱敏投影与运行控制接口，待后续逐一冻结。

SQL只做静态外键顺序检查，OpenAPI只做YAML和引用检查；未运行MySQL或完整标准验证。不要把候选契约当作已上线接口。

---

# 权限、审批与威胁模型

## 角色范围（候选）
- `OWNER`：all aggregate/control views; no standing private content access。
- `CONTENT_EDITOR`：O05 O06 O07 O09 draft。
- `CONTENT_REVIEWER`：O05 O06 O07 O08 O09 review。
- `FINANCE_OPERATOR`：O12 O16 O17 O18 request。
- `FINANCE_REVIEWER`：O12 O16 O17 O18 review。
- `AI_OPERATOR`：O11 O12 O13 O14 O15 request。
- `SRE`：O13 O19 O21 request。
- `SECURITY_REVIEWER`：O02 O22 O23 review。
- `SUPPORT`：O03 O04 O10 case scoped。
- `PRODUCT`：O01 O19 O20 O24。
- `AUDITOR`：O02 O22 readonly。
- `TEACHER`：separate teacher workspace, no owner console。

读权限为 Oxx.read，申请权限为 Oxx.request，审批另有 owner.change.review 与 action scope；角色仅为授权集合，不能用前端角色字符串授权。服务端从认证主体、grant状态、环境、对象范围得出能力。默认 deny；用户身份不能替换为请求传入的 actor_id。教师、用户、客服分别隔离。角色新增及有效期同样走批准流程。权限检查拒绝时返回403且记录最小化审计。

## 威胁与验收
| 威胁 | 控制 | 测试 |
|---|---|---|
| BOLA跨用户访问 | object ownership / scope ACL | 其他用户ID替换必403 |
| 自我升权 | 双人授权、禁止自审 | 同人/同账号审核必拒绝 |
| 过期确认重放 | nonce/版本/hash/TTL/幂等 | 同请求重复不得二次执行 |
| 凭据泄漏 | 密钥引用、只写入口、日志脱敏 | 浏览器响应/导出/trace不含密钥 |
| Prompt injection | 外部内容非可信、AI无审批工具 | 恶意知识源不可提升权限 |
| 管理员误删 | 限定动作、预览与备份 | 无任意SQL和shell；恢复演练 |
| 环境误操作 | 环境绑定会话和目标 | 测试会话操作生产必拒绝 |
| 伪造经营数据 | 数据质量状态、来源、版本 | 数据源断开显示STALE/UNKNOWN |
| 批量导出滥用 | 审批、列白名单、限速、短时链接 | 无权限导出必拒，审计全链 |
| 双扣/双退款 | 域账本不变量、幂等回调 | 重复事件、并发、UNKNOWN对账 |
| 审计篡改 | 追加写入、独立存储/定期摘要 | 业务账号不能修改删除历史审计 |

审计仅记录对象、动作、操作者、原因、请求ID、版本、环境、结果和必要脱敏差异。日志保留期、隐私删除、法定交易保存由正式合规审核确定，不在本文编造固定法律期限。

---

# R3 首批研发指令

先阅读 START_HERE，再解压内嵌原始R2包，核对原有功能和最新源码SHA。R3本批只补控制台，不删改R2任何需求。按47页面差距表及40专项追踪继续推进。优先实现控制台真实纵向切片；视图原型独立，不直接修改已有生产页面。先确认视觉基线及认证边界。新增API和SQL均为候选；在测试库执行迁移及回滚，逐字段确认真实服务数据，使用真实测试证明分权、账本、停用模型、审计和重试。无真实数据展示空/未知；禁止模拟经营数字上生产。每个工作包附commit SHA、测试命令、日志及产物哈希。剩余写操作、35个用户页面、七科全部知识与动画、供应商商业资格、生产部署均不得宣布完成。未经授权不推送GitHub、不触碰生产、不进行真实支付。

---

# 研时 R3 · Batch 01 平台所有者总控工程

这是R3第一批实际交付，不是R3全项目终稿。原R2完整ZIP内嵌，未改动。先读基线审计与47页面差距，再读01总控架构、24个模块规格、权限威胁和候选接口SQL。打开04视觉原型可离线查看8类空间/24个模块、日期筛选、模拟审批。原型不连接数据库或真实平台。其余40专项进度由CSV管理，未完成项明确保留。

推荐顺序：源码审计→产品/视觉验收→权限底座与审批→总览真实读模型→模型停用纵向切片→账本只读→功能开关→逐模块扩展。不得直接部署候选SQL或调用真实支付。