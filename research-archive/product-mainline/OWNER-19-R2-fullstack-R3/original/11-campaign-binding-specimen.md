# 联合工作室：七天挑战的可核对绑定样板
仅为合成设计样板，ID均为示例。没有实际创建活动、发YC、执行代码或修改生产数据。域能力名称是候选映射占位，实际注册存在性须向O24/O18/LEARN权威合同核对，不能直接启用。

## 对象清单与绑定
| 对象 ID | 版本 | 类型与输入 | 输出/引用 | 数据权威 | 失败/禁止 |
|---|---|---|---|---|---|
| challenge.form | r1 | MODEL；昵称显示可选、本人报名意图 | 非权威草稿及授权引用 | experience_data | 不以草稿等同正式报名 |
| learn.qualifying_day | r1 | SOURCE；主体由服务端派生，活动日历 | 已合格日、来源证据、水位 | LEARN域 | 未成熟、未知日不计完成 |
| challenge.progress | r1 | QUERY；campaign引用 | distinct_day_count、eligible_day_count、watermark、status | 学习域投影 | 分母或覆盖未知不给精确达成率 |
| challenge.reward | r1 | CAMPAIGN_REF；受众与期限 | 正式权益、预算、报价revision | O24/O18 | 未批准或已过期不能领取 |
| challenge.eligibility | r1 | RULE；progress证据、权威资格、截止 | 四态decision/reason/evidence | 规则及权威域 | UNKNOWN硬门禁止新请求 |
| challenge.claim | r1 | ACTION_REF；正式资格、稳定义务键、确认（若适用） | 原operation及权威receipt | O24协调O18域合同 | 禁止低代码直接写YC/hold |
| challenge.flow | r1 | FLOW；注册触发和精确版本 | 状态投影或原回执 | 编排层 | 无真实域能力注册不得运行 |
| challenge.page | r1 | PAGE；合规路由、物料树、查询及动作ref | 界面实例 | O19 | 不覆盖核心学习/考试路由 |
| challenge.celebrate | r1 | ANIMATION；受控关键帧及静态替代 | 纯视觉效果 | O19/O07 | 无真实COMMITTED不得庆祝到账 |
| challenge.fixture | r1 | FIXTURE；合成进度及mock回执 | 可重复预演 | 测试台 | 不执行真实domain handler |
| challenge.manifest | r1 | MANIFEST；以上闭包、父head、构建/权限版本 | 联合申请 | 唯一配置权威 | 缺审批/验收/发布门则不激活 |

## 有界流程样板（非运行代码）
可视化路径建议：L1 Trigger → L2 ReadProjection → L3 EvaluateRule → L4 Branch → L5 Submit → L6 Present；资格不通过的分支从L4直接到L5 Stop 或 Present。最长路径6个节点，登记节点总数不超过12，并发1。必须由注册的 O24 领取命令内部执行其既有义务去重、预算/权威资格核验和 O18 协调，不是让编排器合并跨域事务或发明新原子操作。若该能力并不存在、需要额外确认/审批，或必须拆分更多节点而超出B边界，则该样板只能标记 BLOCKED，不得绕过步骤、拆子流重置上限或暗中启用C。Submit回执可能是UNKNOWN，此时Present仅渲染待核；后续通过既有域状态查询能力查询原operation，不能重新调用领取，独立救济由权威域追踪。

## 页面结构与用户状态
桌面：标题、活动说明、权威期限及进度摘要；中央七天学习日历和合法学习入口；侧栏资格与奖励说明、领取按钮及原申请状态。移动端先呈现规则与期限，再进度及领取，必要条款不收纳进默认关闭的营销抽屉。按钮状态：未报名→查看合法报名流程；进行中→显示已核天数与待成熟天数；资格UNKNOWN→说明待核且禁领取；资格TRUE且当前必要门通过→显示可申请（仍以服务端校验为准）；已请求/UNKNOWN→查看原回执；COMMITTED→显示真实到账及权威账本入口；已过期→禁止新领但不隐藏合法未决义务。进度/资格/实际到账分别绑定三种投影。活动关闭或源撤回后提供必要救济入口。

Owner编辑步骤：数据区选择已注册学习投影→查询区设置按活动日粒度计数→规则区勾选权威硬门及配置可编辑条件→流程区连接已注册动作→活动区绑定正式预算/权益及期限→页面区绑定真实字段、配置颜色/动画/提示→联合测试区选择合成fixture→发布区查看闭包与阻断原因。任何一步改变权限或业务语义都须使相关审批失效；撤权不需要等待发布传播。此样板未冻结产品参数、实际能力ID或生产界面。
