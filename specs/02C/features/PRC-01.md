# PRC-01 · 供应商采购价格与计量口径

**状态：L1 候选详细设计；不是已实现软件。**

## 归属与权限
O11/O12；P09/P26；owner.price.cost.read/request

## 产品目标与功能边界
财务与AI运营人员登记合同报价和计费维度；禁止将用户YC倍率当作采购价格。仅支持有可证明上界的线性费率；阶梯、批量、长上下文附加费未被拆成明确可路由SKU前禁止上线。

## 视觉设计与布局
/owner/o12/cost-prices；左侧供应商/模型筛选，中央版本表列币种、计量类型、每计价块费用、生效与失效时间、来源、审批状态；右侧对照原报价。空态为登记说明，不显示虚假0成本。

## 交互流程与UX
选择模型→录入不可变费率草稿→附授权报价证据→校验单位与重复项→提交独立财务审核。审核前可放弃草稿；生效后仅创建新版本。

## 前端组件与状态契约
CostRateEditor: props modelId, priorVersion, allowedDimensions; emits validate, saveDraft, requestReview。RateDiffTable 对齐维度、计价块、币种；小屏按维度折叠。金额字符串输入，禁止 JS Number 运算。

## 后端领域服务
CostPriceService.createDraft 校验上游模型修订、币种、有效期和非重叠区间；CostNormalizerRegistry 版本与报价绑定；审批执行器验证证据摘要和 expected_version。

## 数据库实体与数据所有权
cost_versions, cost_rate_lines; model_catalog, provider_model_bindings, owner_change_requests。采购价历史不可改；model_id+revision 唯一，审批后只改变状态。

## API接口契约
POST /owner/o12/cost-versions；GET /owner/o12/cost-versions/{id}；公共审批见02A/O02。

## 业务规则与算法
所有维度必须有对应供应商计价口径及明确单位；采购价可以是0但必须有证据，不允许未知=0。货币原币计价，不实时取汇率作为历史价格。

## AI融合与执行边界
后台只读AI可解释差异和识别缺项；不生成未经核实价格、不自动批准。

## 计费与成本
平台承担采购费；草稿、纯计算、对照与审查不扣学生YC。真实价格由运营录入；示例费率不具备商用证据。

## 安全权限
财务读、AI运营提案、独立财务审核；无合同查看权只读摘要；证据对象访问单独授权。

## 异常与恢复
相同revision并发创建冲突；过期报价拒绝准入；币种或维度未知拒绝发布；合同删除保留审计摘要并触发复核。

## 验收测试
同一模型两人同时登记、错误计价块、重复维度、未知计价单位、过期成本报价、历史不可变。

## 具体接口映射
- `POST /owner/o12/cost-versions` — `c02_createCostVersion`
- `GET /owner/o12/cost-versions/{id}` — `c02_getCostVersion`
- `POST /owner/o12/cost-versions/{id}/approval-requests` — `c02_requestCostApproval`

## 实施与交付
依据 contracts/INTEGRATION.md 固定锁序、计量语义及状态；使用本功能对应的 OpenAPI schema、SQL及下列验收记录。开发时提交实际组件文件、领域服务、迁移、自动化测试、渲染截图和运行日志；没有运行证据不得提升L级。

## 验收用例明细（待真实执行）

| ID | 场景 | 输入/条件 | 期望结果 |
|---|---|---|---|
|PRC-01-T01|同revision并发登记|相同model/revision两事务并发|唯一约束或CAS使一份成功，一份409|
|PRC-01-T02|非法单位|block=0、负rate、未知unit各一组|422，无草稿或审核记录|
|PRC-01-T03|重复维度|两行INPUT_UNCACHED|422，不能按最后一行覆盖|
|PRC-01-T04|过期报价|valid_until<=DB UTC|禁止新准入，既有调用保留|
|PRC-01-T05|历史不可变|尝试更新已APPROVED行|403/409，历史快照hash一致|
|PRC-01-T06|授权证据缺失|没有可核验evidence_ref|不得批准|

本批新增的审批申请端点见API映射；实际审批执行仍依赖O02。
