# EMB-01 Embedding模型与向量空间治理

**成熟度：L1候选设计；参考程序范围见QA。**

## 1. 产品目标
明确可复现向量空间，避免不同模型维度或模板混用。

## 2. 边界与依赖
不承诺候选模型实际质量，未下载权重。非商用阶段本地优先。

## 3. 主操作流
登记模型与权重版本→配置tokenizer/query/document模板→校验维度与距离→隔离探测→审核→登记新profile。

## 4. UI布局与响应式
配置详情双栏，左侧版本及权重信息，右侧探测输出shape/norm/错误；不展示真实密钥。

## 5. UX交互与状态
改动模板/维度触发新版本提示与重建影响；历史向量空间不可编辑。

## 6. 前端组件与事件
EmbeddingProfileForm、VectorShapeProbe、ProfileDiff；profile hash服务端计算。

## 7. 服务端职责
Core ProfileRegistry锁定不可变字段并使用02F审批策略；AI EmbeddingAdapter提供encode_query和encode_document并验证模型元数据。

## 8. API契约
POST /v3/index/embedding-profiles; GET /v3/index/embedding-profiles/{id}; profile审核通过需02F动作。

## 9. 数据库与数据所有权
sw_embedding_profiles；权重存受控对象或provider revision；vector bytes不进Core。

## 10. 算法与计算策略
余弦/点积/L2与模型约定匹配；余弦归一化统一，拒绝NaN/Inf/零范数；dtype/输出维数、最大序列及截断策略明确；模板计入token budget。

## 11. 业务规则与不变量
维度相同不等于同空间；query/document template共同指纹；供应商不透明revision漂移时阻断新build并复评；版本只追加。

## 12. AI与计费
可选本地神经Embedding（中英混合评估）与云模型；真实云端预算及许可不可旁路。

## 13. 权限与安全
本地权重隔离/哈希、禁止远程执行不可信自定义代码；PRIVATE资料不默认发外部Embedding。

## 14. 异常及恢复
维度、模型版本、归一化不一致均拒绝；回滚需要完整旧世代与现行权限核验。

## 15. 验收口径
参考实现仅词法哈希profile指纹及数值校验；真实模型精度、显存、tokenizer和性能未测。

## 16. 独立验收用例（均为计划中的真实业务测试，NOT_RUN）

| ID | 场景 | 前置/输入 | 预期结果 |
|---|---|---|---|
| EMB-01-T01 | 稳定模型 | 相同冻结profile | 相同指纹 |
| EMB-01-T02 | 模板变化 | 不同query prefix | 新指纹 |
| EMB-01-T03 | 维度变化 | 256→768 | 禁止混用 |
| EMB-01-T04 | 数值异常 | NaN/Inf/zero | 拒绝 |
| EMB-01-T05 | 供应商漂移 | revision不明 | 阻断上线 |
| EMB-01-T06 | 私人外发 | 无授权 | 拒绝云端 |
