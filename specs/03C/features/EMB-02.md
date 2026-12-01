# EMB-02 批量向量化任务与费用控制

**成熟度：L1候选设计；参考程序范围见QA。**

## 1. 产品目标
可审计批处理、任务恢复、模型版本一致性及平台成本可控。

## 2. 边界与依赖
不复建账本；02C/02F作为费用权威，未修订前真实云端任务阻断。

## 3. 主操作流
选择已验证集合→冻结批次→估计上界→预约资源/授权→运行→查看失败与重试→提交清单。

## 4. UI布局与响应式
顶部任务状态与完成数；列表含batch、输入量、版本、费用状态、重试按钮；UNKNOWN不能显示0元。

## 5. UX交互与状态
取消仅未领取任务；未知费用提示对账，不提供一键重跑；可重试本地未完成批。

## 6. 前端组件与事件
EmbeddingJobTable、BatchDetail、BudgetNotice；进度分母冻结，event seq去重。

## 7. 服务端职责
Core BuildService固定set清单、lease/fence、授权；AI BatchEncoder校验token上界、按id映射输出；Core核验回执。

## 8. API契约
POST /v3/index/builds; POST /internal/v3/index/jobs/{id}/claim; POST /internal/v3/index/jobs/{id}/manifest; POST /v3/index/builds/{id}/cancel

## 9. 数据库与数据所有权
sw_index_builds, sw_index_build_sets, sw_index_jobs, sw_embedding_batches；02F平台许可关联由受控证据ref保存。

## 10. 算法与计算策略
batch以模型最大token/显存/TPM为约束，初始动态batch，超限分batch不裁剪内容；输入/输出按chunk id匹配而非依赖上游顺序；每批输入hash和output digest。

## 11. 业务规则与不变量
build_id+batch_no唯一；重复同hash返回同结果，冲突拒绝；本地计算可能重复但索引写幂等；外部已claim不能盲重试。

## 12. AI与计费
公共生产平台成本；私人本地0学生YC，云端需02C授权；不利用学生钱包给平台付费。

## 13. 权限与安全
短期workload身份；仅EgressGuard持供应商凭据；批量数据范围不可变；日志只记计数及hash。

## 14. 异常及恢复
lease过期旧提交拒绝；部分batch失败不发布；未知外呼保留授权和对账；孤儿对象清理。

## 15. 验收口径
测试批次幂等、fence、结果缺失、真实费用UNKNOWN；参考程序未执行真实并发与外呼。

## 16. 独立验收用例（均为计划中的真实业务测试，NOT_RUN）

| ID | 场景 | 前置/输入 | 预期结果 |
|---|---|---|---|
| EMB-02-T01 | 批量结果 | 100条已冻结输入 | 输出ID全集严格匹配 |
| EMB-02-T02 | 重复批次 | 相同输入hash | 幂等 |
| EMB-02-T03 | 冲突批次 | 同batch不同hash | 拒绝 |
| EMB-02-T04 | 租约过期 | 旧fence回执 | 拒绝 |
| EMB-02-T05 | 云端超时 | 已领取许可结果未知 | UNKNOWN对账 |
| EMB-02-T06 | 取消 | 任务未领/已领混合 | 只取消可确认未执行部分 |
