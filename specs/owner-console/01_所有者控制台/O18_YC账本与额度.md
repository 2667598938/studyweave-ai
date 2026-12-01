> D15现行产品补充：统一grant来源、月度发放幂等、独立购买额度及到期规则；Owner后台只计量不扣费。 详见 [会员与Token商业规则](../../../engineering-spec/global-audit/10-membership-token-commerce.md)。旧接口仍为候选，待统一迁移。

# O18 · YC账本与额度

- 所属空间：财务商业；原页面：A05 A06；前端路由 `/owner/o18`。
- 数据所有权：Core 管理授权、交易和发布；AI 域拥有运行数据；控制台只读投影，禁止跨库写。来源：`quota_grants,quota_reservations,quota_allocations,quota_ledger,task_budgets`（部分为本批新增候选表）。
- 权限：`owner.o18.read`；写操作需专项 request/review 权限与对象范围。

## 任务和交互
- 按账户查余额。
- 对账。
- 人工补偿申请。
- 冻结异常调用。
- 额度到期追踪。

## 前端实施
采用独立 OwnerShell；顶部环境与数据时间标签，主工作区采用本模块业务列表与详情抽屉，审批在独立对话框展示目标、原版本、变更差异、风险和理由。以 TanStack Query 或统一请求层管理 cursor、筛选、取消请求及403/409/429/503；返回列表恢复筛选和滚动。敏感数据不落 IndexedDB，不允许在浏览器缓存中持久化密钥。页面未接真实数据则显示未接入，不能以模拟值充当经营指标。

## 读取契约
`GET /owner/o18`；环境必填，日期、cursor、limit 可选；返回 typed items、next_cursor、as_of、freshness、environment、currency。候选行字段：
- `user_id`：id
- `available_yc`：int
- `reserved_yc`：int
- `used_yc`：int
- `unknown_reservation_count`：int

## 写入路径与失败
- POST `/owner/changes/grant-compensation`：user_id:id,amount_yc:int，加 target_version / reason；返回申请ID而非执行成功。
审批与版本冲突必须刷新并重新申请；网络失败查询申请ID及状态，不自动重发副作用请求；执行器以变更ID幂等，UNKNOWN进入人工对账。未实现的动作不能在生产界面显示为可执行。

## 特有验收
- O18-T01：总额守恒。
- O18-T02：并发不超扣。
- O18-T03：补偿追加记录。
- O18-T04：未知调用不盲释放。
- O18-T90：未授权角色、过期会话、环境错配都拒绝；审计中不出现凭据与私人全文。

## 边界
禁止UPDATE历史账本；按授权范围导出。

## 完成状态
L1 候选工程设计；未实现真实前端、业务服务、数据投影或测试。非本批动作尚待补齐详细接口。
