# 前端、设计系统与视觉资产工程

## 目录结构与依赖规则
```
yanshi-web/src/
  app/                  # bootstrap、router、providers、layout
  pages/                # Uxx/Axx 路由容器，不直接调用供应商
  features/             # focus、plan、learning、exam、notes、billing 等纵向模块
  entities/             # typed DTO、领域对象、API adapter
  shared/ui/            # Design System 原子组件、组合组件
  shared/api/           # fetch、auth refresh、error、SSE、幂等
  shared/sync/          # IndexedDB、outbox、conflict、cursor
  shared/ai/            # Context SDK、action registry、run store
  learning/renderer/    # 知识块、KaTeX、安全链接、实验宿主
  learning/scene/       # schema、runtime、timeline、worker adapters
  assets/               # 审批后的品牌/学科素材
  tests/                # vitest/playwright/visual baselines
```
依赖方向 app→pages→features→entities→shared；共享 UI 不依赖业务 Store，实验引擎不读全局登录或账本。前端 TypeScript strict，API 类型从签核后的 OpenAPI 生成，禁止长期用 any 掩盖契约不一致。Vue Router 路由元数据包含 pageId、roles、featureFlag、requiresOnline、layoutMode；客户端路由保护只是用户体验，服务端始终重新鉴权。后台与教师采用独立布局与角色，不与用户页面混用。

## 视觉研发：先素材与样板，再生产代码
独立 design/prototypes，第一轮同一首页内容提供三种实际高保真方案，必须由产品负责人批准，之后完成U04/U07/U08/U32/U09-U34/U18-U33核心场景，再扩展。R1主色只是候选起点，不默认使用毛玻璃。软件外壳安静、学科内容生动；留白服务主任务，不用空卡片凑满视窗。1440×900、1280×800、390×844为验收画布。桌面导航220–240px可折叠，阅读正文约760px，实验和试卷按需全宽。AI侧栏默认收起或按场景打开，320–420px可调；窄屏用底部面板，不遮住提交。移动五入口：今日、计划、学习、AI、我的，其他入口明确二级路径。深色主题需独立对比度校验，不是简单反色。

设计 Token 使用语义变量：`--surface-canvas`、`--surface-panel`、`--text-primary`、`--text-muted`、`--border-subtle`、`--action-primary`、`--ai-accent`、`--status-success`、`--focus-ring`、`--space-1..12`、`--radius-sm/md/lg`、`--motion-fast/normal`。R1候选 #2563EB/#7C3AED/#16A34A/#D97706/#DC2626；不在业务页面硬编码主题色。普通正文14–16px、教学16–18px，标题24–28px；公式可放大且不裁切。交互控件默认高度36–44px，触屏保持足够点击区。基础动效120–200ms、过渡200–350ms，教学时间轴独立；用户减少动态偏好优先。

视觉资产独立登记：brand、subjects、illustrations、icons、diagrams、animations、3d-models、empty-states、motion、licenses。每个资产记录 asset_id、类型、学科、用途、文件、源/作者、授权范围、生成提示（若有）、版本、hash、alt、主题变体、审核状态。原创学科方向：408节点/芯片/数据流；数学曲线/几何/坐标；控制反馈与机械系统；英语语境/语法结构；政治历史与概念关系。数一数二与英一英二复用学科表达但清楚标识考试范围。图像工具实际不可用时只交明确临时素材及提示，不冒充生成资产。SVG净化禁止脚本/外链；位图优先WebP/AVIF，提供尺寸、防布局偏移；图标统一线性风格，版权不明不发布。严禁装饰图片压过今日主任务。素材是视觉工作，不是前端CSS的替代；实时计算图形不能用生成图片代替。

## 组件规范（Props / Events / 状态）
|组件|主要输入|输出事件|必须验证|
|---|---|---|---|
|TaskList|tasks:Task[]; loading; error|start(taskId),toggle(taskId,version)|键盘可操作；异步回滚；不自行改权威状态|
|FocusClock|session:Focus; serverOffset|pause/resume/finish(version)|页面刷新恢复；使用单调时钟显示，服务端结算|
|KnowledgeRenderer|versionId; blocks; mode|select(blockId,range), openSource|块类型白名单，HTML净化，未知块降级|
|ExperimentHost|sceneId; validatedProps; seed|paramChange,step,traceComplete|计算与动画分离；worker取消；不触发云端调用|
|HintLadder|level; allowed; questionVersion|requestHint(level)|服务端限制级别；独立模式无答案|
|AnswerEditor|questionPublic; savedDraft; deadline|saveDraft,submit(clientAttemptId)|不携带answerKey；交卷前保留草稿|
|CopilotDrawer|pageContext; mode; runId|send, cancel, authorize|页面上下文不含答案/隐私全文；切页取消旧请求|
|VerificationEvidence|records:Verification[]|openSource,reportIssue|PASS/FAIL/UNKNOWN/NA分项；证据可见范围|
|ConfirmDialog|previewId; argsHash; expiresAt; diff|approve, reject|过期禁确认；变化必须重新预览|
|QuotaBalance|available; reserved; stale|refresh|不将预占当消耗；0 YC需实际本地回执|
|ErrorState|code; requestId; retryable|retry,report|不泄露堆栈；重试复用幂等键|
|OfflineBanner|queueCount; lastSync; conflictCount|sync,resolve|不宣称未同步数据已保存到服务器|

## 状态及网络层
Pinia仅存会话、当前页面、AI运行态、专注显示与UI偏好；服务端数据用查询缓存或显式资源store，key包含用户/对象/版本，切换账号清理全部。不要把服务端数据复制到多个store。表单草稿局部状态，保存时传base_version。AbortController取消旧搜索和过期请求。SSE seq去重，断线指数退避；事件流不可作为权限/金额最终依据。结构化错误按code分流；认证刷新使用 single-flight，避免十个请求同时刷新。上传先请求签名URL，扫描通过后显示可用，拒绝执行PDF内脚本。

离线：IndexedDB stores `entities`, `outbox`, `meta`, `drafts`，主键带 user_id；每条 outbox 记录 client_op_id、resource_id、base_version、payload、created_at、state。先事务保存本地编辑+outbox，再异步push，逐条确认；pull顺序应用且更新cursor同事务，tombstone覆盖旧对象。禁止自动重放支付、删除、隐私共享等需要确认的操作。服务端409保留本地与远端，用户选择合并。退出账号清除其缓存或按授权保留加密草稿；共享设备默认不留。离线独立测验不能提前暴露题库答案，若正式考试规则需在线则不伪造提交成功。

## 质量与交付
Storybook或等价组件演示覆盖默认、hover、focus、disabled、loading、error、empty、offline、permission、quota、unknown、long text；不得只截图。Playwright捕获三宽度与主题，固定字体、时区、测试数据与减动效。可访问性以键盘、焦点顺序、对比度、读屏、非颜色状态和静态替代测试为准。性能记录真实设备、浏览器、样本量与p75/p95，候选INP p75≤200ms，常规实验60FPS、降级30FPS；低性能模式必须保留教学功能。视觉原型不连接真实支付或个人资料，演示数据显著标识。
