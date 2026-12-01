# 06 · Java核心业务架构

## 数据所有权及迁移
|域|唯一写入方|策略|
|---|---|---|
|identity/learning/knowledge/exam/commerce/quota/sync/community|Java Core|MySQL事务与outbox|
|AI run/tool/checkpoint/provider usage|Python AI|持久化状态与租约，向Java请求结算|
|索引/缓存/分析|对应派生worker|可重建、不作为权威业务记录|
|文件|对象存储+Java元数据|签名上传、校验和、扫描、授权|
迁移步骤：旧接口基线→扩表→复制验证→影子读→按域切换写入→观察→旧字段清理（单独批准）。同一时刻仅一个权威写入者。若迁移失败切回兼容读取与原所有者，不假设双写自动一致。Spring Boot、Java 21、MyBatis候选，实际版本由依赖检查确认；Redis Cache Aside、热点保护、TTL抖动；避免跨系统分布式锁作为资金权威。
