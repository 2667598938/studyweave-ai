# REL-02 · 灰度接入与扩大范围

来源：O11-F04；R2 P09/P12/P25/P26/P32；02A共享契约。状态 L1 候选。

## 1 产品需求与边界
用稳定、可解释的用户分桶限制真实流量，避免切换时用户反复进入退出。 不属于实际供应商接入或价格上线授权。
## 2 UI与UX
发布中心/灰度配置：分桶比例0–10000基点、受众白名单摘要、风险阈值与统计窗口；显示灰度与非灰度人群样本数、错误率、费用、质量证据，未知值显示—。
## 3 前端实现
CanaryEditor props(modelId,revision,allowedAudienceTypes); emit previewed(hash),submitted(changeId); CanaryMetricsPanel 展示窗口和样本量，轮询可取消；比例变化必须重新预览。
## 4 后端实现与事务
CanaryReleaseService 写不可变revision；AudienceEvaluator 根据服务端用户身份HMAC固定分桶（salt_ref、算法版本）；候选受众以授权标签与桶交集判断。扩大范围通过审批，不自动扩大。
## 5 API契约
GET /owner/models/{model_id}/release；POST /owner/models/{model_id}/release/canary。精确字段见 openapi.yaml；申请返回202不等于生效，执行/查询返回真实状态。
## 6 数据库与领域实体
model_release_controls;model_release_revisions;owner_change_requests。字段/索引见增量SQL和02A/R2原DDL；跨库不建外键，使用事件与受认证API。
## 7 业务规则、算法和状态机
使用HMAC-SHA256的前8字节无符号大端整数 mod 10000；同一模型与分桶版本稳定；不能信任客户端身份/标签。候选统计至少30独立任务才展示比率，样本不足不准晋级；阈值按版本配置，安全事故零容忍。
## 8 AI、算法与计费
管理动作使用确定性服务；无学生YC扣除。模型不得决定审核或改写发布状态；涉及在途费用沿原价格与原账本结算。灰度算法与许可按共享契约。
## 9 安全、异常与恢复
灰度指标不可用或观察窗口不足→阻断扩量；灰度中断可紧急封禁；原先未获授权的用户不得凭直连ID绕过。。独立权限、环境绑定、版本校验及脱敏审计见 INTEGRATION.md。
## 10 验收用例
- REL-02-T01：同一用户固定分桶→重复一致
- REL-02-T02：0基点→无人
- REL-02-T03：非灰度直接调用→403
- REL-02-T04：指标样本不足→不能扩大
- REL-02-T05：相同变更重复提交→不增加版本

证据：实际HTTP响应、数据库断言、mock上游计数、账本差异、操作截图。均尚未执行真实服务验收。
