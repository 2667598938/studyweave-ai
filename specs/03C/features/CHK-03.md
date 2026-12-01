# CHK-03 父子分块与证据血缘

**成熟度：L1候选设计；参考程序范围见QA。**

## 1. 产品目标
将小块召回与完整上下文阅读分离，每个答案证据可回到原文。

## 2. 边界与依赖
不提供03D排序或03F正确性判断；不把父块相邻内容默认视为相关。

## 3. 主操作流
查看子块→展开父段→点证据定位→显示邻块关系→按授权选择上下文。

## 4. UI布局与响应式
左侧父子目录，主栏原文高亮，底部证据列表；页码按UI从1展示，存储0-based；移动端折叠面板。

## 5. UX交互与状态
证据点按序排列，源已撤回时显示不可用而非缓存；上下文超预算优先保留原子组。

## 6. 前端组件与事件
ChunkTree、EvidenceDrawer、SourceBreadcrumb；JS UTF-16转换为Unicode code point；不自行推断PDF坐标。

## 7. 服务端职责
Core签发可读scope、批量核验；AI ChunkProjectionService读取候选片段并维护parent links；父子关系仅同set。

## 8. API契约
GET /internal/v3/index/read-snapshot/{id}; POST /internal/v3/index/evidence/check; manifest提交。

## 9. 数据库与数据所有权
sw_chunk_bindings parent_chunk_id、sw_chunk_spans；Core sw_chunk_sets关联handoff；read snapshot短期内存/签名凭据，不持久化用户原文。

## 10. 算法与计算策略
父层：章节或语篇段；子层：完整可独立召回单元；重叠定位与去重按block id/span而非仅字符串；展开时按预算剪裁可选邻块，原子组不拆。

## 11. 业务规则与不变量
父子同set且无环；span end exclusive；表格/图使用whole-block定位或03B后续复合定位；canonical hash跨语言测试后冻结。

## 12. AI与计费
仅必要语义组标记可AI辅助，不能生成不存在的引用；不额外收费给学生。

## 13. 权限与安全
读取父、子和邻块分别验证ACL；缓存键绑定scope、generation、epoch及权限；不给用户内部对象路径。

## 14. 异常及恢复
原文缺失、已删除、旧版本或坐标不支持，报告不可定位并拒绝正式引用；不猜测证据。

## 15. 验收口径
父子无跨租户、Unicode定位一致、过期引用拒绝；完整树尚未参考实现，仅标题上下文和组span实际验证。

## 16. 独立验收用例（均为计划中的真实业务测试，NOT_RUN）

| ID | 场景 | 前置/输入 | 预期结果 |
|---|---|---|---|
| CHK-03-T01 | 展开父块 | 子块与父块同set | 返回获准的完整上下文 |
| CHK-03-T02 | 父子跨scope | 私有父/公共子 | 拒绝 |
| CHK-03-T03 | UTF字符 | 含emoji与中文 | 偏移准确 |
| CHK-03-T04 | 父链成环 | A→B→A | 提交拒绝 |
| CHK-03-T05 | 来源撤回 | 旧span缓存 | 不可返回 |
| CHK-03-T06 | 权限变化 | 候选取得后收紧 | 最终核验移除 |
