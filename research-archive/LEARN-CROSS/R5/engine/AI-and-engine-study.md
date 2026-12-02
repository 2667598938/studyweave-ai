# K4/K5/K6 深化：真实试题到可执行教学合同
基线08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6。既有content-engine/02与deep-binding/01继续唯一权威；本轮补充，不实施引擎。

## 真实引擎交接
统一注册组件→参数校验→模型计算→验证→不可变trace→动画播放。Q26动画使用实际LRU trace；每帧对应一次访问，显示管理顺序，不冒充物理页框位置。用户未来改页框数、访问序列、初始状态时必须生成新run及generation，前一个结果不能覆盖。快进、回退及字幕仅消费trace，曝光只增不减。固定GIF回退与实时引擎分别标示。Q43需要位段和地址访问trace联合；跨页/跨块不同轴，Cache/TLB/页表与访存应明确模型。公式与渲染必须引用同一知识版本。

候选组件6个，见component-contracts.csv；部分参考验证已执行，完整计算器、渲染组件、浏览器Worker、资源上限、真实设备、性能及无障碍尚未实施或测试。

## AI全系统嵌入的真实审计
对远端engineering-spec/deep-binding/01-action-binding-crosswalk.csv（blob 8c669524486ed204eb62c6fcd945f94da491a853）逐行统计：144条唯一动作组，144条均CANDIDATE_NOT_AUTHORIZED。LEARN动作ACT010–017共8组。分布PREVIEW30、HUMAN17、DIRECT3、READ23、MIXED7、UI2、DRAFT_OR_PREVIEW25、HUMAN_REVIEW3、APPROVAL_PREVIEW31、HUMAN_EMERGENCY3。禁止把动作目录当已注册可用工具。

针对真实例题：学生选中Q26的公开解析→knowledge.search定位OS04→experiment.configure建立候选参数及预装状态→确认当前非考试、版本有效、普通确定性计算免费→返回权威run_ref、trace和验证结果→experiment.trace.control逐步播放→teaching.explain引用run_ref（主动AI按D14报价授权）→learning.task.prepare形成复习计划草稿（正式写入需本人确认）。不将模型生成文字当真实run或权威证据。考试锁启动后不交付旧解题结果；普通静态阅读不强制收费；OWNER可对来源和动画草稿做批处理，但独审和正式发布不由AI代办。

14项人工规则走查见CSV，是应答条件与预期结果，不是真实Agent或模型测试。保留原C37–43迁移缺口和全部审批、费用、隐私、考试锁、权限与发布门。不新增独立AI运行时。
