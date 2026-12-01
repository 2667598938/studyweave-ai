# PRC-03 · 价格审批、定时生效与版本回退

**状态：L1 候选详细设计；不是已实现软件。**

## 归属与权限
O02/O12/O19；P09/P26；owner.price.publish.request/review

## 产品目标与功能边界
确保价格改变只影响未来授权请求，避免旧价许可与新价扣费不一致。审批和实际应用分开；紧急停止模型沿用02B。

## 视觉设计与布局
/owner/o12/price-releases；版本时间线、成本差异、已存在预占数、受影响发布版本、风险说明、审批轨迹；固定展示UTC与本地时间。

## 交互流程与UX
选择价格草稿→校验成本有效期与压力测试→设置最早生效时间→独立审批→执行器锁定模型发布控制→CAS更新价格及发布修订→通知。

## 前端组件与状态契约
PriceReleaseDrawer props tariffId, expectedReleaseVersion, evidence; emits submit。时间线显示 DRAFT/APPROVED/ACTIVE/RETIRED；未达前置条件按钮不可用并列出原因。

## 后端领域服务
PriceActivationService 复用02B锁顺序，验证审批payload_hash、release_version、采购价版本、授权及时间；写 model_release_revisions 新行并 increment epoch/release_version，旧价仅退休，不删除。

## 数据库实体与数据所有权
tariff_bindings, model_price_versions, model_release_controls/revisions, owner_change_requests, outbox；同一模型只允许一个ACTIVE价格（生成列唯一）。

## API接口契约
POST /owner/o12/tariff-versions/{id}/activation-requests；GET /owner/o12/tariff-versions/{id}。通用审批/执行依赖O02。

## 业务规则与算法
DRAFT模型只能批准待用价格，首次02B发布时原子激活；CANARY/ACTIVE模型价格更新必须同事务绑定新发布版本；CLAIMED调用保留旧价。未领取许可因epoch变更失效并释放。

## AI融合与执行边界
管理AI可生成变更摘要；不得直接执行价格发布和审批。

## 计费与成本
不得追溯已领取调用；未领取旧报价须重新确认，不自动套新价。

## 安全权限
价格变更需要财务独立审核及step-up MFA；OWNER不能自审；无独立审核者仅隔离测试。

## 异常与恢复
两条预约发布同时间竞争只允许一个获胜；审批证据失效标STALE；调度失败告警并保持旧价（若旧采购价过期则阻断新外呼）。

## 验收测试
报价变更后旧quote拒绝；领取后结算仍按旧版本；同一模型唯一ACTIVE；调度重复幂等；恢复旧价需新修订。

## 具体接口映射
- `POST /owner/o12/tariff-versions/{id}/activation-requests` — `c02_requestActivation`
- `GET /owner/o12/tariff-versions/{id}` — `c02_getTariff`

## 实施与交付
依据 contracts/INTEGRATION.md 固定锁序、计量语义及状态；使用本功能对应的 OpenAPI schema、SQL及下列验收记录。开发时提交实际组件文件、领域服务、迁移、自动化测试、渲染截图和运行日志；没有运行证据不得提升L级。

## 验收用例明细（待真实执行）

| ID | 场景 | 输入/条件 | 期望结果 |
|---|---|---|---|
|PRC-03-T01|未领取旧价|报价v1，切换v2后领取|拒绝旧许可，安全释放|
|PRC-03-T02|已领取旧价|v1领取后切v2|历史v1计算结算|
|PRC-03-T03|并发切换|两个激活请求同版本|只有一个事务成功|
|PRC-03-T04|任务失效|价格审批后模型配置发生变化|STALE需重新审批|
|PRC-03-T05|恢复旧价|要求直接更改旧记录|新修订或拒绝，历史不变|
|PRC-03-T06|草稿预批准|DRAFT模型批准价|无生产调用权|
