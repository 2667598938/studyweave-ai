# PRC-02 · 学生YC倍率与公开价格表

**状态：L1 候选详细设计；不是已实现软件。**

## 归属与权限
O12/O16/O18；P25/P26；owner.price.tariff.request

## 产品目标与功能边界
让用户比较模型费用，倍率不能混同原始Token或人民币。定义一套固定计价版本；会员权益可限制模型选择，不允许暗中改变倍率。

## 视觉设计与布局
/owner/o12/yc-prices；输入、输出、缓存读写、独立推理、图像、音频、请求、搜索等费率分行展示；右侧可编辑用量样例、预计YC、采购成本参考；学生模型卡显示同一价格版本。

## 交互流程与UX
从已登记的采购价版本选择模型→输入每单位微YC→校验计量维度和采购价映射→运行成本压力场景→保存草稿→提交审核。

## 前端组件与状态契约
TariffRateEditor props costVersionId, dimensions, currentTariff; emits updateRate, simulate, save。ModelPriceSheet 公共只读组件显示每1000 token等换算、有效时间、计费口径、非Token计量项。

## 后端领域服务
TariffService.createDraft 在 model_price_versions 写草稿和版本化 rate_json；通过 tariff_bindings 关联唯一采购价与归一化版本。RateMath 使用 BigInteger/BigDecimal 或有理数。

## 数据库实体与数据所有权
model_price_versions 沿用；tariff_bindings, tariff_rate_lines 新增；草稿保存时 rate_json 为同一事务的兼容快照，不可与行记录形成第二权威。

## API接口契约
POST /owner/o12/tariff-versions；GET /billing/models/{model_id}/tariff；草稿仅后台可见。

## 业务规则与算法
YC倍率用整数 microYC/单位，1 YC=1000000 microYC；合计后向上取整一次；零用量可为0，固定REQUEST费用按供应商实际可计量规则。禁止对包含关系重复计费。

## AI融合与执行边界
AI导师可以展示当前价格、解释用量；计费计算必须用本地确定性函数，不使用模型估算作为权威。

## 计费与成本
示例：非缓存输入3000×2 YC、输出1500×4 YC=12000 YC；若还有缓存或推理维度按互斥量追加。

## 安全权限
价格草稿与发布分权；用户不能自行上传倍率；客户端报价不可作为扣费依据。

## 异常与恢复
缺失采购价维度、负倍率、整数溢出、费率已过期、价格表读取失败时禁用外呼而非默认免费。

## 验收测试
示例12000 YC、微YC合计一次取整、0费率、无重复缓存、显示价格与后台一致、价格草稿不对用户可见。

## 具体接口映射
- `POST /owner/o12/tariff-versions` — `c02_createTariff`
- `GET /billing/models/{model_id}/tariff` — `c02_publicTariff`

## 实施与交付
依据 contracts/INTEGRATION.md 固定锁序、计量语义及状态；使用本功能对应的 OpenAPI schema、SQL及下列验收记录。开发时提交实际组件文件、领域服务、迁移、自动化测试、渲染截图和运行日志；没有运行证据不得提升L级。

## 验收用例明细（待真实执行）

| ID | 场景 | 输入/条件 | 期望结果 |
|---|---|---|---|
|PRC-02-T01|标准计算|3000×2+1500×4|12000 YC|
|PRC-02-T02|一次取整|两项各0.4 YC|1 YC而非2|
|PRC-02-T03|重复缓存|归一化输入与缓存交叠|拒绝证据或按已批准互斥口径拆分|
|PRC-02-T04|价目公开|DRAFT与ACTIVE同时存在|学生仅获ACTIVE|
|PRC-02-T05|溢出|qty和rate超过约束|拒绝，不发生金额截断|
|PRC-02-T06|采购价缺项|用户价维度多于采购价|不能批准|
