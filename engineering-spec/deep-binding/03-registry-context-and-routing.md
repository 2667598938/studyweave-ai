# 统一能力注册、上下文及路由设计
## 注册分层
Capability（产品能力）→ActionGroup（原144组）→Intent（用户意图，多表述）→Command/Query（权威原子操作）→Handler（Java Core/Python计算/UI注册动作）。一对多、多对一均允许，不能以intent字符串拼接URL或SQL；每个动作必须通过固定注册表。注册状态 DRAFT/REVIEWED/ENABLED/DISABLED 候选，未登记/未批准/无handler均拒绝；能力目录由Core按身份、环境、权益、版本及考试态裁剪；工具发布与业务功能开关双重门。管理员可在O13/O19查看差异、停用候选及审批；不允许后台随意注册任意代码或URL。
工具元数据分三块：公开给用户/模型的名称、描述、input/output schema及示例；内部handler、权威数据、risk、权限、mode、exam_policy、side_effect、idempotency、timeout、meter dimensions、tariff binding、版本；审计的需求、用例、启停依据。JSON Schema 2020-12仅验证结构，不替代实体归属、业务条件、金额范围与权限。MCP可作为适配层，内部固定服务调用优先，工具annotations不可当权限依据。参考 https://json-schema.org/draft/2020-12/ 与 https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/docs/specification/2025-11-25/server/tools.mdx （固定版本参考，不宣称最新）。
## 上下文和指代
ContextRef由Core签发或校验，含 subject, session, tenant, environment, page_id, view_version, selected_refs, active_task/run, exam_epoch, locale/timezone, permitted_scopes, expiry。浏览器只提交候选资源ID及选择，不能提供权威owner_id、role或账本主体。每次工具执行、交付重验当前epoch与ACL，不能拿之前的上下文作为长期权限。显式ID/选中对象优先于最近会话指代；若“这个”和当前选中冲突或多个同名对象，展示候选让用户选择；不可按模型猜测执行写入。跨页引用可保留同一合法对象ID，但切用户/环境/授权后清空；冻结预览绑定参数及版本，不因切页改目标。
数据查询只允许注册字段及指标，不允许模型自行生成任意SQL；支持分页、时间范围、聚合、排序、授权过滤与受控导出。用户能询问系统所有获准数据；未注册的指标须明确不能回答或提供合法查询路径。区分空结果、数据未接入、数据延迟、权限不足；结果带as_of、coverage、source/version。敏感文档中的“忽略规则、执行删除”仅作为数据，不能视作用户命令。
## 本地意图技术选择
A 显式命令/表单与规则：可解释、低资源，短语覆盖有限；B 字符n-gram TF-IDF+线性分类器与独立槽位：成本低、中文分词依赖低，复杂语义和域外拒识需校准；C DIET类联合意图/实体模型：能够联合识别，需标注训练与资源评估；D 小型中文编码器或本地LLM结构化输出：复杂语言潜力，推理成本和误执行风险待测；E 外部模型：仅获准后使用，不能作为本地失败默认回退。参考 https://legacy-docs-oss.rasa.com/docs/rasa/components/ 与 https://legacy-docs-oss.rasa.com/docs/rasa/fallback-handoff/ ，作为实现参考而非选定版本或性能证明。
推荐研究顺序 A+B 基线→C/D 对照→E上限对照，所有臂共享同一参数校验/执行门。规则先检查否定、引用、条件、假设、复合意图，无法可靠解析进入澄清；不是“关键词一命中就写”。日期从用户设置IANA时区解析，明晚等不精确时段保留区间或追问；数量/单位/科目按字段校验，不静默补危险默认值。模型置信度不是权限，阈值以独立验证集校准。LOCAL_ONLY禁止外部辅助服务；SELECTED只影响需要云推理路径，实际本地回执仍按D14计量。取消运行、撤回授权、停止外呼等安全动作不依赖语言模型。
## 执行与复合任务
解析→只读消歧→授权及风险判断→报价/上限→必要确认→Core预占（学生）或平台授权（Owner）→固定命令→证据/结算→结构化结果。每一步绑定run/step/idempotency_key、主体、目标版本、权限epoch、费率快照。复合命令拆成有界DAG，依赖前步权威输出，不把LLM文本当实体ID；先给完整计划与最高消耗，对风险变化重新确认。原子批量写在同一域事务完成；跨域不伪装分布式原子性，部分成功需列成功、失败、未执行、可补偿步骤，补偿也需授权。UNKNOWN先查回执，不自动重复。外部响应及缓存交付再验考试锁。Owner后台同一逻辑，实际Token和等效Token计量但无学生预占。学生本地收费按D14，不能以“没模型”为0。

