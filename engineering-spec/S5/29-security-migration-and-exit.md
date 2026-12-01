# S5 R4 合并边界与退出
基线 4666910f4fb9a3f2e0f3b5fda1eccc033506e68a。E工作包13项整改归属：
|冲突|本轮文件|处理方向|
|---|---|---|
|C04|22 + 25|upload intent types and migration|
|C05|21 + 24|cross-session authority gate|
|C06|23 + R3|offline evidence eligibility|
|C08|22|private document sharing disabled MVP candidate|
|C11|23|progress only until verified release|
|C19|21|preserve RTE-02 existing SELECTED|
|C20|21|claim, send and delivery recheck|
|C21|21 + 24|action not whole-page lock|
|C43|21/22/23|independent source and delivery checks|
|C44|20/23|registered component versions|
|C45|23|coverage stage denominator|
|C46|23|fixed content commands and release|
|C47|20/22/25|memory head and withdrawal markers|
均LOGICAL_CONTRACT_CANDIDATE，未关闭、未执行迁移。20含28个候选实体变更，25含11操作，26含6事件，24含12个动作族。仅选择关键API片段：不替代03G R2完整23操作及03F旧接口，上传授权引用获取、本人记忆列表/搜索、内部签名/权限、全账户/会话删除、内容写入与组件Schema详细实现仍缺。/v3/kb路径按03G原合同保留，与/api/v1基址的兼容策略在统一OpenAPI合并时定，不另建第二权威服务。/exams/active-gate静态路径优先于/{exam_id}。事件均内部outbox候选，不直接暴露主体/私人正文；沿原event_key和seq合同。25的JSON Schema形状不替代真实领域授权，版本字符串范围/expiry/状态联动及隐私投影须服务校验。
27实际运行14项结构/合成断言，枚举简化模型11520种输入组合，0条已编码不变量违反。模型由作者定义，未接真实服务、无独立测试、无统计代表性；不能把零违反当安全证明。28的30项集成验收均NOT_RUN。没有业务代码、DDL执行或外部模型/数据库/浏览器测试。未核全仓锁图、签名及数据清理真实性；保守独立考试策略、私有跨owner分享不开放为本轮候选。C19已有RTE-02语义明确，不再作为新产品待决；现有S1 07历史措辞后续统一。
后续S6剩余商业、院校、社区教师、客服及政策裁决，随后全域动作追踪、OpenAPI/DDL/event合并与独立检查，再进行全量高保真及工程交接。停止新增专项。
