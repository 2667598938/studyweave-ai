# SRC-04 · 采集任务、租约及断点恢复

状态：L1候选工程设计；未实现生产业务。

## 1. 产品需求

批量采集会出现断网、重复调度、版本变化和Worker崩溃，不能产生重复源快照或在授权失效后继续处理。

## 2. 功能边界

按资源单条采集；批量任务是多个单条任务的组合（本批不建设跨资源原子批事务）。手动与定时任务共用入口。无权限不入队；任务并不等于下载成功。

## 3. UI视觉规格

后台「采集队列」：任务ID、来源、策略版本、状态、进度、尝试数、最近错误、下次调度；详情时间线展示领取、下载、校验、提交、失败。支持取消未完成任务、重试已确认安全失败，未知对象进入清理队列。移动端展示状态列表。

## 4. UX与业务操作路径

请求→Core预检并持久化QUEUED→worker领取lease/fence→下载到隔离区→提交对象receipt→重新检查授权及版本→创建快照并完成。取消提交前使旧fence失效；如果对象已经上传但未提交，按孤儿对象清理。

## 5. 前端实现

IngestQueueTable、IngestJobDrawer、JobTimeline、FetchRetryDialog；props job, attempts, canCancel；emit cancel(id,version), retry(id,version)。UI不以进度条100%代表成功。

## 6. 后端实现

Java IngestJobService与JobClaimService管理状态及fence；Python FetchWorker只完成下载与receipt，回调Core。使用MySQL SKIP LOCKED候选及短租约，重试以新任务尝试号计，不覆盖旧证据。

## 7. API接口

kgCreateIngestJob、kgGetIngestJob、kgCancelIngestJob、kgRetryIngestJob、kgClaimIngestJob、kgCommitSnapshot。worker接口mTLS+workload token，不能学生调用。

## 8. 数据库

kg_ingest_jobs保存source、policy、rights_epoch、requester、状态、fence、lease_owner/until、attempt、request_hash；kg_ingest_attempts记录结果及临时对象；事务复用outbox和idempotency_records。

## 9. 业务规则与事务

QUEUED→LEASED→COMMITTED/FAILED/CANCELLED；租约超时未有业务提交可重新领取，旧fence禁止提交；取消与提交同锁串行。若DB响应丢失，按job_id查询已提交快照，不重新发布。外部下载可重复，正式快照幂等。

## 10. AI融合

不需要大模型；源内容只进入隔离区，禁止在抓取后直接让LLM阅读。

## 11. 算法与性能

退避带jitter，候选最大3次、每域并发2、单文件50MiB（配置可降，非实测）；HTTP永久拒绝不重试；校验ETag/commit、内容hash，避免用304制造新快照。

## 12. 计费

平台带宽预算；不扣YC；任务列表真实记录重试字节，不能把未完成下载当知识产量。

## 13. 权限与安全

worker只具备读批准资源和写隔离对象权限，不能读学生文档或发布知识；回调必须匹配lease owner/fence、签发对象前缀及实际对象hash。

## 14. 失败与恢复

重试只复用已审批策略且权利epoch一致；授权变化新任务；对象不存在/哈希不符则失败，不写source_registry；孤儿GC按保留期清理且检查引用。

## 15. 验收测试

|ID|场景|操作|预期|
|---|---|---|---|
|SRC-04-T01|两个worker同时领取|同任务并发|最多一个有效fence|
|SRC-04-T02|旧worker回调|租约被新worker领取|409，无新快照|
|SRC-04-T03|权利处理中撤回|下载结束前epoch变化|拒绝提交，临时对象清理|
|SRC-04-T04|取消提交竞态|双事务竞争|恰有一个最终结果|
|SRC-04-T05|重复回调|相同job与hash|返回同一snapshot ID|
|SRC-04-T06|回调异载荷|同job不同hash|冲突不覆盖|
|SRC-04-T07|DB应答丢失|成功提交后网络断开|查询同job恢复结果|

## 16. 交付证据

提交前端实际截图及交互测试、后端请求/响应、SQL迁移与事务测试日志、权限拒绝证据、异常恢复记录。参考策略测试不能替代这些真实验收。以本功能全部测试编号逐项回填证据路径，不允许只写“已完成”。
