# O05 · 七科知识CMS

- 所属空间：教学内容；原页面：A02；前端路由 `/owner/o05`。
- 数据所有权：Core 管理授权、交易和发布；AI 域拥有运行数据；控制台只读投影，禁止跨库写。来源：`subjects,knowledge_points,knowledge_versions,source_registry,review_records`（部分为本批新增候选表）。
- 权限：`owner.o05.read`；写操作需专项 request/review 权限与对象范围。

## 任务和交互
- 按考纲检查覆盖。
- 编辑草稿。
- 审核。
- 版本比较。
- 撤回。
- 重建索引。

## 前端实施
采用独立 OwnerShell；顶部环境与数据时间标签，主工作区采用本模块业务列表与详情抽屉，审批在独立对话框展示目标、原版本、变更差异、风险和理由。以 TanStack Query 或统一请求层管理 cursor、筛选、取消请求及403/409/429/503；返回列表恢复筛选和滚动。敏感数据不落 IndexedDB，不允许在浏览器缓存中持久化密钥。页面未接真实数据则显示未接入，不能以模拟值充当经营指标。

## 读取契约
`GET /owner/o05`；环境必填，日期、cursor、limit 可选；返回 typed items、next_cursor、as_of、freshness、environment、currency。候选行字段：
- `knowledge_id`：id
- `subject_code`：str
- `version_id`：id
- `state`：str
- `license_status`：str

## 写入路径与失败
本批仅定义只读投影；编辑、审核、导出等沿用对应 R2 域接口或列为待细化，不提供通用写接口。
审批与版本冲突必须刷新并重新申请；网络失败查询申请ID及状态，不自动重发副作用请求；执行器以变更ID幂等，UNKNOWN进入人工对账。未实现的动作不能在生产界面显示为可执行。

## 特有验收
- O05-T01：许可未知阻断。
- O05-T02：发布指针与outbox同事务。
- O05-T03：旧版引用可追溯。
- O05-T90：未授权角色、过期会话、环境错配都拒绝；审计中不出现凭据与私人全文。

## 边界
作者不得审核自己的版本；正式内容人工复核。

## 完成状态
L1 候选工程设计；未实现真实前端、业务服务、数据投影或测试。非本批动作尚待补齐详细接口。