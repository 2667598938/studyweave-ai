# T1：数据模型、授权查询与指标 R3
## T1.01 数据源注册
区分 DOMAIN_PROJECTION（域内权威只读投影）、EXPERIENCE_RECORD（非权威运营对象）、APPROVED_PUBLIC_ASSET（获准公共资料）、AGGREGATE_VIEW（注册指标）。每 source_id 注册 owner_domain、schema_rev、grain、primary_identity、allowed_purposes、row_policy_ref、field_policy、allowed_filters/sorts/groups、join_edges、export_policy、retention、freshness/watermark、unit、lineage、revoke_dependencies。数据连接器仅引用注册能力，禁止任意SQL、任意数据库连接、浏览器传入tenant/actor、任意URL或直接读取真实用户私材。学习时长/掌握度/权益取各自域，不通过运营记录计算替代。

## T1.02 逻辑记录与字段约束
记录公共头：record_id、model_id、schema_rev、tenant、env、subject_scope、purpose、record_rev、retention_ref、created_at、updated_at、auth_epoch；字段映射以 field_id 为键。不可编辑系统头；引用包含 target_type、target_id、target_revision（若固定语义）、relation_id，不承诺目标有权限。继承14种字段类型及原候选上限，不将64KiB/32字段/4096字符等视为生产通过。integer、decimal区分精确单位；日期无时刻不可自动补午夜；枚举退役不复用ID；禁止NaN/Inf、金额/YC自由输入成为权威、隐式转型。输入端同时校验字段允许写、目的和权威范围。表单验证失败返回合法可见字段的错误，不通过错误内容透露隐藏属性。

## T1.03 变更迁移矩阵
| 变更 | 读旧版 | 写新版 | 发布阻断/恢复 |
|---|---|---|---|
| 加可选字段 | 旧记录MISSING | 允许合法值 | 无实际回填不宣称已填 |
| 显示名改变 | 稳定ID相同 | 同ID | 不改旧审计快照 |
| 可选→必填 | 旧记录显式缺失 | 新写必须有值 | 所有适用记录验证/合法补值未完成阻激活 |
| 类型/量纲改变 | 旧ID保留 | 新ID及显式转换 | 不兼容/舍入/溢出隔离；无转换不能继续 |
| 退役枚举 | 可合法解释旧ID | 禁止新增退役值 | 不重编码为其他值 |
| 退役字段 | 仅合法历史读取 | 禁止新收集 | 派生缓存失效；保留/删除义务单列 |
| 收紧权限 | 按当前门读取 | 拒绝旧授权 | 不允许适配器绕回旧策略 |
| 关系变更 | 明确旧语义 | 新关系注册 | 扇出/基数变化需查询依赖复审 |
迁移状态 PREPARED、PENDING、APPLIED、FAILED、UNKNOWN；稳定键 migration_id+record_id，record_rev CAS；CAS冲突重新读取最新记录合法转换，不能用旧回填覆盖用户修改。回执关联前后版本及错误类别，不暴露私人字段。逻辑迁移研究不选择物理数据库、不写DDL，S7-B02保留。

## T1.04 查询编译与结果安全
查询定义：query_id/rev、source refs、typed params、authorized projection、predicate AST、relation refs、sort keys+stable id、group grain、aggregate unit、window、page size、resource budget、purpose、cache/retention、output_schema。编译时锁定来源/字段/关系/输出版本；运行时验证调用主体/用途、row & field permission、关系两端独立授权，再筛选、分组、聚合、排序与分页。用于筛选/排序/分组但未输出的字段仍需要相应用途权限。若数据库执行计划未能证明授权前置，不开放查询；运行时错误不泄露未授权数量或主键。全局 Owner 查询非天然全权。关系不默认允许跨域私有联接。

关系一对多先固定主粒度，再分别聚合至该粒度后连接；若实际基数与注册不符拒绝并提示维护者，不能静默去重错误业务事实。SUM必须相同单位/币种/时窗，RATE必须明确分子、分母、成熟窗、水位；零分母不给0%，未知覆盖率不给精确结论。COUNT仅在已授权全集且完整水位时返回真实0。保留授权过滤后得到的统计范围，不将部分可见总体当全站。小样本、反复切片差分、联接识别需O23策略，不冻结新阈值。

## T1.05 缓存、游标、导出
缓存至少绑定env、actor/scope、purpose、auth_epoch、query/schema/policy_rev、规范参数摘要、snapshot/watermark。命中后送达前重验权限和撤回；跨主体缓存必须证明等价范围才可共享，默认不共享。分页游标不可客户端篡改，绑定查询版本、稳定排序、scope、epoch、参数、快照及有效期；禁止只传 offset 推断精确完整集。并发变更导致无可保证快照时显示近实时、页间可能变化，禁止用页累计冒充精确总量。导出是独立注册义务，生成/下载/恢复时重验授权，版本与范围记录；拒绝已撤权的文件领取；不把缓存删除当所有副本删除。

## T1.06 设计工作台
数据源选择器显示权威、粒度、用途、版本、最后水位；不可授权字段不出现（对维护者仅显示获准的元数据）。关系面板明确1:1/1:N、所需策略、扇出警告。查询画布为“源→字段→关系→过滤→聚合→排序→分页→预览”，右侧显示输出契约、当前权限与依赖，数据预览使用合成fixture，按正常/缺失/撤权/过期/基数异常切换。错误定位query_id/field_id；禁止展示真实私材、禁止一键将原始SQL发布。变更对比列出下游规则、流程、页面；所有阻断可查看证据与建议修复，不自动升级权限。
