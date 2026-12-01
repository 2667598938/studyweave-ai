# Java Core · 领域、业务事务与实现方式

## 架构
Java 21 / Spring Boot 3.x 为候选基线；依赖版本在P00后冻结，Spring Security、MyBatis或JPA二选一（建议MyBatis清楚控制SQL）。模块化单体先行，包 `com.yanshi.core.{identity,learning,knowledge,personal,commerce,admissions,community,platform}`，每域 `api/application/domain/infrastructure`。Controller只解析DTO、认证与错误映射；Application编排权限、事务、领域服务；Domain保存不变量；Repository仅当前域访问。跨域通过明确应用接口，不直接访问对方Repository。异步CPU/IO任务由worker执行；不可在事务内等待模型、对象存储或支付网络。

|模块|核心应用服务|写入所有权与并发|
|---|---|---|
|identity|AuthService, ConsentService, ProfileService|users/session/consent/profile；refresh rotate，授权撤回事件|
|learning|PlanService, FocusService, AttemptService, ExamService, ReviewService|plan版本CAS；会话锁、交卷幂等、事件与尝试同事务|
|knowledge|SourceService, ContentReviewService, PublishService|source/knowledge/question/scene版本，审核hash绑定；公开指针原子切换|
|personal|NoteService, DocumentService, SyncService|note版本、资料ACL、单用户sync序号、墓碑|
|commerce|OrderService, PaymentService, GrantService, ReservationService, ReconcileService|MySQL权威，Redis仅限流/预检，补偿流水|
|admissions|SourceSnapshotService, WatchService|官方来源hash、年度/专业代码、差异通知|
|community|GroupService, SharingService, ModerationService|成员/角色、共享范围、撤权通知；审核日志|
|platform|ApprovalService, OutboxPublisher, AuditService, IncidentService|一次性确认、租约、事件重放与事故追溯|

## 请求链与权限
Spring Security 验证签名、issuer、audience、exp；从principal取userId，不信客户端身份。RBAC判角色，ABAC判断资源归属、授权范围、班组、当前独立测验及内容状态。读对象先查询带owner/ACL约束的资源，不在读取后再过滤。服务间短期凭证与独立scope，Python不能伪造userId。后台审查员和发布员角色分离，资金权限独立。错误返回统一code，不泄露内部异常。日志traceId、operationId、结果、耗时；不要记录密码、密钥、完整聊天与答案。

## 关键代码骨架（伪代码，不是运行实现）
```java
@Transactional
public CommitReceipt commitPlan(Principal actor, CommitRequest req) {
    var plan = plans.lockByIdAndOwner(req.planId(), actor.userId());
    var draft = previews.lockValid(req.previewId(), actor.userId());
    approvals.consumeBound(actor, req.confirmationToken(), draft.argsHash(), plan.version());
    if (plan.version() != req.baseVersion()) throw new VersionConflict();
    plan.applyValidatedPatch(draft.patch());
    plans.updateWithVersion(plan);
    outbox.append(PlanCommitted.from(plan));
    return receipts.saveIdempotently(req, plan);
}
```
实际实现先查幂等回执（同键同请求hash）；重复调用不能再次消费确认。锁顺序在所有相关服务一致。事务抛异常整体回滚，确认consume与更新同事务。优化求解在事务之外；commit再次验证固定日程、时长、冲突与当前版本。

## 定时器和考试
专注状态 CREATED/RUNNING/PAUSED/FINISHED/CANCELLED；开始、暂停、继续、结束使用同一 transition，服务器时间和片段作为权威。客户端离线发生时间须校验未来时间、重叠、上限，异常交用户确认；不把设备挂机时间自动当有效时间。考试 ACTIVE→SUBMITTED→GRADING→GRADED；截至时间由服务器判断，所有提交记录固定题目版本；答案与解析独立授权。严格考试锁在用户层和资源层生效，AI在所有入口拒绝相关解题工具、RAG、历史答案；不能保证阻止用户去外部工具作弊。评分人工/自动分开，无法判定为PENDING，不假判。

## Outbox、任务与缓存
业务事务写outbox；worker以 SELECT FOR UPDATE SKIP LOCKED 获取批次，设置lease和attempts，提交事务后推送Redis Streams；发布成功标记，进程崩溃可重复投递，消费inbox去重。每条job使用fencing token避免过期worker提交。重试区分429/暂时网络失败与业务错误；指数退避+jitter，最大次数后DLQ并人工重放。Redis cache-aside，权限撤销不能只靠TTL；资金余额永远从MySQL确认。分布式锁只作协调，不替代唯一键、CAS、事务约束。

## 构建与测试
Maven wrapper、固定Java版本、Flyway迁移；JUnit + Testcontainers MySQL/Redis。为事务边界写真实并发测试，不用H2推断MySQL锁语义。连接池、事务超时、线程池、请求上限、队列长度配置化；记录慢SQL、锁等待和饱和度，先测后调。CI禁止调用真实支付、真实模型和生产数据库。上线前验证数据修复脚本与回滚。
