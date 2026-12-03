# R7 双引擎及AI动作研究（候选，未启用）
固定基线 08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6；topics blob 890c937d7ae715c7f0343bc864916c31c3ddf537；动作表 blob 8c669524486ed204eb62c6fcd945f94da491a853。复用 LEARN-04、LEARN-06、content-engine 和 deep-binding 既有权威，不新增业务实现或启用权限。

| 模型 | 输入及限制（研究候选） | 实际结果/不变量 | 回放语义与验证 |
|---|---|---|---|
| 外部排序置换选择 | 有限整数序列、1≤m≤n、非降序归并段；固定输入顺序 | 输出序列、段号、当前堆及冻结集合；工作区总占用≤m、原始记录多重集守恒 | 每次输出后记录一个状态；活跃和冻结只是分类显示而非两倍内存；按段非降序；重复关键字需定义同值顺序；本轮只测试真实样本，未测试资源压力 |
| 根轨迹 | 标准二阶 s²+2s+K，K∈[0,25]，无任意表达式执行 | 复根无序集合、重根、特征残差；K=0不渐近稳定 | 参数扫描不是时间仿真；同值根不能错误判失配，图形由计算结果投影；未来复杂模型另行注册 |
| 贝叶斯概率树 | 非负先验总和1、条件概率∈[0,1]，证据概率正 | 联合概率、后验分布、归一性；零证据概率拒绝 | 有理数或明确小数舍入；示意人口不是观察样本；固定轨迹与可变参数计算分开 |

## AI动作贯通
|原动作组|拟用原意图|输入与可信回执|权限及失败策略|
|---|---|---|---|
|S1-ACT-010|knowledge.search|scope_version, query → knowledge_id, version, source_ref, status|目录不可冒充正文；未核范围注明|
|S1-ACT-011|teaching.explain|content_ref, span, selected trace_id → cited explanation|只读取合格轨迹；不自动改公库；模型失败保留已审文本|
|S1-ACT-014|experiment.configure|component/version, generation, validated props → run_id, result_hash, trace_ref|本地有界计算；过时代次拒交付；输入未知不执行|
|S1-ACT-014|experiment.trace.control|run_id, seek_step → visible state|只改变播放位置；不重算、不清提示曝光、不重复扣费|
|S1-ACT-015|experiment.prediction.prepare|goal_id, run_id → prediction prompt|学生本人提交预测；AI不可替答或自写独立证据|
|S1-ACT-016|teaching.microcourse|goal, scope, resource versions, budget approval → candidate lesson|生成内容先审；无合格资源不假生成|
|S1-ACT-018|question.search / practice.prepare|year, code, topic, exposure → authorized paper/preview|PRACTICE01仍暂缓；仅设计；禁止读取隐藏题、伪造来源|
|O05-ACT-02|owner.content.draft|source anchors, objectives → draft/version|只草稿；Owner计量不扣个人；不得自审|
|O07-ACT-02|owner.scene.validate.preview|registered component, fixture → verification receipt|独立参考值，未知不得通过；不执行任意代码|
|O07-ACT-03|owner.scene.publish.preview|review receipts, dependency versions → approval preview|AI不代替独审和发布授权；真正生效后回读|

八项合成准入检查只演示 ACL、当前版本、考试锁、外发授权、代次共同约束。表达式是研究规则的简化布尔投影，不验证真实权限服务、身份、支付、租约或跨设备考试锁。禁止把合成检查当成144组动作的启用验收；全量动作实际状态未获准。普通确定性学习与主动AI计量分离，LOCAL_ONLY不允许外发；保留已有Core原子业务写入及授权回执。
