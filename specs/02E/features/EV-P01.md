# EV-P01 · Prompt与完整执行配置版本治理
状态：L1候选设计；实现与业务验收未执行。关联 O15/O12；P09/P10/P12/P29。

## 1. 产品目的与角色
AI研发与审核员；把Prompt、模型、RAG、工具及验证器当作同一个可重现系统，不允许只记录模型名。
## 2. 功能边界
编辑草稿属于本功能；不代替下一环节的独立审核或发布权限。实际状态由服务端证据决定。外部真实调用和生产变更不在本交付范围。
## 3. 操作流程
编辑草稿→检查模板变量、工具Schema、注入边界→构建不可变bundle manifest→审核→用于离线评测→质量资格签发→02B发布修订绑定；任何行为改变都生成新hash。
## 4. UI与视觉
ConfigDiffStudio：左版本目录，中央双栏diff与可折叠变量Schema、右变更影响和已绑定评测；敏感系统指令仅授权者读取；禁止展示密钥。显示上次已批准版本，不将保存视为上线。
## 5. UX及失败恢复
操作前展示当前环境与目标版本；读取失败保留上次成功结果并标时点，禁止把失败渲染为空数据。提交后返回资源ID或申请ID、状态和下一步；409需刷新版本，422定位字段，403不泄漏未授权对象。具体业务失败按下文与共享契约处理。
## 6. 前端组件与事件
ConfigDiffStudio(bundleId), TemplateEditor(allowedVars), BundleManifestPreview, ImpactDrawer；emit validate/freeze/requestReview；乐观锁 If-Match；保存冲突对比；运行中绑定旧bundle，不热改。
## 7. 后端服务与职责
BundleService/TemplateCompiler/ConfigHashService；Core持有approved bundle的精确hash及可读版本，AI对象存储保存加密模板，引用内容校验；无权变更模型release。
## 8. API契约
createBundle, getBundle, requestBundleApproval；字段/状态见 contracts/openapi.yaml，写操作幂等键绑定actor、环境、操作与canonical body；请求主体由认证解析，不信任客户端角色。
## 9. 数据库与索引
eval_bundle_versions（Core），关联model_catalog；manifest含adapter/model revision/prompt/tool/router/retriever/index/validator/tokenizer/sampling/teaching-policy及代码commit和部署镜像digest；哈希包含有序内容，不保存凭据。；DDL详见contracts，跨服务只传ID/hash/版本，不创建跨库外键。
## 10. 业务规则、事务与状态
编辑草稿→检查模板变量、工具Schema、注入边界→构建不可变bundle manifest→审核→用于离线评测→质量资格签发→02B发布修订绑定；任何行为改变都生成新hash。。按共享契约执行版本检查，冻结对象不得直接编辑。涉及审批的写入先创建已有owner_change_requests，只有独立执行器可生效。
## 11. AI融合
AI研发与审核员；把Prompt、模型、RAG、工具及验证器当作同一个可重现系统，不允许只记录模型名。 管理助手只读已脱敏的证据摘要，可草拟申请；不得替代金标、签发质量资格或绕过外呼门。
## 12. 算法及验证
规范JSON RFC8785候选；使用跨语言黄金向量验证序列化，禁止浮点配置（精确字符串或整数），hash不是匿名化；不可控上游别名标unverified，缩短资格期限并重复探测。
## 13. 计费与资源
本地编译0学生YC，评测使用平台预算；真实外呼仍依赖平台许可。
## 14. 权限、隐私、安全
AI研发与审核员角色最小权限；环境隔离、审计、对资源范围重新授权；数据集金标与生产用户内容不向普通运营公开。参见权限表与共同安全边界。
## 15. 验收测试
EV-P01-T01 修改Prompt使bundle哈希变化；T02 改工具版本使旧资格不匹配；T03 secret扫描拒绝；T04 同配置规范化跨语言一致；T05 无法确认上游版本不默认为一致；T06 未批准bundle不能用于生产。
以上业务场景全部 NOT_RUN，参考数学/门控测试不能代替真实服务。
## 16. 交付证据
实际组件截图、API契约测试、SQL迁移与并发测试、完整版本化报告及审计关联；达到L3/L4须提供真实命令、版本、输入、输出及失败记录。
