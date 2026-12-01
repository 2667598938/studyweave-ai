# O13 · Agent与任务控制

- 所属空间：AI与算法；原页面：A09 A08；前端路由 `/owner/o13`。
- 数据所有权：Core 管理授权、交易和发布；AI 域拥有运行数据；控制台只读投影，禁止跨库写。来源：`agent_runs,tool_runs,owner_policy_versions`（部分为本批新增候选表）。
- 权限：`owner.o13.read`；写操作需专项 request/review 权限与对象范围。

## 任务和交互
- 筛选失败任务。
- 取消。
- 查看脱敏trace。
- 安全重试。
- 停用工具。

## 前端实施
采用独立 OwnerShell；顶部环境与数据时间标签，主工作区采用本模块业务列表与详情抽屉，审批在独立对话框展示目标、原版本、变更差异、风险和理由。以 TanStack Query 或统一请求层管理 cursor、筛选、取消请求及403/409/429/503；返回列表恢复筛选和滚动。敏感数据不落 IndexedDB，不允许在浏览器缓存中持久化密钥。页面未接真实数据则显示未接入，不能以模拟值充当经营指标。

## 读取契约
`GET /owner/o13`；环境必填，日期、cursor、limit 可选；返回 typed items、next_cursor、as_of、freshness、environment、currency。候选行字段：
- `run_id`：id
- `state`：str
- `step_count`：int
- `updated_at`：datetime

## 写入路径与失败
- POST `/owner/changes/cancel-agent`：run_id:id，加 target_version / reason；返回申请ID而非执行成功。
审批与版本冲突必须刷新并重新申请；网络失败查询申请ID及状态，不自动重发副作用请求；执行器以变更ID幂等，UNKNOWN进入人工对账。未实现的动作不能在生产界面显示为可执行。

## 特有验收
- O13-T01：UNKNOWN不盲重试。
- O13-T02：取消不重复扣费。
- O13-T03：测验隔离跨会话。
- O13-T04：危险工具仍需用户确认。
- O13-T90：未授权角色、过期会话、环境错配都拒绝；审计中不出现凭据与私人全文。

## 边界
不直接修改运行状态；通过runtime命令执行。

## 完成状态
L1 候选工程设计；未实现真实前端、业务服务、数据投影或测试。非本批动作尚待补齐详细接口。