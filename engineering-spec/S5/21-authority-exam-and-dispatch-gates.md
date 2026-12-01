# S5-E1 统一安全权威与考试隔离（候选）
固定基线 4666910f4fb9a3f2e0f3b5fda1eccc033506e68a。实际核R2 core/ai schema及OpenAPI路径、02A INTEGRATION、02D core_additive、RTE-02、02F REVIEW_ADDENDUM、03F INTEGRATION、03G R2及23、S1 07/10、S5 R2。20为候选字段字典；不是DDL或已经实施的安全机制。
## 权威与作用域
每次受保护操作由Core解析真实session、principal、active role、环境、动作注册表、对象、用途及版本。角色是权限候选，须同时通过对象级ACL、环境、用途和资源状态，不以OWNER身份默认为私人正文授权；教师仅获批准班组/作业及允许汇总；服务主体用mTLS及workload scope，不能复用用户令牌冒充后台。浏览器、LLM、MCP tool annotation、缓存、页面flag均非授权。权限管理和D17配置经02F固定动作，禁止通用update接口。R/D/A/E区分；E仅已注册同步限制动作、fresh MFA/incident/审计，恢复独审；本人撤回不是Owner审批。低风险发布白名单尚未冻结。
候选principal_security_heads每主体/环境唯一权威守卫，authz/consent/exam/memory epoch分别递增；document ACL、来源权利、教学策略、release head仍独立权威。不能用一个用户ACL epoch替代多资源依赖；冻结snapshot引用明确源ID/版本/epoch/用途。新角色、跨环境、session撤销、已授权源变化必须使对应许可失效；非必要变化不无故撤回所有权限。不得以签名token有效期替代当前权限。
## 独立考试
选择保守MVP：同一学生、同一环境最多一个独立考试/独立检验锁，跨设备、会话和页面。原exam_runs复用；独立检验若沿learning_session发起，应关联同一权威exam run（非另一个锁）。Core事务锁security head→核规则与当前考试→冻结题版本/截止/评分政策→创建或恢复exam run→增加exam_epoch并写active exam ref→outbox。关闭页面、切换模型或对话不解除。提交、到期、明确放弃由Core权威转换；自动交卷仅服务器已收答案，断网草稿不保证收录；放弃保留曝光。不以退出恢复前一考试的旧许可，结束仍递增epoch；新请求重新授权。
按操作分类而非全页禁用：考试中允许本人合法作答/保存/交卷/计时/导航、停止AI、撤回授权、必要隐私控制及账务状态查询（不附答案）；禁止答题辅助、检索知识、AI解题、答案trace、旧聊天中受限教学正文、可用于解题的工具与私人资料学习访问。无法分类默认拒绝受保护内容/动作。考试锁未知不许新辅助；应急安全控制不因余额受限，不因考试锁未知阻止已鉴权且不涉及答案的撤权。平台只能保证本系统授权，不宣称阻止外部设备或此前已下载内容。
## 真实门及竞争
准备/领取/出站SEND_STARTED/教学发布/正文读取或引用下载各自进行当前权威检查；在Core同事务登记准入/发送门，不能先检查后把旧许可长期缓存。LOCAL_ONLY禁止所有第三方推理含OCR/embedding/rerank/审查；SELECTED只决定确需外部推理的模型，本地满足时显示真实路径，所选不可用不静默改选；这已是RTE-02规则，不是重新待决。考试、隐私、许可、验证优先于模式与费率。
发送门与考试开启/撤权竞争以Core提交顺序为边界：先阻断则拒绝新授权；先发送门则可能已发，不能声称撤回网络字节。尽力停止尚未发送及后续流；重新校验阻断新结果交付，记录真实成本，UNKNOWN保留hold，不免费重发。GenUI、浏览器缓存、SSE重连、导出和旧artifact采用同一授权，不能透过隐藏按钮代替服务端。收不到权威状态则受保护操作fail-closed。
## 锁序迁移
R2的release head→provider等→wallet→run control 与03G membership guard→source→handoff→index head、03F source/ACL→teaching policy→delivery均是既有局部偏序。候选新增release head（涉及有效配置才取）→principal_security_heads按主体稳定排序→私有membership guard→source/ACL等→各域后续锁；provider/账务分支不得在持wallet/run control之后再补取主体或源锁。紧急限制、本人撤回不等待异步队列；不得引入网络锁内调用。尚未逐条核所有旧事务的反向边，因此不是冻结全局锁序；存在不兼容路径时禁止并行上线，后续列完整锁图并用两个连接测试。
