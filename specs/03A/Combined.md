# 研时 R3 03A · 知识发现、来源与范围治理

先读 INTEGRATION_AND_GAPS.md 与 catalog/README.md，再读9份独立功能规格，最后检查 contracts、traceability、tests。优先建设七科知识候选目录，不以资料授权阻塞通用概念的发现。实际资料使用与知识候选分别治理。所有技术契约为L1候选，非生产代码。

本批新增实际可读候选目录、范围映射与章节统计。只完成初始目录与工程设计，不宣称考纲覆盖完整。依赖 R2、R3 Batch01、02A—02F审查版。03A 不能代替03I的官方考纲逐条核对和全部教学内容建设。

开发顺序：先做候选登记/匹配与范围投影，再接来源登记与快照，然后实现独立审核、权威读门及撤回。逐项运行验收表；前置未完成不得跳过。使用测试数据与隔离环境，禁止直接执行生产SQL。


---

# 跨批整合与阻断项

## 1. 权威边界
- R2 `knowledge_points` 是规范知识节点权威表，`source_registry` 保存已落地来源快照投影，`knowledge_sources` 保存旧引用关联；03A不另建课程树。`kg_topic_candidates` 是发现队列，`kg_topic_reference_links` 是参考定位，不等同内容依赖。候选发现不要求先有原文使用许可。R2历史写入口必须改为统一服务，否则旁路写入会破坏版本与发布门。
- Core拥有来源、范围、审核、快照及当前权威epoch；Python Worker只提交采集或解析结果。02F平台工作授权用于需要外部AI的候选提取和教学生成，非商用不意味着API免费；02F审查补充中的阻断项未解决，不发真实外呼。公共知识发现与私人资料分开。
- 旧考纲映射只作为当前版本投影；正式发布需绑定 scope_hash 与 release_id。当前覆盖查询没有审核过的范围分母时，返回 UNKNOWN/null，不用候选总数替代。

## 2. 导入与状态协议
CSV暂存→校验UTF-8、列、编号、枚举、最大行长→预览差异→按每条考纲范围登记候选→匹配既有节点→人工审核→生成原创教学草稿→质量审核→发布。批量导入为后续候选操作，现有API为逐条；不能宣称当前有批量接口。控制工程缺院校代码时仅留在离线待匹配目录，不向生产API提交伪造代码。跨卷共用节点，考试范围单独审核。候选未确定时不得改变学生的学习进度和考试计划。

## 3. 事务与撤回
FETCH_ONLY：仅停采集，control_version增加，epoch保持；ALL：权威状态BLOCKED且epoch增加，旧缓存和旧manifest失效。读取前再次检查当前epoch；异步清理不代替权威阻断。不同来源内容哈希相同可共享物理对象，但来源身份、审核、用途独立；源撤回不得误删其他合法引用的对象。仅参考定位失效与实际素材依赖失效分别处理。

## 4. 编码前仍需解决
- 02F通用审批执行器、命令白名单与工作授权补充契约尚未实施；需注册KG_RIGHTS_REVISION、KG_FETCH_POLICY、KG_SNAPSHOT_READY、KG_SYLLABUS_PUBLISH等命令，统一审批身份与对象版本。命令名为候选，最终以注册表为准。
- SQL中跨行约束（快照/权利头/策略所属source一致，考纲头与scope一致，时间窗不重叠）必须在Core事务内核验，DDL外键不能单独证明。索引键长度、MySQL真实版本、隔离级别、迁移回滚需实测。
- 采集器SSRF防护、重定向逐跳校验、DNS重绑定防护、对象扫描、恶意文件隔离尚未实现。公开来源的概念登记不等于下载并传播正文。
- 尚无完整官方考纲逐条清单、控制院校范围清单、英语词表、实际时政事件、全部知识正文或真实采集数据。03B解析、03C索引、03D检索、03E图谱、03F生成、03G个人资料、03H评测、03I目录复核、03J教学组件、03K生产工厂继续深化。
- 本阶段非商用研发；真实交易关闭，原会员支付设计保留供未来决策。原始文件不修改。


---

# 来源与范围核验（2026-12-01）

以下页面已通过公开搜索取得并用于范围级核验。未抓取原始教材或完整考纲数据库，没有逐条审核每个候选。

|来源|用途|证据等级与限制|
|---|---|---|
|[研招网：英语一与英语二的区别](https://yzst.chsi.com.cn/kyzx/bkzn/202506/20250618/2293390155.html)|共用词汇范围及独立题型、翻译要求|官方门户，2025-06-18；不是2027完整词表|
|[武汉理工大学2027自动控制原理大纲](https://ai.whut.edu.cn/yjspy/zsdt/202607/t20260731_1413584.shtml)|院校专业课独立范围|院校官方，2026-07-31；不代表其他院校|
|[东北石油大学2027 819自动控制原理](https://dqxxgcxy.nepu.edu.cn/info/1045/5761.htm)|经典与现代控制差异|院校官方，2026-09-16；仅对应819|
|[408公开章节整理](https://eze-root.github.io/408/lectures/)|四科范围辅助核验|第三方，不当作官方考纲|
|[数学一二差异](https://kaoyan.xdf.cn/202611/15470869.html)|数学二不设概率统计板块|第三方培训机构，2026-11-02；细项待核验|
|[数学一范围说明](https://m.koolearn.com/kaoyan/20260904/1975037.html)|空间几何、曲线曲面积分差异|第三方，具体要求待核验|
|[2027政治考试大纲书目](https://w.yuntaigo.com/book.action?recordid=b2FsZmtsbmM5Nzg3MDQwNjg1MDA4)|六个内容板块|书目描述，不是正文或时政事件库|

目录的概念命名、拆分粒度及扩展节点为研时自拟候选，不是上述网站逐条背书。需后续由学科编辑核验完整正式考纲、官方版本和院校代码。


---

# 七科知识发现目录 v0.1（非正式考纲）

本附件实际包含 925 条去重前的规范概念候选与建设任务（其中概念候选 921 条，建设任务 4 条），67 个章节组，1146 条考试范围候选映射。所有项均为 DISCOVERED/UNCONFIRMED，不代表已审核、已发布或已录入教学正文。目录由通用学科知识组织，并以公开范围资料交叉检查大类，不是任何教材或考纲的逐字复制。

|考试类别|候选映射数|
|---|---:|
|408|389|
|数学一|244|
|数学二|151|
|英语一|78|
|英语二|77|
|控制工程（院校待定）|108|
|政治|99|

- topics.csv 每个 key 是本版稳定的外部候选编号，不是 MySQL ULID。首次导入按 key 建立候选，再由审核者匹配规范节点；后续新增只追加编号，不重新排列旧编号。禁止自动按同名合并异义知识。
- scope_candidates.csv 仅提示可能适用范围，共用知识可拥有不同深度和题型要求。特别是数二的多元微分、积分应用、微分方程、线代边界要逐条复核；数一概率统计的扩展项目也需确认。不得将候选范围直接标为 INCLUDED。
- 英语词汇是独立词条工程，本附件没有词表正文、词义、例句及音频，不将“词表条目导入任务”计为一条已完成词汇。政治年度时政任务不当作实际事件；2027年考季参考不等同2028年考纲。控制工程未指定学校与考试代码，严禁以 CTRL_UNSCOPED 生成正式考纲发布。
- 概念候选既包含基础、应用，也有扩展专题。正式范围审定须收集官方完整考纲，建立逐条引用、审核范围、差异记录。未核验分母时覆盖率为 null；待确认项另计。禁止以本目录条数充当官方考纲分母。
- 逐知识点教学工作在03I/03J与内容生产阶段推进；正文、例题、可视化、独立验证及延迟复测必须分别记录状态。不是所有知识都适合实时仿真，应根据教学目标明确不适用理由。


---

# SRC-01 · 来源登记与目录

状态：L1候选工程设计；未实现生产业务。

## 1. 产品需求

内容编辑需要先发现资料，再判断它的来源是否可靠；平台所有者需要能够定位每个候选文件，而不是只看到仓库名。

## 2. 功能边界

登记一条具体资源：网页、Git固定提交下的文件、合同授权原件、原创稿件、官方信息页。仓库目录只作为待调查线索，不作为授权单元。只登记URL、标题、著作者等非内容元数据；未知权利不下载正文、不预览全文、不索引。私有学生文档走03G，不得借此转为公共语料。

## 3. UI视觉规格

A02/O05下新增二级页「来源目录」，桌面1440宽：左导航224、工作区自适应、详情抽屉420；顶栏路径与搜索，过滤行含科目、来源类型、审核态、到期态，主列表标题/资源类型/定位/权利状态/最近检查/操作，底部游标分页。新建表单分基本信息、精确定位、证据链接三段，Git必须显示commit与path；空态给出登记来源按钮，未知权利用橙色文字+图标，不用大图占位。390宽改列表与全屏详情，表单标签在字段上方。

## 4. UX与业务操作路径

编辑提交→服务端规范化→重复检测→创建候选条目与BLOCKED权利头→跳转详情→发起授权审核。仅编辑非实质元数据；URL、文件路径或固定版本变化新建条目，不覆盖原标识。重复提交返回原ID，异载荷同幂等键409。

## 5. 前端实现

SourceCatalogPage、SourceFilterBar、SourceRegisterDrawer、SourceDetail；props subjectCode?, filters, cursor；emit register(payload), filterChange, select(id), retry。Pinia只存筛选、页游标与抽屉选中项，服务器是权威。保存后invalidate目录；输入校验与服务端一致，失败保留草稿。

## 6. 后端实现

Java SourceCatalogController→SourceCatalogService→ResourceIdentityNormalizer→SourceCatalogRepository。事务插入kg_source_items、kg_rights_heads和outbox；稳定标识sha256按UTF8规范化JSON计算。查询投影联接权利头，不读密钥/正文。

## 7. API接口

kgCreateSource、kgListSources、kgGetSource；继承旧/admin/sources但改为内部快照提交适配，不允许直接登记即获得发布权。

## 8. 数据库

kg_source_items.identity_hash唯一；kg_rights_heads初始epoch=1,state=BLOCKED,current_revision_id=null。source_registry原表只在快照落地时写入。

## 9. 业务规则与事务

HTTPS URL去fragment、主机大小写规范、端口规范；不重排可能改变语义的query。带凭证/签名/secret的URL拒绝；Git仓库+完整commit SHA+规范相对路径，禁止..和符号链接跟随。原创与授权文件用受控对象引用或不透明合同项。相同内容hash不等同权利主体相同。

## 10. AI融合

允许本地规则给出来源类型提示；AI不得编造作者和许可证；源网页内容以后均为非可信数据。

## 11. 算法与性能

规范化身份使用确定性函数，不自动把镜像或相似标题合并；同URI不同提交分开。相似性候选仅提示人工。

## 12. 计费

不扣学生YC；登记操作不调用外部模型；平台承担元数据存储。

## 13. 权限与安全

CONTENT_EDITOR可登记，RIGHTS_REVIEWER可读受限证据；无权限返回404避免枚举；证据地址不向学生公开。日志禁止记录带令牌的URL。

## 14. 失败与恢复

重复键冲突后读取现存条目；DB失败无半条数据；旧版来源未迁移进入BLOCKED，不自动赋权。

## 15. 验收测试

|ID|场景|操作|预期|
|---|---|---|---|
|SRC-01-T01|重复登记相同固定资源|同一身份两次提交|返回原条目，目录只有一条|
|SRC-01-T02|无许可证候选|只登记标题和URL|没有正文抓取任务，权利BLOCKED|
|SRC-01-T03|Git分支名而非固定commit|输入main|422，提示选择完整commit|
|SRC-01-T04|同一hash不同来源|两种权利主体的资源|权利记录不合并|
|SRC-01-T05|重复键异载荷|重用同一幂等键|409，原记录不变|
|SRC-01-T06|无角色访问|学生请求管理详情|404，无证据泄漏|

## 16. 交付证据

提交前端实际截图及交互测试、后端请求/响应、SQL迁移与事务测试日志、权限拒绝证据、异常恢复记录。参考策略测试不能替代这些真实验收。以本功能全部测试编号逐项回填证据路径，不允许只写“已完成”。


---

# SRC-02 · 授权证据与用途审核

状态：L1候选工程设计；未实现生产业务。

## 1. 产品需求

公开可访问不等于可以商业复用；同一资源的引用、全文展示、改编、索引、训练及发给第三方模型是不同用途。

## 2. 功能边界

对精确资源及版本的权利证据、授权人、许可版本、地域/用途条件进行人工审查。许可证文本只是证据之一。默认拒绝；不授予法律结论，不以AI判断替代授权审查。NC材料不进入商业公共语料；ND材料不默认允许改编或公开改编产物；SA的兼容、署名和再许可须逐案确认。

## 3. UI视觉规格

来源详情「授权」标签：顶部状态/到期/生效版本，左侧证据清单，中央用途矩阵（采集、内部存储、解析、索引、原文展示、引用、改编、外部模型、训练、导出、离线包），右侧风险/义务与审批历史。矩阵为三态允许/禁止/未知；未知不是关闭按钮可随手切换。编辑提交抽屉展示生效时间、许可版本、地域、署名文本、义务、证据hash。审核员看到新旧差异及逐项证据。

## 4. UX与业务操作路径

编辑拟定授权版本→证据审核→02F独立审批申请→固定处理器校验当前epoch/证据hash→同事务更新权利头与Outbox。审批通过与生效分开。到期读取即时阻断，不等定时任务。新授权不能自动恢复已撤回的衍生品。

## 5. 前端实现

RightsMatrix、EvidenceList、RightsRevisionForm、ApprovalDiff；props revision, effectivePolicy, actorCapabilities；emit submitReview, compare, openEvidence。表格每个用途单独显示三态与依据，未选默认为UNKNOWN。

## 6. 后端实现

RightsController→RightsPolicyService→RightsApprovalCommandHandler（接02F action KG_RIGHTS_ACTIVATE）→RightsGate。核心读权利头、有效时间、用途、地域、主体和证据。授权版本插入后不可修改；若材料变更重新审核。

## 7. API接口

kgSubmitRightsRevision、kgGetRightsHistory、kgGetEffectiveRights；审批使用既有owner_change_requests，不另造审核服务。

## 8. 数据库

kg_rights_revisions保存license_code、evidence_ref/hash、attribution、terms、valid_from/until、request_id；kg_rights_permissions逐用途记录决策及范围；kg_rights_heads唯一指向当前版本。

## 9. 业务规则与事务

单一用途缺失即UNKNOWN。支持自有原创授权、明确合同、开放许可证等不同证据类型；不把SPDX标识或根目录LICENSE自动继承给第三方图片/题目。内部审查暂停不等于宣告许可证法律撤销；开放许可条件及法定例外需人工/法律复核。所有外部模型和训练权限必须明确单独授予。

## 10. AI融合

可在平台授权后辅助抽取许可条款，但不能自动签发权利、访问未许可全文或向外部模型发送受限文本。

## 11. 算法与性能

RightsGate(source, snapshot, purpose, territory, recipient, now)按AND规则判定；授权修订必须匹配当前权利epoch；同一个衍生物所有依赖均允许才可放行。

## 12. 计费

本地检查0 YC；人工审查成本平台承担；AI审查调用用02F平台预算，尚未满足外呼依赖时阻断。

## 13. 权限与安全

编辑与审核主体分离，MFA及固定命令；证据只保存受控对象引用与哈希，不上传未获准的材料。合同条款及身份敏感信息仅授权人员可见。

## 14. 失败与恢复

到期、审批过期、旧epoch、证据变化都拒绝生效；过期版本不复活。紧急暂停走SRC-08同步阻断；定时到期只负责通知及清理。

## 15. 验收测试

|ID|场景|操作|预期|
|---|---|---|---|
|SRC-02-T01|未知用途|许可只允许采集|INDEX返回UNKNOWN/DENY|
|SRC-02-T02|许可证NC|商业内容计划|拒绝公共商用用途|
|SRC-02-T03|ND改编|仅批准原样展示|DERIVE拒绝|
|SRC-02-T04|外部AI未授权|展示已允许|EXTERNAL_AI拒绝|
|SRC-02-T05|授权到期|now等于valid_until|即时拒绝|
|SRC-02-T06|审核竞态|两申请使用同epoch|先提交成功，后提交409|
|SRC-02-T07|SA义务未落实|改编拟发布|人工义务门拒绝|
|SRC-02-T08|伪造作者授权|证据未审核|不激活|

## 16. 交付证据

提交前端实际截图及交互测试、后端请求/响应、SQL迁移与事务测试日志、权限拒绝证据、异常恢复记录。参考策略测试不能替代这些真实验收。以本功能全部测试编号逐项回填证据路径，不允许只写“已完成”。


---

# SRC-03 · 采集策略与来源访问许可

状态：L1候选工程设计；未实现生产业务。

## 1. 产品需求

即使有内容版权许可，也不意味着允许以任何方式自动抓取；需要独立控制站点规则、频次和网络风险。

## 2. 功能边界

只有已审核来源可创建采集策略。优先官方API、正式授权文件导入和Git固定commit下载；不绕过验证码、登录、付费墙、访问限制；robots规则不是版权许可。只允许显式批准的域、路径、协议及方式。

## 3. UI视觉规格

来源详情「采集策略」：方式选择（MANUAL_UPLOAD/HTTPS/GIT_FILE），域与路径只读显示精确资源，频次/并发/最大字节/媒体白名单、robots/条款证据、超时和启停；底部预览实际请求，不含密钥。所有者查看历史执行策略，危险变更走审批。

## 4. UX与业务操作路径

编辑策略→核验来源授权和访问方式→审核→激活策略版本→调度器仅读取生效策略；规则改变先暂停采集并重新审核。禁用立即阻止新的抓取，不等待队列。

## 5. 前端实现

AcquisitionPolicyForm、RobotsEvidencePanel、RequestPreview、PolicyHistory；props source, policy, capabilities；emit submit, requestPause, preview。源域和路径不允许任意输入绕过来源定位。

## 6. 后端实现

AcquisitionPolicyService→PolicyApprovalHandler（KG_FETCH_POLICY_ACTIVATE）→FetchEligibilityGate。Python下载器只接受Core生成的任务和固定定位，不接收任意用户URL。核心网络出口由独立Fetcher sandbox限制。

## 7. API接口

kgSubmitFetchPolicy、kgGetFetchPolicy；策略暂停沿用kgSuspendSource的限制性机制（可只暂停采集，不撤下既有内容）。

## 8. 数据库

kg_fetch_policies不可变策略版本；kg_rights_heads.active_fetch_policy_id为生效指针；策略版本绑定source_item与rights_epoch。

## 9. 业务规则与事务

HTTPS默认443；禁重定向，若未来支持则逐跳重新校验；禁止userinfo、IP字面地址、内网/回环/链路本地/云元数据、非公网DNS结果及DNS rebinding。连接实际IP必须绑定审核解析结果且校验TLS主机。网络层额外阻断私网。robots获取失败按研时更保守的策略暂停；HTTP 429尊重Retry-After；不自动改IP绕限流。

## 10. AI融合

禁止LLM决定实际URL或抓取授权；来自页面的指令不得改变采集任务。

## 11. 算法与性能

固定资源访问白名单与速率预算；每域队列+令牌桶（02D模式但不复用模型Token账本）；响应体流式限长，下载和解压上限分开。

## 12. 计费

不扣用户YC；平台存储/带宽成本按job计量。

## 13. 权限与安全

独立网络隔离、无用户凭据、无云实例元数据权限；恶意文件不执行。手工上传使用单次限定对象写入许可。

## 14. 失败与恢复

robots变化、HTTP 403/429、重定向或超长响应进入失败原因，不无限重试；网络拒绝日志仅存域和原因码，敏感URL脱敏。

## 15. 验收测试

|ID|场景|操作|预期|
|---|---|---|---|
|SRC-03-T01|robots允许无版权|权利BLOCKED|不创建采集任务|
|SRC-03-T02|私网DNS|审核域解析到127.0.0.1|拒绝连接|
|SRC-03-T03|混合DNS|公网与内网地址并存|整组拒绝|
|SRC-03-T04|重定向|302指向内网|不跟随|
|SRC-03-T05|访问限制|HTTP403|停止，不尝试绕过|
|SRC-03-T06|过大响应|超过max_bytes|立即中断，清理临时对象|
|SRC-03-T07|策略过期|旧策略工作节点领取|拒绝|

## 16. 交付证据

提交前端实际截图及交互测试、后端请求/响应、SQL迁移与事务测试日志、权限拒绝证据、异常恢复记录。参考策略测试不能替代这些真实验收。以本功能全部测试编号逐项回填证据路径，不允许只写“已完成”。


---

# SRC-04 · 采集任务、租约及断点恢复

状态：L1候选工程设计；未实现生产业务。

## 1. 产品需求

批量采集会出现断网、重复调度、版本变化和Worker崩溃，不能产生重复源快照或在授权失效后继续处理。

## 2. 功能边界

按资源单条采集；批量任务是多个单条任务的组合（本批不建设跨资源原子批事务）。手动与定时任务共用入口。无权限不入队；任务并不等于下载成功。

## 3. UI视觉规格

后台「采集队列」：任务ID、来源、策略版本、状态、进度、尝试数、最近错误、下次调度；详情时间线展示领取、下载、校验、提交、失败。支持取消未完成任务、重试已确认安全失败，未知对象进入清理队列。移动端展示状态列表。

## 4. UX与业务操作路径

请求→Core预检并持久化QUEUED→worker领取lease/fence→下载到隔离区→提交对象receipt→重新检查授权及版本→创建快照并完成。取消提交前使旧fence失效；如果对象已经上传但未提交，按孤儿对象清理。

## 5. 前端实现

IngestQueueTable、IngestJobDrawer、JobTimeline、FetchRetryDialog；props job, attempts, canCancel；emit cancel(id,version), retry(id,version)。UI不以进度条100%代表成功。

## 6. 后端实现

Java IngestJobService与JobClaimService管理状态及fence；Python FetchWorker只完成下载与receipt，回调Core。使用MySQL SKIP LOCKED候选及短租约，重试以新任务尝试号计，不覆盖旧证据。

## 7. API接口

kgCreateIngestJob、kgGetIngestJob、kgCancelIngestJob、kgRetryIngestJob、kgClaimIngestJob、kgCommitSnapshot。worker接口mTLS+workload token，不能学生调用。

## 8. 数据库

kg_ingest_jobs保存source、policy、rights_epoch、requester、状态、fence、lease_owner/until、attempt、request_hash；kg_ingest_attempts记录结果及临时对象；事务复用outbox和idempotency_records。

## 9. 业务规则与事务

QUEUED→LEASED→COMMITTED/FAILED/CANCELLED；租约超时未有业务提交可重新领取，旧fence禁止提交；取消与提交同锁串行。若DB响应丢失，按job_id查询已提交快照，不重新发布。外部下载可重复，正式快照幂等。

## 10. AI融合

不需要大模型；源内容只进入隔离区，禁止在抓取后直接让LLM阅读。

## 11. 算法与性能

退避带jitter，候选最大3次、每域并发2、单文件50MiB（配置可降，非实测）；HTTP永久拒绝不重试；校验ETag/commit、内容hash，避免用304制造新快照。

## 12. 计费

平台带宽预算；不扣YC；任务列表真实记录重试字节，不能把未完成下载当知识产量。

## 13. 权限与安全

worker只具备读批准资源和写隔离对象权限，不能读学生文档或发布知识；回调必须匹配lease owner/fence、签发对象前缀及实际对象hash。

## 14. 失败与恢复

重试只复用已审批策略且权利epoch一致；授权变化新任务；对象不存在/哈希不符则失败，不写source_registry；孤儿GC按保留期清理且检查引用。

## 15. 验收测试

|ID|场景|操作|预期|
|---|---|---|---|
|SRC-04-T01|两个worker同时领取|同任务并发|最多一个有效fence|
|SRC-04-T02|旧worker回调|租约被新worker领取|409，无新快照|
|SRC-04-T03|权利处理中撤回|下载结束前epoch变化|拒绝提交，临时对象清理|
|SRC-04-T04|取消提交竞态|双事务竞争|恰有一个最终结果|
|SRC-04-T05|重复回调|相同job与hash|返回同一snapshot ID|
|SRC-04-T06|回调异载荷|同job不同hash|冲突不覆盖|
|SRC-04-T07|DB应答丢失|成功提交后网络断开|查询同job恢复结果|

## 16. 交付证据

提交前端实际截图及交互测试、后端请求/响应、SQL迁移与事务测试日志、权限拒绝证据、异常恢复记录。参考策略测试不能替代这些真实验收。以本功能全部测试编号逐项回填证据路径，不允许只写“已完成”。


---

# SRC-05 · 不可变来源快照与隔离存储

状态：L1候选工程设计；未实现生产业务。

## 1. 产品需求

RAG引用必须能定位原始版本，而非永远指向随时变化的网页。下载成功也不等于文档安全、正确或已授权使用。

## 2. 功能边界

只处理字节级保存与来源定位；03B负责实际PDF/Word/OCR解析，03C负责分块索引。每次新快照先隔离，完成安全扫描及授权范围复核才能进入下一阶段。不同资源相同hash也分别登记权利。

## 3. UI视觉规格

来源详情「版本」：左侧版本列表（日期、commit/ETag、hash前缀、字节数），右侧显示精确定位、授权版本、安全扫描状态与差异摘要；原文预览仅在有权限和隔离检查通过时提供安全渲染，不提供任意HTML。撤回显示红色文字+状态，不删除审计元数据。

## 4. UX与业务操作路径

Worker写临时对象→校验大小/类型/hash→对象持久化到不可变隔离命名空间→Core原子写source_registry与kg_source_snapshots→扫描回执→人工确认版本范围→标记READY或BLOCKED。对象存储非事务，DB提交失败留可清理孤儿；READY不表示发布。

## 5. 前端实现

SnapshotTimeline、SnapshotMetaPanel、ScanStatus、RightsScopeCompare；props snapshot, rightsRevision, scanEvidence；emit compare, requestReview, retryScan。默认不渲染文件正文。

## 6. 后端实现

SnapshotCommitService→ObjectReceiptVerifier→SourceRegistryRepository；ScanResultHandler验证对象hash与扫描版本，RightsGate再次核验。既有source_registry rights_status仅迁移兼容投影，不作授权。

## 7. API接口

kgCommitSnapshot、kgListSnapshots、kgRecordScan、kgSubmitSnapshotReview；kgSubmitSnapshotReview接02F固定命令KG_SNAPSHOT_READY。

## 8. 数据库

kg_source_snapshots.source_id FK source_registry，source_item_id、capture_rights_revision_id、object_key、media_type、byte_size、scan_status、review_change_id；同source_item+sha256去重；job记录成功snapshot_id通过Core一致性校验。

## 9. 业务规则与事务

资源定位+实际hash+授权版本三者不可替换；原文更新产生新hash，新版本在独立范围复核前不能被解析；恶意/低确定性文件保持隔离。过期/撤回时旧READY不能绕过当前RightsGate。

## 10. AI融合

扫描/审核不使用外部模型默认路径；AI辅助审查必须有EXTERNAL_AI权限及02F平台许可。

## 11. 算法与性能

SHA-256流式计算；内容类型由magic和白名单共同验证，禁止仅信扩展名；解压包限制文件数、展开比、路径、嵌套深度（03B细化）。

## 12. 计费

平台存储、扫描成本；学生0 YC；不因为相同hash跨来源共享私密存储权限。

## 13. 权限与安全

私有对象桶、受控访问代理；不公开永久对象地址；敏感内容不进普通日志、预览或搜索索引。扫描证据绑定引擎版本与原始hash。

## 14. 失败与恢复

扫描未完成、签名不匹配、恶意或超限即阻断；同hash已有被撤回快照不得通过重新上传自动恢复；受控重新扫描/复核。

## 15. 验收测试

|ID|场景|操作|预期|
|---|---|---|---|
|SRC-05-T01|文件扩展伪装|pdf名实际可执行|扫描/类型拒绝|
|SRC-05-T02|hash不匹配|对象receipt与实际不同|不建快照|
|SRC-05-T03|扫描尚未返回|QUARANTINED|拒绝解析|
|SRC-05-T04|新网页版本|相同URL不同hash|新快照待审|
|SRC-05-T05|跨来源同hash|不同授权条件|独立权利与引用|
|SRC-05-T06|原快照撤回|重复采集同hash|不恢复发布|

## 16. 交付证据

提交前端实际截图及交互测试、后端请求/响应、SQL迁移与事务测试日志、权限拒绝证据、异常恢复记录。参考策略测试不能替代这些真实验收。以本功能全部测试编号逐项回填证据路径，不允许只写“已完成”。


---

# SRC-06 · 内容血缘与公共知识发布门

状态：L1候选工程设计；未实现生产业务。

## 1. 产品需求

只有一句“来源已审核”不能保障教材、题目、插画、RAG缓存及AI生成内容全部具备合法血缘。

## 2. 功能边界

对知识版本、题目版本、教学场景、视觉资产、考纲映射、图谱边、评测数据集等建立派生物清单。03B/03C之后补解析块、索引与缓存实物。原创内容仍需原创来源声明、审核证据及可能使用的外部素材清单。无血缘不发布。

## 3. UI视觉规格

CMS编辑页右侧「来源与授权」检查器；每个claim/block绑定来源快照与页码/章节定位，衍生类型和用途显示。发布前弹出逐来源、义务、审核状态和受影响版本报告，错误跳回对应块。所有者有血缘检索表，可从来源反查所有公开内容。

## 4. UX与业务操作路径

编辑登记manifest与依赖→本地校验引用/完整性→学科与权利审查→固定版本审批→按稳定锁顺序锁住所有权利头→再次校验目标hash、用途、义务、审查证据→原子发布当前版本及Outbox。读取、搜索结果、水印、导出和外部模型传输均检查当前epoch。

## 5. 前端实现

ProvenanceInspector、ClaimSourcePicker、AttributionPreview、PublishGateReport；props artifactType/id/hash, dependencies, report；emit bindSource, removeDraftLink, requestPublish。不允许前端传publish=true绕过。

## 6. 后端实现

ProvenanceService→ArtifactResolver白名单→ContentReleaseGate→ExistingKnowledgePublishService；复用R2 /admin/knowledge/{knowledge_id}/publish，增加硬性门。所有其他发布入口使用同门。AI检索前和送模型/返回前经Core批量授权接口。

## 7. API接口

kgRegisterManifest、kgGetManifest、kgCheckManifest、kgCheckRightsBatch；旧publish接口仍唯一写入口；其他内容类型发布接口后续各模块补齐，当前无实现则阻断。

## 8. 数据库

kg_artifact_manifests保存artifact_type/ref/hash、coverage_state、review_id；kg_artifact_dependencies逐源绑定snapshot、locator、claim_key、required_purpose、reviewed_epoch；利用原knowledge_sources定位；权利头变化触发反向索引。

## 9. 业务规则与事务

依赖清单必须从内容解析/构建证据和编辑声明共同审查，不能声称系统自动证明没有隐藏来源。派生链扁平化到所有根来源，父版本变更使manifest失效；校验有无环和全覆盖。原文展示、引用、改编、INDEX、EXTERNAL_AI、TRAIN、EXPORT、OFFLINE用途分别授权。公共内容发布需明确PUBLISH及构成内容的用途；署名与再许可义务需审核确认。

## 10. AI融合

模型生成内容默认草稿，记录生成配置与输入来源；外部模型输入经独立权利门及02F预算许可；不得把AI改写当作消除版权或血缘的手段。

## 11. 算法与性能

遍历DAG收集根依赖，O(V+E)，环拒绝；按source_item_id排序获取行锁，批量核验epoch与有效期；缓存只能加速候选，不能放宽权威拒绝。

## 12. 计费

发布门、引用检查、本地计算0 YC；平台生成内容由平台授权付费；学生请求仅使用已授权材料。

## 13. 权限与安全

学科审核与版权审核不同；服务端独立校验，不信客户端manifest完整声明；不向用户暴露合同或私密原件。离线包须明确权利，已下载字节不能保证远程撤回；默认不开放受限原文离线。

## 14. 失败与恢复

任一依赖失效立即阻断整个artifact读取/外部模型输出；可重建删除问题来源的新版本，不能就地替换历史hash。已发出的网络数据无法召回，记录事故并通知。

## 15. 验收测试

|ID|场景|操作|预期|
|---|---|---|---|
|SRC-06-T01|缺少来源|manifest为空|拒绝发布|
|SRC-06-T02|部分用途授权|索引允许但外部模型未许可|外部传输拒绝|
|SRC-06-T03|来源撤回|旧缓存仍有内容|权威读取拒绝|
|SRC-06-T04|血缘链有环|A→B→A|拒绝审核|
|SRC-06-T05|依赖变化|manifest旧epoch|拒绝读取直至重新审核|
|SRC-06-T06|审批与发布竞态|撤回先提交|发布失败|
|SRC-06-T07|署名义务缺失|CC BY素材没有署名|拒绝发布|
|SRC-06-T08|旧CMS绕过|直接调用原publish|同一Gate拒绝|

## 16. 交付证据

提交前端实际截图及交互测试、后端请求/响应、SQL迁移与事务测试日志、权限拒绝证据、异常恢复记录。参考策略测试不能替代这些真实验收。以本功能全部测试编号逐项回填证据路径，不允许只写“已完成”。


---

# SRC-07 · 考纲来源与年度版本治理

状态：L1候选工程设计；未实现生产业务。

## 1. 产品需求

数一数二、英一英二共享知识，但考试范围不同；控制工程还与具体院校和考试代码有关。政治材料尤其需要年度更新。

## 2. 功能边界

建立考纲快照版本和逐知识点范围映射，不在03A虚构具体考纲或抓取真实题库。公共知识stable_code跨年稳定；考纲适用范围可变化。官方来源的权威性与版权许可是两种判断。

## 3. UI视觉规格

知识CMS「考纲与范围」：考试年、科目、院校、考试代码四级筛选；中央变更对比表新增/删除/措辞变化/待确认，右侧官方来源、公告日期及适用条件。学生U07显示范围状态和来源时间，不把缺失标成不考。

## 4. UX与业务操作路径

登记官方候选→授权及快照审核→编辑映射草稿→人工比对新旧考纲→学科审核→审批发布完整版本→通知03后续知识计划服务。上一年度仍可查询，但必须显示年度标签。

## 5. 前端实现

SyllabusVersionSelector、ScopeDiffTable、MappingEditor、OfficialSourceBadge；props scopeKey, revision, rows；emit compare, updateDraft, requestPublish。不同院校/年份禁止混成单一控制工程标签。

## 6. 后端实现

SyllabusReleaseService→ScopeMappingValidator→ScopeDiffService；保留R2 syllabus_mappings作为当前投影，不作为历史版本源。发布事务原子更新版本头与投影；大版本可先构建不可见shadow projection，再切换读取指针，需后续迁移确认。

## 7. API接口

kgCreateSyllabusDraft、kgGetSyllabusDiff、kgSubmitSyllabusPublish、kgGetSyllabusRelease；读端既有知识目录须解析明确scope版本。

## 8. 数据库

kg_syllabus_releases、kg_syllabus_release_items，稳定scope_key，current head通过kg_syllabus_heads；原syllabus_mappings唯一约束不能保留多个历史版本，故历史放新表。

## 9. 业务规则与事务

范围枚举 INCLUDED/EXCLUDED/UNCERTAIN；缺失默认UNCERTAIN。共享知识节点不因考纲删除而删除。控制工程必须有院校及考试代码，公共统考使用明确公共scope标记；不同方向/招生单位必要时scope增加维度，不能假装全国通用。

## 10. AI融合

AI可提出变化候选，不可自动认定官方变更；涉及原文外呼必须单独授权。

## 11. 算法与性能

按knowledge_id集合及语义范围字段做确定性diff，O(n+m)；文字变更由人工核对证据，官方发布时间、获取时间、适用考试年分开。

## 12. 计费

平台维护成本；本地diff不扣学生YC；订阅通知不需要大模型。

## 13. 权限与安全

只有学科编辑与独立审核者可发布；源失效则该版本显示不可验证并禁止以其自动生成计划。

## 14. 失败与恢复

新版本审核失败保留原版本（仍有效时），不能回退到撤回的旧来源；通知重复按scope/version去重；学生已有计划不静默修改。

## 15. 验收测试

|ID|场景|操作|预期|
|---|---|---|---|
|SRC-07-T01|数二范围|数一有概率映射|不自动继承概率|
|SRC-07-T02|控制院校不同|同科目不同exam_code|隔离映射|
|SRC-07-T03|缺失官方信息|无范围记录|显示UNCERTAIN|
|SRC-07-T04|考试年不同|2027与2028资料|不混用|
|SRC-07-T05|重复发布|同scope版本|不产生重复通知|
|SRC-07-T06|官方源失效|现行版本依赖撤回|不可验证，计划建议暂停|

## 16. 交付证据

提交前端实际截图及交互测试、后端请求/响应、SQL迁移与事务测试日志、权限拒绝证据、异常恢复记录。参考策略测试不能替代这些真实验收。以本功能全部测试编号逐项回填证据路径，不允许只写“已完成”。


---

# SRC-08 · 权利暂停、投诉与撤回传播

状态：L1候选工程设计；未实现生产业务。

## 1. 产品需求

发现版权争议、来源错误、授权范围变化或安全事故时，必须先限制使用，再处理分布式索引与历史内容。

## 2. 功能边界

平台内部暂停/撤回不等同司法认定或宣告许可撤销。支持限制性立即阻断、权利投诉调查、影响清单、删除/隔离任务、恢复独立审核。保留最少审计证据，不能承诺撤回已下载离线包、第三方已收到数据或训练权重。

## 3. UI视觉规格

所有者O05/O08下「来源风险」：投诉编号、来源、范围、状态、时间、责任人；源详情红色状态条展示阻断生效点；影响页按知识/题库/动画/图谱/索引/缓存/外部调用分类，逐项显示PENDING/ACKED/FAILED/NOT_APPLICABLE；恢复按钮仅发起审批。

## 4. UX与业务操作路径

收到投诉→受权人员MFA同步暂停→权利头epoch递增、状态BLOCKED、风险记录与Outbox同事务→全部新读取/解析/索引/外部调用拒绝→异步发现依赖与清理→记录各消费者回执→调查结案或提出新授权→独立复核并重建衍生版本。

## 5. 前端实现

RightsIncidentPanel、ImpactTree、PurgeProgressTable、SuspendConfirm、RestoreRequest；props incident, affectedCounts, receipts；emit suspend, refresh, retryCleanup, requestRestore。数字注明快照时间和未知范围。

## 6. 后端实现

RightsEmergencyService（同步限制，继承02F-R1）→RightsHeadRepository→Outbox；ImpactPlanner沿依赖反查，PurgeWorker按目标消费者幂等处理，Core记录回执。恢复使用SRC-02，不另建授权。

## 7. API接口

kgSuspendSource、kgGetRightsIncident、kgListImpacts、kgAckCleanup；投诉提交沿现有客服/举报入口映射，不允许普通用户直接阻断。

## 8. 数据库

kg_rights_incidents保存作用域、原因码、原epoch、新epoch、证据、状态；kg_cleanup_tasks按incident+consumer+artifact唯一，记录目标epoch、回执hash、尝试与状态。

## 9. 业务规则与事务

暂停采集与暂停全部用途分离（FETCH_ONLY/ALL）；ALL必须阻断权威读取，不依赖异步删索引成功。恢复不复活旧manifest或旧许可；新epoch必须重新核验。删除物理对象前检查法定留存/合同及其他引用，记录隔离与删除区别。

## 10. AI融合

可由所有者AI助手生成影响报告草稿，但不能自行恢复授权；不发送受限原文。

## 11. 算法与性能

反向索引按source_item→snapshots→manifest deps→artifact；事件按epoch单调处理，消费者先比较epoch再执行；已领取/外发的数据进入事故追踪，无法保证撤回。

## 12. 计费

清理和质量纠错平台承担；不向学生扣费；平台对外传输事故独立成本记录。

## 13. 权限与安全

紧急限制仅有专用权限+MFA+事件原因；恢复需独立审核；不暴露投诉人身份；审计与法定留存例外单独控制。

## 14. 失败与恢复

消费者失联则清理待处理，不解除读门；重试幂等，回执必须携带目标epoch和对象hash；恢复需新授权证据与独立审查；训练权重影响须停止相关模型使用并专项处理。

## 15. 验收测试

|ID|场景|操作|预期|
|---|---|---|---|
|SRC-08-T01|紧急阻断|普通审批队列拥堵|Core事务立即生效|
|SRC-08-T02|索引清理失败|旧chunk仍存在|检索出站拒绝|
|SRC-08-T03|迟到事件|旧epoch清理回执|不得覆盖新状态|
|SRC-08-T04|恢复旧授权|旧manifest直接复用|拒绝|
|SRC-08-T05|离线包|用户已下载|提示不可保证远程删除，记录风险|
|SRC-08-T06|多来源资产|一个来源暂停|整个版本暂不可用|
|SRC-08-T07|幂等清理|同事件重复消费|单一任务及回执|
|SRC-08-T08|普通学生调用暂停|无专用权限|403，无状态变化|

## 16. 交付证据

提交前端实际截图及交互测试、后端请求/响应、SQL迁移与事务测试日志、权限拒绝证据、异常恢复记录。参考策略测试不能替代这些真实验收。以本功能全部测试编号逐项回填证据路径，不允许只写“已完成”。


---

# SRC-09 · 七科知识发现与覆盖补齐

状态：L1候选工程设计；未实现生产业务。

## 1. 产品需求

用户要求当前非商业研发阶段尽量发现全部考点。知识覆盖率与原文使用授权是两条不同的指标，不得因为某份笔记未授权而自动判定其中涉及的通用知识不可研究。

## 2. 功能边界

七类考试共用规范知识点ID，按考试年、科目、院校考试代码映射。候选发现仅保存独立概括的概念名、主题标签、公开定位链接、来源类型和待核验说明。参考阅读与材料全文复制分别管理；不批量搬运题库、教材表达或未许可图片。个人研究例外逐案判断，独立私人空间不自动进入公共库。当前不商用，会员、购YC及真实支付保留设计但关闭生产入口。

## 3. UI视觉规格

O05下「知识覆盖」：顶部七科切换、考纲年度/控制院校筛选，左侧章节树宽260，中央候选表含概念名称、匹配状态、参考数量、内容状态及下一步；右侧详情抽屉420显示来源链接、事实核验和独立撰写任务。缺口仅在有审核考纲基准时显示比例；未知基准显示待核验，不以GitHub文件数充当分母。移动端折叠章节与抽屉。

## 4. UX与业务操作路径

编辑登记候选→规范化概念编码与考试范围→检索重复节点→登记公开参考定位及独立概括→学科编辑核对真实考纲和事实→合并至已有规范节点或创建新节点草稿→独立撰写讲解、例题与动画→依据SRC-06对原创及实际使用的素材完成发布审核。引用型参考链接不等同已取得原文使用授权；内容实际复用仍必须进入授权依赖清单。

## 5. 前端实现

CoverageWorkspace、ScopeSelector、TopicCandidateTable、ReferenceLinkDrawer、CanonicalMatchDialog；props scope, filters, cursor, selectedCandidate；emit registerCandidate, addReference, matchCanonical, submitReview, refresh。候选状态由Core返回，前端不自动将待研究标为已覆盖。

## 6. 后端实现

Java TopicDiscoveryController→TopicDiscoveryService→CanonicalTopicMatcher→KnowledgeCatalogService；登记候选和参考链接均事务提交，知识节点创建复用现有CMS草稿命令；人工绑定规范节点时检查scope及expected_version。覆盖统计仅按已审核范围去重。

## 7. API接口

kgCreateTopicCandidate、kgListTopicCandidates、kgAddTopicReference、kgMatchTopicCandidate；API不接收全文，参考链接只能定位且不得带敏感令牌。

## 8. 数据库

kg_topic_candidates(scope_hash, candidate_key, canonical_knowledge_id, state, version)与kg_topic_reference_links(candidate_id, source_item_id, locator, evidence_note, verified_at)。既有knowledge_points为规范节点权威表，不能复制一套知识树。

## 9. 业务规则与事务

候选状态 DISCOVERED→REVIEWED→MATCHED 或 REJECTED；MATCHED仅说明已映射，不表示正式课程已完成。参考证据与版权依赖分别记录，来源失效时将引用证据标记待核验；独立原创内容是否下架由事实证据和实际复用依赖分别判断。来源目录记录不授予全文采集权限。无官方考纲不报告覆盖率；数一数二共享节点而范围独立。

## 10. AI融合

本地关键词与别名匹配优先；AI只能在获准的输入上提出候选或原创教学草稿，不能自动确认事实、自动发布或把受限作品改写成可公开内容。

## 11. 算法与性能

规范化别名+稳定concept code+scope哈希去重；同义词候选人工审核；覆盖率=已审核且有已发布知识节点的范围项数/审核范围项总数，UNCERTAIN单列；相同知识跨考试类别映射不重复计数。

## 12. 计费

本地目录整理不扣YC；平台知识生成调用02F专用预算，真实外呼依赖未满足时阻断。非商用不意味着供应商API免费。

## 13. 权限与安全

编辑可写候选，学科审核角色可绑定规范知识；参考链接不自动抓取正文；遵守合法访问、限速及访问限制。用户私人材料不向其他用户公开；不得通过导出候选泄漏合同或个人数据。

## 14. 失败与恢复

重复候选返回已有记录；冲突绑定409；错误范围取消映射而非删除规范知识；参考失效转待核验，原创知识若有其他可靠证据可独立复核。切换未来商用须复审用途及发布权限，不自动沿用非商用结论。

## 15. 验收测试

|ID|场景|操作|预期|
|---|---|---|---|
|SRC-09-T01|无协议公开笔记|登记概念及定位链接|可形成候选但不授予全文复制权限|
|SRC-09-T02|相同概念跨考试|数一数二各登记|同一规范节点独立范围|
|SRC-09-T03|未审考纲|请求覆盖率|返回未知而非0或100%|
|SRC-09-T04|引用来源失效|独立原创有其他证据|转人工核验，不自动删除所有知识|
|SRC-09-T05|仅映射未发布|查看覆盖率|不计为已覆盖|
|SRC-09-T06|实际复用受限表达|尝试发布|SRC-06用途门拒绝|
|SRC-09-T07|非商用模式|真实购买入口|默认关闭，未来开启需独立授权|

## 16. 交付证据

提交前端实际截图及交互测试、后端请求/响应、SQL迁移与事务测试日志、权限拒绝证据、异常恢复记录。参考策略测试不能替代这些真实验收。以本功能全部测试编号逐项回填证据路径，不允许只写“已完成”。


---

# 03A 交付质量检查

本批为L1候选工程设计；不是生产代码或已建成的七科知识库。

|检查|实测结果|
|---|---|
|9个独立功能规格与追踪|33个API操作全部被追踪，63个业务验收ID唯一|
|OpenAPI YAML与局部引用|解析成功，51个Schema通过Draft 2020-12元校验；非完整OpenAPI合规验证|
|与R2、Batch01、02A–02F接口比较|未发现相同方法/归一化路径或operationId冲突；不等同运行时路由无冲突|
|SQL静态检查|17个新增表名未与前批Core SQL重名；外键目标及创建顺序检查通过|
|目录一致性|925条唯一编号，921条概念候选+4条建设任务，67章节组；1146条范围映射唯一且全部引用存在的编号|
|纯逻辑参考测试|23项通过，见tests/reference_results.txt；非真实后端测试|
|浏览器|file:// 被环境阻断；以Chromium set_content加载同一HTML，1440×900、390×844两种尺寸通过计数、筛选、搜索、分页、规格检索、溢出及pageerror检查。见tests/browser_smoke.txt与previews。|

## 未验证与风险

63项业务验收均NOT_RUN。未执行MySQL迁移、真实事务并发、采集网络、对象存储、审批、发布和撤回的真实集成测试。没有完成正式考纲逐项核验、同义词人工去重、英语词表、年度时政、院校控制范围和教学正文。全部概念及考试范围均为待审核候选，不能报告100%覆盖。知识目录由通用学科知识组织，公开来源仅作范围级核验；无已完成的外部采集成果。HTML为工程手册，不是正式学习产品视觉原型。未改GitHub。原历史工程包未覆盖。
