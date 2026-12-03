# J：联合配置与安全运行合同（R3 候选）
## J01 对象身份与权威
`logical_id` 是稳定标识，`revision_id` 是不可变内容版本；环境、命名空间、类型和发布身份必须绑定，名称仅展示。对象种类：MODEL、FIELD、RELATION、SOURCE、QUERY、METRIC、RULE、ACTION_REF、EVENT_REF、SCHEDULE、FLOW、MATERIAL_DEF、PAGE、ANIMATION、ASSET_REF、THEME、CAMPAIGN_REF、FIXTURE、MANIFEST。REF 只指向既有域权威或其正式注册能力，不创设新的事实。定义、实例、编译结果、运行快照、领域回执是五类不同对象。草稿临时引用在发布前解析到确定版本，运行时禁止浮动 latest。

| 对象组 | 可变内容 | 不可由低代码变更 | 权威 |
|---|---|---|---|
| 运营数据模型 | 非权威表单、非核心标签、活动展示补充 | 身份、成员资格、支付、YC、学习和试卷真值 | 既有域 |
| 投影/指标 | 授权字段、粒度、展示方式 | 私有数据用途、真正账本、未核成绩 | 来源权威+指标注册 |
| 规则/流程 | 注册谓词及动作的受控组合 | 核心硬门、审批身份、域事务 | O02/O13/O22等、命令所属域 |
| 页面/物料 | 已注册属性、布局、绑定、受控交互 | 必要入口、真实价格/资格、数学教学事实 | O19及各业务域 |
| 资源/动画 | 许可资源版本、时间轴、静态替代 | 真实实验结果、评分、时钟、考试锁 | O05/O06/O07 |

## J02 清单及依赖闭包
清单候选字段：manifest_id、revision、parent_head、environment、created_by、purpose、对象表{kind,logical_id,revision,content_digest}、依赖边{from,to,relation,port_type,required}、renderer_build、capability_catalog_rev、policy_catalog_rev、schema_compatibility、migration_plan_ref、fixture_pack、evidence_refs、release_class、approval_refs、rollback_target。审批绑定完整规范化差异摘要，不能只绑定名称。规范化序列化、数值格式和摘要算法须在后续合同冻结；本轮不选择实际序列化实现。依赖图必须完整、可拓扑检查；动态路由、动作、字段、资源均禁止未注册引用。页面展示和流程调用分别校验用途，不因同一 manifest 继承权。依赖变更传播到下游重新校验；关键对象变更使旧审批失效。

## J03 草稿与并发编辑
DRAFT→VALIDATING→INVALID或VALIDATED→PREPARED→APPROVAL_PENDING→APPROVED_FOR_ACTIVATION→ACTIVE；SUPERSEDED、WITHDRAWN为历史状态。草稿校验失败不触及运行态。编辑保存使用 draft revision CAS，冲突展示 base/ours/theirs；仅互不交叉且类型检查通过的非敏感变更可建议合并。禁止自动解决业务含义、权限、价格、必填字段、发布证据冲突。发布准备锁定候选闭包而非长事务阻塞普通编辑。生产新页面/联合版本属 A；D 仅草稿及既有获准日常范围；E 仅既有固定阻断，不作为开放执行器。单 Owner 不自行满足独审；Q7未批则相应模板与通知动作拒绝。审批过期、变更、撤销都阻激活。

## J04 生效线性化点
1. PREPARE：检查环境、父 head、对象摘要、依赖闭包、旧版可读、真实验收、合法授权、独审、预算、S7适用门；无副作用业务写入。
2. ACTIVATE：由唯一权威以 parent_head CAS 提交一个有效清单 head；不可将分散配置逐表发布；失败读当前 head，不盲覆盖。重复同 manifest 请求返回原回执；同请求键不同摘要拒绝。
3. PROPAGATE：服务端缓存、边缘缓存和客户端逐端确认实际版本。成功激活但传播未完成只能报告 ACTIVE_PROPAGATING；不可承诺全部用户已生效。关键安全门不依赖传播。
4. OBSERVE：单列 head、客户端已观测版本、域事务回执、错误及覆盖率。无证据为 UNKNOWN。中途传播失败阻新风险、保留合法现有会话；不伪造回滚成功。
5. ROLLBACK：新激活记录指向旧合格配置，重新检查当前撤权、迁移、兼容、资源许可、独审；不恢复已撤销用途，不逆转账本、不复活删除、不重置考试计时。旧版本不安全或不可读时选择冻结受影响能力及合格fallback，不强制回旧。

## J05 运行快照与安全门
运行实例固定 manifest_rev、flow_rev、rule_rev、schema/read_adapter_rev、capability_rev、业务上下文标识。开始时固定业务合同：试卷、报价、报名规则；当前授权 epoch、撤回墓碑、真实截止、资源/预算上限、模型/渠道准入、考试锁、事故阻断仍必须实时检查。旧流程可继续不代表旧权限可继续。读取→展示、准备→提交、等待→恢复、下载票据→核销各设重验点。发现安全门变化时，只禁止新的不合法动作；已可能发出/已真实提交的义务进入查证与救济，不消失。已签合同若有合法既有履约必须由权威判断，不由UI关闭。

## J06 跨轨统一结果
数据值为 VALUE/NULL/MISSING/UNKNOWN/DENIED/REDACTED；MISSING是已授权且字段未提供；UNKNOWN是证据/水位不足；DENIED只对合法可揭示对象展示，否则统一不可区分缺失与无权，防枚举。规则四态 TRUE/FALSE/UNKNOWN/NOT_APPLICABLE；不允许把 UNKNOWN 填为 false 或 0 继续授权。业务动作返回 operation_id、obligation_id（适用时）、status、authority_revision、receipt_ref、observed_at、reason_class；PENDING/UNKNOWN 不等失败，COMMITTED 必须来自权威。界面状态为加载、可展示、空、过期、失败、待确认/待回执、受限、降级；不能由前端伪造成功。

## J07 共同审计、成本与退出门
每次实际发布/执行记录 actor、actor_type、scope、purpose、policy_rev、epoch、输入摘要、对象版本、结果、根 correlation_id、原始域回执引用；日志不存私有正文或密钥，不用日志赋予权限。预算、积分YC、现金及资源用量不同账本。Owner AI真实用量计量但永久免扣，AI仅允许草拟/获准只读，不自行签核或生产写。联合研究验收可使用合成数据；实际SQL、事务、网络、浏览器、负载、安全测试均 NOT_RUN。发布门还需真正来源、知识内容、实际设备与部署验证；本合同不能关闭 S7/LEARN-CROSS/OWNER-CROSS。

## J08 灰度、实验和评测隔离
rollout_id/rev 与 experiment_id/rev 各自注册，不把变化的投放比例作为实验随机分组。固定实验主体标识、分桶世代、分组与资格的独立事实；既定分组不因主题/版本/设备/重新登录而自动变化；真实曝光单列 observed manifest/variant、时间及资格，退出不删除已发生的合法事实。实验需报告暴露缺失、样本比例不匹配与污染，不能以单纯灰度数据声称因果结果。盲题及其近重复题族按稳定split隔离于公共知识、RAG、训练、增长实验与工作室fixture，禁止通过低代码查询或AI工具穿透评测用途。只允许经授权的独立评测能力读取；合成样本不混入真实指标。全部仍需实际证据及原域批准。
