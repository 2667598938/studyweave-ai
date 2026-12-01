# 首个真实纵向切片：今日学习 → 二叉树 → 独立测验 → 复习

## 范围与前置
此切片用于先打通工程，而不是做一个独立演示站。前置：P00最新源码审计、视觉基线批准、Core/AI契约冻结、权限与内容来源审核。测试环境使用独立账号和原创样例，明确标记fixture。七科后续共用框架，不以此样例冒充全部考纲覆盖。

## 1. 从今日工作台到专注学习
U04请求 `GET /api/v1/dashboard/today?date=2026-12-01`。服务器由认证档案确定时区，按当地日界换算UTC范围，查询已授权任务、待复习队列及专注片段。任务项显示任务ID、标题、预计秒数、状态、版本；不虚构完成率。点击继续学习跳转U32，缺少会话则POST `/learning/sessions` 固定审核通过的知识版本。开始计时POST `/focus/sessions`，以幂等键保护重复点击。页面以服务器状态恢复；同一会话两个设备同时暂停，CAS只能一个成功。暂停不等于任务完成，用户结束时可选择是否完成任务。

专注统计参考查询逻辑（参数由服务端校验，伪SQL，不能直接用当前字段名假定旧库兼容）：
```sql
SELECT COALESCE(SUM(TIMESTAMPDIFF(SECOND,
  GREATEST(seg.started_at, :utc_from),
  LEAST(COALESCE(seg.ended_at, :server_now), :utc_to))), 0) AS active_seconds
FROM focus_segments seg JOIN focus_sessions s ON s.id=seg.session_id
WHERE s.user_id=:authenticated_user
  AND seg.started_at < :utc_to
  AND COALESCE(seg.ended_at, :server_now) > :utc_from;
```
在线显示活动会话须明确暂估；后台有效时长按结束片段及经核验的离线记录结算。须防止重叠片段；测试DST、跨午夜和暂停。实际查询根据EXPLAIN与索引调整。

## 2. 知识渲染与真实动画
加载知识点及固定版本，读取合法SceneSpec，组件白名单 `algorithm.tree.inorder`。教学场景先展示预测问题，再由用户选择单步或自动播放；树图、代码行、调用栈与输出来自相同trace，不各自维护独立算法。计算示例（可见算法事件，不是AI内部推理）：
```text
enter(4) → enter(2) → enter(1) → visit(1) → return(1)
→ visit(2) → enter(3) → visit(3) → return(3) → return(2)
→ visit(4) → enter(6) → ... → return(4)
```
完整trace还须明确空子树、调用返回和语句位置；测试使用固定树而非随机屏幕节点。组件状态从参数、seed及step index派生；参数变更触发新trace，停止旧动画。不同速度不影响输出序列。

## 3. AI上下文与免费查询
U32 Copilot只提交 page_id、knowledge_version_id、选区和实验当前公开状态。用户问“今天学了多久”，HYBRID匹配 `learning.duration`，调用Core接口并直接模板渲染。断言网关供应商调用计数为0、quota ledger无新增、回执真实标记LOCAL/0 YC。用户问“为什么中序遍历的输出是这样”，若审核讲义已涵盖，可返回本地知识；深度个性化讲解才进入云端授权。传给模型的知识证据不含独立试题答案。使用指定模型也不必为简单查询付费。模型产生场景DSL时白名单验证，未知组件拒绝并降级为文字或已审核动画。

## 4. 独立验证与学习证据
进入 INDEPENDENT 后服务端写入锁状态，禁止任何AI入口获取当前测验答案/提示，公开题目DTO不返回answer_key。客户端先保存草稿，再提交固定client_attempt_id。服务器从会话、题目版本与提示历史决定证据类型，不能依赖客户端声明“独立”。同一attempt重复提交返回同回执，答案不同复用ID返回冲突。评分和证据事件同事务或以持久化任务推进；需要人工评分时返回PENDING。交卷解除考试锁后反馈，错误时进入错题队列，不自动生成所谓100%准确的错因。BKT更新使用真实独立作答；FSRS队列使用其版本化调度器；新题复测与原题分离。会话结束更新今日任务及个人报告，不以动画点击为掌握证据。

## 5. 集成顺序及接口例子
1. Core建立users、profile、knowledge、scene、plan/focus/session及question/attempt表和种子测试数据。
2. API先实现公开知识详情、今日数据、专注时长、学习会话及独立作答；OpenAPI DTO实际生成类型。
3. Vue今日页、知识页、实验宿主、独立题、复习队列使用同一fixture跑通。
4. Python HYBRID本地工具先联通；之后接Mock模型验证网关、安全门、预算及答案验证，明确标识模拟。
5. 事件消费更新报告及复习；验证断网、并发、撤权和回归。

请求示例（候选接口、非真实用户数据）：
```json
{"message":"今天学了多久","mode":"SELECTED","selected_model":"example-model","page_context":{"page_id":"U32"}}
```
`POST /api/v1/ai/runs`返回run_id/state/route/estimated_max_yc；以实际SSE事件持久化和结束回执展示结果。不得把预估当结算。

## 6. 纵向切片验收清单
|步骤|证据|
|---|---|
|鉴权与数据隔离|两账号数据独立、越权403/404、旧token撤销|
|今日时长|跨日及暂停数据真实聚合，与参考计算一致|
|真实知识来源|已审核版本、来源定位、版权记录可查|
|动画|算法输出正确、单步/回放/参数变化、实际设备性能记录|
|本地路由|0外部调用、0账本变更；用户所选模型未被误报|
|复杂AI|授权、预算、真实/Mock标记、取消、UNKNOWN对账|
|独立评估|答案隔离、首次作答、重复提交幂等、交卷后反馈|
|离线与恢复|刷新、断网、冲突、草稿恢复、真实同步回执|
|后续复习|正确的证据和复习队列、可追溯版本|
|视觉与可用性|三个画布实际截图、键盘、减动效、主要动作可达|

交付一个可重复执行的测试脚本或端到端测试套件、数据库前后快照、网络出站计数、页面截图与失败日志。未实现项保留为L0/L1，不能靠Mock截图声称生产完成。
