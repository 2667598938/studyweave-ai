# PAR-10 · 解析版本审核、发布交接与撤回

## 1 产品目标与用户
保证索引只消费可追溯、可复现、已通过适用质量门的结构化解析版本。。使用场景：O05解析审阅、U14个人资料。

## 2 功能边界
解析READY只代表结构交接就绪，不代表知识正确或已发布。公共知识仍走03A血缘及知识审核；私人解析READY不对其他用户开放。

## 3 UI视觉与布局
RevisionReview 页面显示源版本、解析profile、差异、页级缺口、公式/表格待复核数量；发布按钮列出阻断项；旧版本可审计，不允许删除原始证据。

## 4 UX与前端组件
RevisionReview {revisionId}; editBlock, submitReview, approveHandoff(expectedVersion); compare(old,new); 列表显示DRAFT/REVIEW/READY/BLOCKED；409重新载入。

## 5 后端服务与职责
Core ParseRevisionService 组装不可变manifest，校验单元齐全、块hash、定位、权限epoch及复核；修订生成新revision；HandoffService原子更新指针及Outbox；03C只读当前有效版本。

## 6 API接口
POST /parse/revisions/{revisionId}/edits; POST /parse/revisions/{revisionId}/handoff; GET /parse/revisions/{revisionId}/blocks。字段及错误响应见 contracts/openapi.yaml。

## 7 数据库与数据所有权
parse_revisions, parse_blocks, parse_review_edits, parse_handoff_heads。Core权威写入，Python受控提交；表结构见SQL。

## 8 事务、状态及幂等
独立审核公共解析；私有材料可由本人接受不确定提取但标注用途；结构化交接不允许未处理关键错误；源撤回先权威阻断再异步清理；跨版本引用不可静默改写。

## 9 算法与处理策略
manifest按unit顺序规范化，SHA256固定；检查所有预期单元已终态成功、未解决严重问题为0、证据可定位；后续03C切块引用revision/block/span及epoch。

## 10 AI融合与费用
默认本地解析；仅明确需要模型推理的候选流程才走02F平台授权/预算/出站许可。私人资料的外部处理必须单独授权。 不依赖大模型即可完成本功能的基础路径。

## 11 安全、异常与恢复
每次预览、交接和检索使用前核验源权限；旧对象访问短时限域；删除传播交由03G，03B先停止读取。

## 12 验收用例
- PAR-10-T01：缺页拒绝；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-10-T02：源撤回拒绝；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-10-T03：严重错误未解决拒绝；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-10-T04：旧版本重放拒绝；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-10-T05：审批通过后可交接；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-10-T06：重复交接不重复事件。；测试环境执行，记录请求、结果和相关持久化证据。

## 13 交付证据与阶段
L1候选设计；正式代码需提供真实页面截图、API回执、SQL事务记录、错误回归及CI测试。参考解析器仅覆盖指定样板，不替代生产验收。
