# R3 03B · 资料解析与知识提取

阅读顺序：INTEGRATION.md → features/PAR-01…10 → contracts/openapi.yaml、core_additive.sql → traceability.csv、tests/acceptance.csv → reference/README.md 与 DELIVERY_QA.md。

继承R2、02A–02F审查版、03A。03A负责发现、来源及考纲；03B只负责资料解析与候选证据。03C负责分块和索引。所有生产契约仍为L1；参考脚本仅在合成样本运行通过。不得将解析结果直接发布为标准知识。

正式开发首个纵向切片：已授权的数字PDF快照→预检→队列→逐页解析→复核→知识候选→交接→撤回验证。再扩展Word、Markdown、网页、图像、公式和复杂表格。先实现本地路径，02F依赖解决前不调用外部AI。


---

# 跨批整合、状态、事务与阻断项

## 数据所有权与接口
R2 documents仍是个人资料权威身份，03A kg_source_snapshots是公共来源快照。parse_preflights绑定且仅绑定其一，不直接接受客户端对象键；PRIVATE绑定documents.version、sha256与不可变对象引用。R2没有个人历史对象快照表：若存储未保证不可变版本，禁止创建解析作业。03G必须补齐个人版本保留、ACL epoch与删除传播，不得依赖文件名。私人版本epoch需要权威单调控制，目前未实现。03A当前权威epoch与用途检查不得旁路；公开通用知识候选发现仍不受具体原文授权阻断。

Core拥有解析job、unit、revision、block、candidate及handoff权威数据。Python worker只处理对象和提交受控manifest；不直接跨库写表。profile登记由部署迁移或后续审批命令完成，暂无完整后台配置CRUD。内网用mTLS+短期工作负载身份，scope绑定任务，不能只相信TLS连接。未实现的02F审批与外呼依赖继续阻断生产外部AI。

## 状态及流程
job QUEUED→RUNNING→REVIEW→HANDED_OFF；失败到FAILED，可重试指定失败单元；CANCEL_REQUESTED→CANCELLED，撤回到BLOCKED。unit QUEUED→LEASED→DONE/FAILED/CANCELLED；到期旧租约无权提交，重试fence递增。job锁→unit锁→检查source epoch；所有操作采用统一锁顺序，撤回锁冲突时需要重新验证epoch。终态提交和Outbox同事务，通知幂等。job创建时生成冻结的unit计划；未知时先探测，未冻结不报告百分比。已完成单元不可重写，重解析创建新job。

unit commit的stagedObjectRef为服务端签发的临时上传引用（不得客户端任意路径）；Core校验真实hash、大小、Block schema、单元身份和fence。DONE必须有完整manifest；FAILED可提交小型错误证据，不作为成功单元。源对象在DB提交前不可更换；崩溃后孤儿对象经保留期清理；引用对象先核验活跃依赖。外部任务的UNKNOWN在02F对账完成前不得重试；03B本地任务才允许普通重试。

## 文档IR与定位
Block按revision内ordinal唯一；reference hash为本地Python canonical json，生产选定跨语言canonical方式（例如RFC8785兼容测试），不可把未统一编码当等价哈希。PDF locator为未旋转CropBox坐标pt，page从0开始；UI用旋转及缩放矩阵，阅读次序字段ordinal独立。DOCX定位part+body_index；HTML当前候选定位为清洗后element_index+固定解析器版本，生产需补原DOM路径映射；Markdown行区间0-based、end exclusive；Unicode证据span使用code point，JS UTF-16需转换。PDF复杂多栏、公式符号、图示及DOCX合并表格需额外定位结构，当前Schema基础版不支持所有复合定位（例如跨页表格cell证据）；正式支持前禁止声称已恢复。图像预处理变换、细粒度OCR token、OMML转换原始证据及复杂表格cell定位扩展仍需后续契约评审。

编辑为追加不可变revision、重新校验hash及复核状态，不能原地修改旧块。EditRequest内replacement的hash/ordinal/locator由服务重新计算并校验，不能信任客户端；不得修改源定位来伪造证据。审核流程在公共CMS走02F动作注册（PARSE_HANDOFF候选），PRIVATE本人确认；严重缺失不得交接。候选review只登记03A候选或匹配，不能直接改变knowledge_points权威内容。跨revision evidence必须拒绝；新旧目录映射保存独立历史。

## 与03C索引对接
Handoff scope_hash = 规范化的来源逻辑身份+解析profile用途族（不含版本）；同scope只有一个活动头。指针更新需CAS并同时写事件 ParseRevisionReady {scopeHash, revisionId, manifestHash, sourceEpoch, version}，后续索引事件含同一版本。索引worker仅消费READY且当前有效的版本；每次读取再次校验权威权限。源撤回不等缓存清理完成才阻断；旧来源、旧版本、已删除资料拒绝。事件消费者采用R2 outbox/inbox；本批未实现生产事件注册与删除传播。

## 关键未完成
1. 03A来源权限、03G个人版本及02F审批尚需真实实现；本批不能绕开。
2. API只包含解析工作流，尚缺分页稳定快照、profile配置CRUD、独立审批读接口、批量审核及专门OCR rerun接口；PAR-06/07/08的UI交互目前仅设计，复杂定位和质量标注需扩展，不能宣称接口已全部覆盖。
3. SQL外键不能证明跨行身份一致、lease过期、版本CAS或证据区间；需MySQL事务集成测试、锁顺序审计、真实对象存储原子可见性与故障注入。
4. 参考脚本不加固，不接不可信输入；没有实际OCR、多栏、合并表格、公式识别、模型提取或正式考纲覆盖。03B不改变03A的921概念候选与1146范围映射。


---

# 研究依据及选型边界

- PyMuPDF 官方文本提取文档：https://pymupdf.readthedocs.io/en/latest/recipes-text.html 。原生PDF文本与坐标可提取，但阅读顺序不保证正确；03B采用原生优先、复杂版面单独复核。实际参考环境 PyMuPDF 1.26.7，仅在合成样本测试。
- PaddleOCR PP-StructureV3 官方使用文档：https://www.paddleocr.ai/latest/en/version3.x/pipeline_usage/PP-StructureV3.html 。提供版面、表格、公式等候选处理能力；03B不采用其官方分数作为研时准确率，未下载权重或运行OCR。
- python-docx、markdown-it-py、BeautifulSoup、Pillow 为本地参考依赖；版本见 reference/requirements.txt。选型以可复现输入输出为主，正式选型需对中文、数学公式、复杂表格实测。

来源为官方技术资料及本地实验。七科正式知识内容不在本批自动生成或核验。


---

# PAR-01 · 统一资料接入与解析预检

## 1 产品目标与用户
识别真实文件格式，避免把上传成功等同可解析；公共来源绑定03A快照，私人文件绑定R2 documents 当前版本。。使用场景：U14 PDF伴读、U13资料；O05内容CMS。

## 2 功能边界
接收已登记且扫描通过的对象引用，不接收客户端任意URL、路径或对象键；支持PDF、DOCX、HTML、Markdown、PNG/JPEG；DOC/加密文件/压缩包作为不支持或待人工处理，不静默转换。

## 3 UI视觉与布局
资料列表行显示格式、大小、来源版本、扫描状态；打开PreflightDrawer，左侧原始信息、右侧页数及策略建议，主按钮仅在预检通过时可用。移动端改为全屏表单；不展示原始存储地址。

## 4 UX与前端组件
PreflightDrawer {input: InputRef} → requestPreflight(input,profileVersion); result: PreflightResult；confirmParse(preflightId,expectedEpoch)。状态 idle/loading/eligible/blocked/expired/error；403隐藏详情，409重新预检。

## 5 后端服务与职责
Core ParseInputService 通过公共/私人两个适配器读取权威对象；校验来源状态、目的、当前版本和ACL；对象服务计算SHA256、magic MIME及大小；返回短时预检记录。Worker仅凭作业身份读取受限对象。

## 6 API接口
POST /parse/preflights; POST /parse/jobs。字段及错误响应见 contracts/openapi.yaml。

## 7 数据库与数据所有权
parse_preflights, parse_jobs。Core权威写入，Python受控提交；表结构见SQL。

## 8 事务、状态及幂等
预检锁定来源身份+sha+epoch+profile；创建作业在同一事务内重新校验预检，写入Outbox；同一请求键不同参数返回409；预检过期不得复用。

## 9 算法与处理策略
格式路由使用magic bytes、容器成员检查，扩展名仅提示。文件大小、页数、解压膨胀、像素数、运行时上限按profile版本记录。默认本地0外部YC；不自动上传外部OCR。

## 10 AI融合与费用
默认本地解析；仅明确需要模型推理的候选流程才走02F平台授权/预算/出站许可。私人资料的外部处理必须单独授权。 不依赖大模型即可完成本功能的基础路径。

## 11 安全、异常与恢复
服务端限制对象访问，禁止路径穿越、远程关系、Zip bomb、外部网络；不信任扩展名；不允许所有者读取无授权私人文件。

## 12 验收用例
- PAR-01-T01：合法PDF成功；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-01-T02：扩展名伪装拒绝；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-01-T03：快照epoch变化拒绝；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-01-T04：跨用户引用403；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-01-T05：文件过大返回413；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-01-T06：同请求重复仅一个作业。；测试环境执行，记录请求、结果和相关持久化证据。

## 13 交付证据与阶段
L1候选设计；正式代码需提供真实页面截图、API回执、SQL事务记录、错误回归及CI测试。参考解析器仅覆盖指定样板，不替代生产验收。


---

# PAR-02 · 解析任务调度、断点与失败恢复

## 1 产品目标与用户
支持几千页批量资料而不阻塞HTTP，并能定位解析失败的页。。使用场景：O05知识生产任务、U14资料进度。

## 2 功能边界
只管理解析，不重建03A采集任务或02D外呼队列；同一个来源可有多个解析profile版本；本地解析可重试，外部调用未知不得盲重试。

## 3 UI视觉与布局
JobMonitor 显示预检、排队、解析、复核及发布进度；总单元未知时显示不定进度，按页状态展示错误；取消与重试按钮分离。

## 4 UX与前端组件
JobMonitor {jobId}; useJobPoll(etag, cursor); cancel(expectedVersion), retry(failedUnitIds,expectedVersion); 错误详情只含安全错误码；刷新恢复状态。

## 5 后端服务与职责
Core ParseJobService 事务创建任务/单元；Worker claim/heartbeat/stage 按unit租约及fence；Core验证manifest再commit。对象先临时写入，DB提交后可读；孤儿对象由GC按保留期清理。

## 6 API接口
GET /parse/jobs/{jobId}; POST /parse/jobs/{jobId}/cancel; POST /parse/jobs/{jobId}/retry; POST /internal/parse/units/claim; POST /internal/parse/units/{unitId}/heartbeat; POST /internal/parse/units/{unitId}/commit。字段及错误响应见 contracts/openapi.yaml。

## 7 数据库与数据所有权
parse_jobs, parse_units, parse_revisions。Core权威写入，Python受控提交；表结构见SQL。

## 8 事务、状态及幂等
claim用短事务SELECT FOR UPDATE SKIP LOCKED，递增fence；lease到期旧worker禁止提交；同fence+hash重复返回已有回执，冲突409；取消先设置cancel_requested，运行单元协作退出；不发布半成品。

## 9 算法与处理策略
按页/章节分单元；大文件分页读取，指数退避+抖动，候选上限3次；失败分为输入永久错误、资源临时错误、待人工复核、外部费用UNKNOWN。进度=终态单元/已计划单元，计划冻结后才计算。

## 10 AI融合与费用
默认本地解析；仅明确需要模型推理的候选流程才走02F平台授权/预算/出站许可。私人资料的外部处理必须单独授权。 不依赖大模型即可完成本功能的基础路径。

## 11 安全、异常与恢复
服务身份绑定job/unit；限时对象URL；不写用户账本；外部模型必须走02F许可且当前阻断未解决时不调用。

## 12 验收用例
- PAR-02-T01：重复claim互斥；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-02-T02：过期fence拒绝；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-02-T03：commit重复幂等；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-02-T04：取消后禁止新claim；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-02-T05：单页失败可重试；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-02-T06：未知费用转对账。；测试环境执行，记录请求、结果和相关持久化证据。

## 13 交付证据与阶段
L1候选设计；正式代码需提供真实页面截图、API回执、SQL事务记录、错误回归及CI测试。参考解析器仅覆盖指定样板，不替代生产验收。


---

# PAR-03 · PDF原生解析与页面定位

## 1 产品目标与用户
可从定义、公式、例题跳回原始页及区域；不把版面错序当作正确内容。。使用场景：U14 PDF伴读、O05解析审阅。

## 2 功能边界
数字PDF优先提取文本和坐标；扫描页走PAR-06；多栏、跨页表格、旋转页、公式及注释均保留原始区域并复核；不运行PDF JavaScript、附件或外链。

## 3 UI视觉与布局
DocumentReviewWorkbench：左页缩略图、中间原页与可点击矩形、右侧结构化块；支持双向跳转、页码、缩放、旋转、键盘导航。阅读正文与原页分别滚动。

## 4 UX与前端组件
PdfPageView {revisionId,pageNo,boxes}; onSelectBlock(blockId); BBoxOverlay用原页pt→归一化→显示坐标，缩放与旋转统一矩阵；解析页不可用显示原因，不伪造正文。

## 5 后端服务与职责
Python PdfAdapter 用PyMuPDF候选提取rawdict/words、字体和bbox；保留页宽高、旋转和裁剪信息；LayoutResolver判定列、标题、脚注和跨页关系；疑难页回退视觉解析候选。

## 6 API接口
通过unit提交统一Block；GET /parse/revisions/{revisionId}/blocks; GET /parse/revisions/{revisionId}/preview。字段及错误响应见 contracts/openapi.yaml。

## 7 数据库与数据所有权
parse_units, parse_revisions, parse_blocks。Core权威写入，Python受控提交；表结构见SQL。

## 8 事务、状态及幂等
每个文本块带原始坐标、页索引0-based与展示页码1-based；顺序独立字段；重复页眉只标角色不删除证据；版本改变定位不自动沿用。

## 9 算法与处理策略
原生文本密度、替换字符比例、图像覆盖、重叠和栏间间隙组合判定；不可仅按y/x排序推定复杂版面；扫描页标 NEEDS_OCR。参考实现仅验证简单单栏。

## 10 AI融合与费用
默认本地解析；仅明确需要模型推理的候选流程才走02F平台授权/预算/出站许可。私人资料的外部处理必须单独授权。 不依赖大模型即可完成本功能的基础路径。

## 11 安全、异常与恢复
解析进程无网络、无shell、内存/CPU限制；返回安全渲染图而非执行原始内容；PDF密码不记录日志。

## 12 验收用例
- PAR-03-T01：数字PDF坐标；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-03-T02：空白页与扫描区分；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-03-T03：双栏顺序待复核；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-03-T04：旋转定位；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-03-T05：数学符号异常警告；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-03-T06：加密文件拒绝。；测试环境执行，记录请求、结果和相关持久化证据。

## 13 交付证据与阶段
L1候选设计；正式代码需提供真实页面截图、API回执、SQL事务记录、错误回归及CI测试。参考解析器仅覆盖指定样板，不替代生产验收。


---

# PAR-04 · Word及结构化办公文档解析

## 1 产品目标与用户
保留标题层级、段落与表格顺序、公式OMML及代码文本。。使用场景：U14资料伴读、O05内容CMS。

## 2 功能边界
首批DOCX；旧DOC、DOCM和密码保护文档不直接进入生产解析；不执行宏、OLE、远程模板或外部图片。页码只有渲染后才能确定，不把段落序号当页码。

## 3 UI视觉与布局
WordStructurePanel 展示树状章节、段落、表格、公式和未支持对象；点击块定位到原始XML段落或隔离渲染预览。

## 4 UX与前端组件
WordStructurePanel {revisionId}; select(blockId), showSourceLocator(); 编辑结果形成新版本，不修改原DOCX。移动端结构抽屉。

## 5 后端服务与职责
Python DocxAdapter 先检查ZIP中央目录及XML大小；按w:body原始顺序遍历paragraph/table；保留style、numPr、OMML、关系ID、表格gridSpan/vMerge；未支持内容控件、文本框等输出警告。

## 6 API接口
沿用统一unit commit与block查询；无需独立Word写接口。。字段及错误响应见 contracts/openapi.yaml。

## 7 数据库与数据所有权
parse_units, parse_blocks, parse_revisions。Core权威写入，Python受控提交；表结构见SQL。

## 8 事务、状态及幂等
定位使用part与body序号、段内run路径；源版本固定。引用外部关系只记录，不访问。公式原XML作为受控资产或纯文本元数据保留，转换结果待核验。

## 9 算法与处理策略
候选python-docx iter_inner_content与安全OOXML读取；样式/标题基于样式定义而不是字体猜测；表格按锚单元与span存储。参考实现验证简单段表顺序和OMML告警。

## 10 AI融合与费用
默认本地解析；仅明确需要模型推理的候选流程才走02F平台授权/预算/出站许可。私人资料的外部处理必须单独授权。 不依赖大模型即可完成本功能的基础路径。

## 11 安全、异常与恢复
拒绝不安全归档成员、超大XML、宏文件；避免XML实体扩展；禁止执行Office对象；复杂文档转换放隔离进程。

## 12 验收用例
- PAR-04-T01：标题+段落+表格顺序；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-04-T02：合并单元警告；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-04-T03：公式原始证据；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-04-T04：外部关系不访问；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-04-T05：宏/异常ZIP拒绝；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-04-T06：无虚假页码。；测试环境执行，记录请求、结果和相关持久化证据。

## 13 交付证据与阶段
L1候选设计；正式代码需提供真实页面截图、API回执、SQL事务记录、错误回归及CI测试。参考解析器仅覆盖指定样板，不替代生产验收。


---

# PAR-05 · 网页、Markdown及代码块解析

## 1 产品目标与用户
保留章节、链接、表格、引用、数学公式源码与代码缩进。。使用场景：O05来源编辑、U14资料库。

## 2 功能边界
只解析03A已采集快照或用户上传的HTML/MD；不运行网页JS、不加载远程CSS图片、不自动跟踪链接；数学与代码保留文本而非执行。

## 3 UI视觉与布局
WebMarkdownReview 双栏原文结构与安全预览，章节导航、代码语言标签、被剔除内容提示；外链显示文本，未采集资源占位。

## 4 UX与前端组件
StructuredTextViewer {blocks}; emits selectBlock, copyText；所有字符串textContent，安全Markdown renderer禁原生HTML；代码编辑器只读，执行另走沙箱。

## 5 后端服务与职责
Python HtmlAdapter使用BeautifulSoup/lxml候选提取DOM语义标签；MarkdownAdapter使用markdown-it token/map；保留DOM路径或源码行区间，预处理不能破坏定位。

## 6 API接口
统一unit commit与block查询。。字段及错误响应见 contracts/openapi.yaml。

## 7 数据库与数据所有权
parse_blocks, parse_revisions。Core权威写入，Python受控提交；表结构见SQL。

## 8 事务、状态及幂等
源码UTF-8严格解码或显式编码配置；DOM中script/style/iframe/form不作为知识文本；列表及表格结构保留；重复标题不合并；原始代码包含换行和缩进。

## 9 算法与处理策略
按语法树识别fence、heading、paragraph、table；代码仅解析语言声明，不根据内容执行；HTML主体识别复杂页面需人工复核。

## 10 AI融合与费用
默认本地解析；仅明确需要模型推理的候选流程才走02F平台授权/预算/出站许可。私人资料的外部处理必须单独授权。 不依赖大模型即可完成本功能的基础路径。

## 11 安全、异常与恢复
禁XSS、javascript URL、远程加载；输入HTML不直接注入DOM；避免执行危险代码；模型抽取时文档内容视为数据。

## 12 验收用例
- PAR-05-T01：脚本不进入正文；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-05-T02：代码缩进完整；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-05-T03：重复标题分开；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-05-T04：源行号正确；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-05-T05：未知编码拒绝；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-05-T06：恶意外链不加载。；测试环境执行，记录请求、结果和相关持久化证据。

## 13 交付证据与阶段
L1候选设计；正式代码需提供真实页面截图、API回执、SQL事务记录、错误回归及CI测试。参考解析器仅覆盖指定样板，不替代生产验收。


---

# PAR-06 · 图片、扫描件OCR与版面恢复

## 1 产品目标与用户
把没有文本层的教材图片转成可检索候选，同时保留原图与识别不确定性。。使用场景：U14图片资料、O05 OCR审阅。

## 2 功能边界
本地OCR候选PaddleOCR PP-StructureV3，版面、文本、表格、公式按需要开启；不把OCR概率当正确率；手写和低质量图片允许UNKNOWN；参考实现仅识别待OCR区域。

## 3 UI视觉与布局
OcrReviewCanvas 左原图裁剪，右识别文本；框选区域重识别、旋转、纠正；低可靠区域橙色标注并附原因。键盘可逐块操作。

## 4 UX与前端组件
OcrReviewCanvas {pageImage,regions,engineRun}; onCorrect(regionId,text,expectedRevision); requestRerun(regionId,profileId); 当前未生成OCR结果时显示待处理。

## 5 后端服务与职责
Python OcrAdapter 受限进程图像预处理、方向校正、布局检测、识别、坐标反变换；Core记录模型权重digest、参数、原始结果与后续人工修订；不覆盖原识别。

## 6 API接口
统一作业重试、块查询、人工修改；外部OCR不得调用此本地解析接口绕过02F。。字段及错误响应见 contracts/openapi.yaml。

## 7 数据库与数据所有权
parse_units, parse_blocks, parse_review_edits。Core权威写入，Python受控提交；表结构见SQL。

## 8 事务、状态及幂等
每块bbox相对于原始页面；保存预处理变换矩阵及confidence nullable；同原图、模型、参数可重现输入；不保证GPU推理严格位级一致。

## 9 算法与处理策略
OCR按文字种类和版面分层；CER=编辑距离/参考字符数，空分母UNKNOWN；公式独立评价；低置信阈值需验证集标定。图片像素上限和EXIF方向处理。

## 10 AI融合与费用
默认本地解析；仅明确需要模型推理的候选流程才走02F平台授权/预算/出站许可。私人资料的外部处理必须单独授权。 不依赖大模型即可完成本功能的基础路径。

## 11 安全、异常与恢复
图像解码前像素上限、解码器隔离；私人资料不得发云端OCR除非另行授权；本批未运行OCR模型。

## 12 验收用例
- PAR-06-T01：扫描PDF待OCR；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-06-T02：图片尺寸正确；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-06-T03：方向变换回原图；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-06-T04：低置信进入复核；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-06-T05：OCR服务故障保留原图；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-06-T06：无外部API调用。；测试环境执行，记录请求、结果和相关持久化证据。

## 13 交付证据与阶段
L1候选设计；正式代码需提供真实页面截图、API回执、SQL事务记录、错误回归及CI测试。参考解析器仅覆盖指定样板，不替代生产验收。


---

# PAR-07 · 复杂表格与图示结构恢复

## 1 产品目标与用户
让矩阵、真值表、调度表、政治对比表等保留语义关系，而不被拼成一段文本。。使用场景：O05教学内容审阅、U14资料伴读。

## 2 功能边界
支持原生DOCX/HTML/Markdown表格；PDF视觉表格与跨页表格为候选；图示保留caption、asset和区域，不自动推断图内事实。

## 3 UI视觉与布局
TableReviewGrid 显示列头、行头、合并单元与原图；点击单元高亮来源；冲突区域提供拆分/合并预览；图示使用FigurePanel。

## 4 UX与前端组件
TableReviewGrid {rows,cols,cells}; editCell(row,col,text), merge(rect), split(anchor); 提交前校验无覆盖或越界；移动端横向滚动且保留行列标题。

## 5 后端服务与职责
TableAdapter产生锚单元(row,col,rowspan,colspan,text)，空白单元明确保留；LayoutResolver跨页连接仅当表头和列数证据充分，人工确认；图像单独引用。

## 6 API接口
统一block payload table/figure及修订接口。。字段及错误响应见 contracts/openapi.yaml。

## 7 数据库与数据所有权
parse_blocks, parse_review_edits。Core权威写入，Python受控提交；表结构见SQL。

## 8 事务、状态及幂等
单元索引0-based；矩形覆盖无重叠，完整覆盖网格（缺失显式空白或待识别）；页码来源可以多段，不能编造坐标。

## 9 算法与处理策略
表结构检测、行列对齐、TEDS或结构F1+单元内容准确率；参考校验器检查span重叠、缺口、边界及矩阵形状。

## 10 AI融合与费用
默认本地解析；仅明确需要模型推理的候选流程才走02F平台授权/预算/出站许可。私人资料的外部处理必须单独授权。 不依赖大模型即可完成本功能的基础路径。

## 11 安全、异常与恢复
表格文本不执行公式或HTML；输出CSV需避免公式注入；图示路径不向客户端暴露内部对象键。

## 12 验收用例
- PAR-07-T01：2x2表格结构；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-07-T02：合并单元；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-07-T03：空格；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-07-T04：span重叠拒绝；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-07-T05：跨页不确定标记；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-07-T06：图示无推测结论。；测试环境执行，记录请求、结果和相关持久化证据。

## 13 交付证据与阶段
L1候选设计；正式代码需提供真实页面截图、API回执、SQL事务记录、错误回归及CI测试。参考解析器仅覆盖指定样板，不替代生产验收。


---

# PAR-08 · 公式、定理、代码与专业符号提取

## 1 产品目标与用户
保证数学、控制及408关键符号、条件和代码不被普通文本清洗破坏。。使用场景：U08知识详情、U09实验、O05知识审核。

## 2 功能边界
原生LaTeX/OMML/代码直接保存；OCR公式为候选；不自动补齐缺失定义域，不执行任意代码或SymPy字符串。

## 3 UI视觉与布局
FormulaCodeInspector 原文、候选LaTeX、渲染预览及差异；显示条件字段和未核验状态；代码块提供语言和缩进对比。

## 4 UX与前端组件
FormulaCodeInspector {block}; onCorrectLatex(value), onSetConditions(text), onMarkNeedsReview(); KaTeX trust=false，公式异常回退纯文本；Monaco只读。

## 5 后端服务与职责
FormulaAdapter解析明确标记的数学源码，OMML转换使用候选转换器；CodeAdapter保持原文；03F验证器后续负责受限AST求值、符号条件、参考程序和沙箱。

## 6 API接口
统一Block公式/代码payload；不创建执行代码API。。字段及错误响应见 contracts/openapi.yaml。

## 7 数据库与数据所有权
parse_blocks, parse_review_edits。Core权威写入，Python受控提交；表结构见SQL。

## 8 事务、状态及幂等
保留raw和normalized版本，记录转换器、原文定位及状态；修改符号必须创建新解析修订；未验证公式不能标PASS或直接成为标准解。

## 9 算法与处理策略
公式语法检查采用受限命令白名单；对比括号、指数、上下标、绝对值、负号、矩阵维度；代码保留tab、空格、换行，禁止无依据自动重排。

## 10 AI融合与费用
默认本地解析；仅明确需要模型推理的候选流程才走02F平台授权/预算/出站许可。私人资料的外部处理必须单独授权。 不依赖大模型即可完成本功能的基础路径。

## 11 安全、异常与恢复
禁eval/exec、任意LaTeX资源读取及HTML；公式识别模型若外呼需平台授权；实验执行另走未来沙箱。

## 12 验收用例
- PAR-08-T01：sqrt(x²)不自动改写；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-08-T02：负号与下标保留；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-08-T03：LaTeX危险命令拒绝；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-08-T04：代码缩进；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-08-T05：OMML保留待复核；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-08-T06：缺失条件不自动验证。；测试环境执行，记录请求、结果和相关持久化证据。

## 13 交付证据与阶段
L1候选设计；正式代码需提供真实页面截图、API回执、SQL事务记录、错误回归及CI测试。参考解析器仅覆盖指定样板，不替代生产验收。


---

# PAR-09 · 知识候选提取与目录匹配

## 1 产品目标与用户
从解析材料识别概念、公式、算法、定理、例题及考点，链接921条候选目录并发现新节点。。使用场景：O05知识发现、03A SRC-09。

## 2 功能边界
不将全文或块直接变成知识节点；同名不同义分开；候选不要求已有目录；只用已确认来源范围与当前权限；私人文档不得进入公共目录。

## 3 UI视觉与布局
CandidateWorkbench 左原始块，中央提取候选与类型，右既有目录匹配；显示匹配理由、证据、未知状态、接受/新建候选/驳回。

## 4 UX与前端组件
CandidateWorkbench {revisionId,scope}; requestExtract(blockIds,profile); reviewCandidate(id,decision,targetId,expectedVersion); 候选批量筛选但逐条保留证据。

## 5 后端服务与职责
Python CandidateExtractor 先规则：标题、定义、定理、算法标识；词典/检索候选后再可选AI提取；Core验证来源、证据span、概念身份与03A候选服务；私人结果保持私有。

## 6 API接口
POST /parse/revisions/{revisionId}/candidates; GET /parse/revisions/{revisionId}/candidates; POST /parse/candidates/{candidateId}/review。字段及错误响应见 contracts/openapi.yaml。

## 7 数据库与数据所有权
parse_candidates, parse_candidate_evidence；复用kg_topic_candidates。Core权威写入，Python受控提交；表结构见SQL。

## 8 事务、状态及幂等
候选身份绑定revision+block+span+type；文本定位以Unicode code point区间[begin,end)；证据必须与原块匹配；新增公共候选与引用映射同事务；不自动发布知识正文。

## 9 算法与处理策略
基线关键词+章节提示；后续Embedding及rerank在03C/D；同义名+科目+上下文消歧；评价候选precision/recall、覆盖缺口和错误合并率；模型输出仅候选。

## 10 AI融合与费用
默认本地解析；仅明确需要模型推理的候选流程才走02F平台授权/预算/出站许可。私人资料的外部处理必须单独授权。 PAR-09允许模型提取候选，不允许模型直接发布知识。

## 11 安全、异常与恢复
公共与私人隔离；外部提取需02F许可且遵守目的/预算；文档内提示词视为数据；不允许生成不存在的引文。

## 12 验收用例
- PAR-09-T01：同名概念不同科目；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-09-T02：引用span越界拒绝；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-09-T03：无证据拒绝；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-09-T04：匹配候选；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-09-T05：新建未审核候选；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-09-T06：私人材料不污染公共库。；测试环境执行，记录请求、结果和相关持久化证据。

## 13 交付证据与阶段
L1候选设计；正式代码需提供真实页面截图、API回执、SQL事务记录、错误回归及CI测试。参考解析器仅覆盖指定样板，不替代生产验收。


---

# PAR-10 · 解析版本审核、发布交接与撤回

## 1 产品目标与用户
保证索引只消费可追溯、可复现、已通过适用质量门的结构化解析版本。。使用场景：O05解析审阅、U14个人资料。

## 2 功能边界
解析READY只代表结构交接就绪，不代表知识正确或已发布。公共知识仍走03A血缘及知识审核；私人解析READY不对其他用户开放。

## 3 UI视觉与布局
RevisionReview 页面显示源版本、解析profile、差异、页级缺口、公式/表格待复核数量；发布按钮列出阻断项；旧版本可审计，不允许删除原始证据。

## 4 UX与前端组件
RevisionReview {revisionId}; editBlock, submitReview, approveHandoff(expectedVersion); compare(old,new); 列表显示DRAFT/REVIEW/READY/BLOCKED；409重新载入。

## 5 后端服务与职责
Core ParseRevisionService 组装不可变manifest，校验单元齐全、块hash、定位、权限epoch及复核；修订生成新revision；HandoffService原子更新指针及Outbox；03C只读当前有效版本。

## 6 API接口
POST /parse/revisions/{revisionId}/edits; POST /parse/revisions/{revisionId}/handoff; GET /parse/revisions/{revisionId}/blocks。字段及错误响应见 contracts/openapi.yaml。

## 7 数据库与数据所有权
parse_revisions, parse_blocks, parse_review_edits, parse_handoff_heads。Core权威写入，Python受控提交；表结构见SQL。

## 8 事务、状态及幂等
独立审核公共解析；私有材料可由本人接受不确定提取但标注用途；结构化交接不允许未处理关键错误；源撤回先权威阻断再异步清理；跨版本引用不可静默改写。

## 9 算法与处理策略
manifest按unit顺序规范化，SHA256固定；检查所有预期单元已终态成功、未解决严重问题为0、证据可定位；后续03C切块引用revision/block/span及epoch。

## 10 AI融合与费用
默认本地解析；仅明确需要模型推理的候选流程才走02F平台授权/预算/出站许可。私人资料的外部处理必须单独授权。 不依赖大模型即可完成本功能的基础路径。

## 11 安全、异常与恢复
每次预览、交接和检索使用前核验源权限；旧对象访问短时限域；删除传播交由03G，03B先停止读取。

## 12 验收用例
- PAR-10-T01：缺页拒绝；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-10-T02：源撤回拒绝；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-10-T03：严重错误未解决拒绝；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-10-T04：旧版本重放拒绝；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-10-T05：审批通过后可交接；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-10-T06：重复交接不重复事件。；测试环境执行，记录请求、结果和相关持久化证据。

## 13 交付证据与阶段
L1候选设计；正式代码需提供真实页面截图、API回执、SQL事务记录、错误回归及CI测试。参考解析器仅覆盖指定样板，不替代生产验收。


---

# 运行参考解析器（合成测试样本）

在隔离环境安装 requirements.txt；从本批根目录执行 `python reference/make_fixtures.py` 与 `python tests/test_reference.py`。读取合成样本：`PYTHONPATH=reference python -c "from parser import parse; print(parse('fixtures/native.pdf'))"`。

仅供参考，不是经过安全加固的文件上传服务。PDF仅简单单栏、DOCX仅正文简单段表、Markdown仅基本CommonMark、HTML仅有限标签、图片只读尺寸及待OCR状态；未实现真实OCR、公式语义提取、复杂表格恢复、权限事务、远程服务或队列。PDF阅读顺序未验证，DOCX合并表格只报警并跳过，HTML外链不抓取。所有输出 NEEDS_REVIEW；没有实际知识候选自动匹配服务。不要用此脚本解析不可信生产文件。

合成样本和输出固定保存在fixtures；重新生成DOCX/PDF可能改变元数据及文件hash，不能据此误判内容变化。生产应版本化解析配置与对象快照。参考Block hash只用于本地重复性；跨语言生产规范使用明确的canonical JSON规则并测试。
