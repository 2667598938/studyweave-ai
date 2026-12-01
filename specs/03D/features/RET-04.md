# RET-04 · RRF多路排名融合

状态：L1候选规格；不得视作生产完成。

## 1. 产品目标
融合不同量纲的候选排名，保留来源路线、原始名次和重复关系。

## 2. 业务范围与边界
同一检索请求内所有路线必须共享同一权限快照与语料世代集合；每条路线按chunk id去重并稳定排序。不得混合跨用户或不同版本结果。

## 3. 正常业务流程
AI FusionService校验路线回执状态、generation set hash和已授权ID，计算RRF；缺路时按已批准降级策略处理。；按 API 约定输出；最终结果以权威版本与记录为准。

## 4. UI布局
调试抽屉三列显示各路rank及融合rank；可点击候选查看贡献，不把融合值显示为正确概率。

## 5. UX交互
RouteRankTable、FusionExplanation；修改c只提交策略版本草稿；示例模拟与正式run分开。

## 6. 前端组件与状态
RouteRankTable、FusionExplanation；修改c只提交策略版本草稿；示例模拟与正式run分开。；明确 loading/empty/error/stale 四类界面。

## 7. Java Core职责
Core提供身份、授权快照、策略版本及审计；不直接执行检索模型。

## 8. Python AI职责
AI FusionService校验路线回执状态、generation set hash和已授权ID，计算RRF；缺路时按已批准降级策略处理。

## 9. API契约
POST /internal/v3/retrieval/runs/{id}/fuse；传已保存routeReceiptIds；响应fusionReceiptId、missingRoutes、candidateIds。

## 10. 数据库与字段
sw_retrieval_route_receipts（FUSION），sw_retrieval_hits原始rank/score；完整版本引用不可变。

## 11. 算法与参数
RRF(d)=Σ1/(c+rank_r(d))，c=60候选。不同路线的BM25、cosine不可直接相加；同一路变体先去重合并；分区结果不能因分区数量多得到更多投票，分区内排序合并需单独评测。

## 12. 计费与资源
本地融合0 YC；禁止因失败自动开启收费路线。

## 13. 安全与隐私
融合之前再次核对路线快照hash；不信任客户端上传的rank；检测重复id、NaN、无限值。

## 14. 异常恢复
某路线失败可标DEGRADED；混用世代→409；全部无有效候选→EMPTY；不能将超时记录为正常无结果。

## 15. 测试证据
固定候选列表手算RRF、缺路处理、去重及rank一致性。

## 16. 验收标准
以下场景均为计划中的集成验收，参考逻辑测试另列：
- RET-04-AT01: 两路重合贡献
- RET-04-AT02: 路线重复ID拒绝
- RET-04-AT03: NaN拒绝
- RET-04-AT04: 缺一路可追踪
- RET-04-AT05: 世代不一致拒绝
- RET-04-AT06: 分区不重复加权
