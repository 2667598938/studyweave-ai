# D0/P4 当前生效 · Muse正式开发首切片交接
[最终交接](preparation/P4-MUSE-FINAL-HANDOFF.md)为当前限定准入。A0原合同不改；先Muse预检再编码。A1仍BLOCKED。

## 历史记录（以下旧状态不作为现行执行授权）
# 现行补充：单线准备优先
[新Owner指令](D0-MUSE-SINGLE-TRACK-20261204.md)覆盖下文双轨及READY状态；原合同核验结论保留，实际预检未完成。

## 先前历史（保留，不作为现行执行授权）
# D0 正式开发准入（限定首个切片）
日期2026-12-04；固定输入 2b2a6bd5abec5990dcde2fc7441f82641d6b0513；main只读基线 08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6。

## 权威及范围
[Owner签核](D0-OWNER-RESUME-20261204.md)、本准入和[队列](IMPLEMENTATION-QUEUE.json)优先于旧暂停指令（仅A0例外）及旧研究计划。原安全门不得覆盖。产品66/67、Owner23/24是签核统计，非实现率。OWNER-02 Q7暂缓、OWNER-CROSS 0/24、LEARN-CROSS、S7保持。R5原件上轮16/16 Git Blob、15/15独立SHA256（含ZIP）核验通过，冻结扩展。全仓合同未合并，按实际切片收敛。

## A0原合同证据
固定父提交读回五份Blob与原队列5/5一致；原文件不改：
- engineering-spec/product-freeze/reviews/AUTH-A0-implementation-handoff-R4.md | 26758d58850b2c961fb065ba83be20ce87d808e4
- engineering-spec/product-freeze/reviews/AUTH-A0-owner-authorization.md | 73fa3f5da69d46f9743e61a3bc673ab68f1c50e3
- engineering-spec/product-freeze/reviews/AUTH-A0-acceptance-R4.csv | 6ef3454dac6d5f1bce86608a8efadd6312c46017
- engineering-spec/product-freeze/reviews/AUTH-G0-review-R4.md | 436252c696701159fe49690648c548f05684b065
- engineering-spec/product-freeze/reviews/AUTH-G0-conflict-crosswalk-R4.csv | 89903dda249fca8c59038e39a5b3df73e5aa8dd6
A0原合同明确不等待A1。当前仓库架构Vue3/TS/Vite/Pinia + Java21/Spring Boot 3.x + MySQL 8系列（Redis按需）；具体支持版本、镜像digest、锁及CVE/许可需本地核实；A0不启动Python/FastAPI AI服务。不得套用其他仓库架构。

|准入项|本次状态|
|---|---|
|Owner限定授权|PASS|
|合同完整性|PASS 5/5|
|任务池/入口一致性|待本提交远端回读|
|本地checkout/祖先/工作树|CHECK_AT_START|
|原交接包和G0私有报告|CHECK_AT_START；缺失或摘要不符阻断，禁止公开原件|
|隔离及依赖锁|CHECK_AT_START|
|12项实际验收|NOT_RUN（最近已知）|
|其他实施|BLOCKED/PAUSED|
READY仅允许领取和开展预检，预检失败停；不等于预检通过或软件运行。不能自批依赖。

## S7及跨域门禁适用性（非风险关闭）
原[十项阻断](../engineering-spec/S7/15-release-blocker-register.csv)保留。B01 API/Schema、B02 DDL、B03事件、B04锁图、B05动作、B06冲突：各相关切片开工前冻结依赖子集、实现后验证；A0仅空库迁移工具和健康检查，无业务路径、表、事件、账本写入。B07收费审批及资格不接入；B08真实交互按相关模块验收；B09教学可信及模型资格在相关功能发布前完成；B10环境隔离及恢复按A0原验收执行，生产负载/部署/隐私清理继续阻断发布。OWNER-CROSS、LEARN-CROSS原风险不关闭；命中切片则先解决，未知默认禁止相关操作。24项尚未逐条归属裁决，不作全局通过声明。

## 双轨交接
豆包只做A0：原合同要求的独立本地分支、隔离环境、Core/Web构建、空库迁移演练、health/readiness、Web shell，提交真实diff/版本/依赖锁/12项命令退出码及日志、截图、已知阻断。先查HEAD/本地工作树，不覆盖；原交接包及G0报告由合法持有人本地提供，缺失即停；不得公开报告。禁止认证业务、验证码、账户、真实外呼、生产数据、真实支付、AI、Owner业务及代码推送合并。
ChatGPT独立只读审计A0实际证据，同时收敛A1既有R8/R9合同9操作范围：物理DDL、约束、权限、错误回执、事件及并发。A1候选须单独批准并验收依赖才实施，不新增功能、不自动放行。未见实际证据不标通过。

## 路线（后续候选，不构成实施授权）
D0准入→D1基础与认证→D2学习工作台→D3七科教学核心→D4 AI深度绑定→D5 Owner控制台→D6集成、安全与恢复→D7扩展。依赖决定顺序。专业自由动画、全栈低代码、全量AI动作及七科知识资产不作A0前置，原成果与完整目标保留；真实商业支付禁止。进度按实际领取、交付、独立验收与阻断统计。历史PUBLIC_SHA256SUMS与旧CONTRACT-INDEX只作为原基线证据，当前权威为固定Blob及本次提交。遇新Owner停止、基线变化未核、缺原件、环境失败或越权立即停止。
