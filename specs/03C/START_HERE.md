# StudyWeave 研序 · R3 03C｜学科感知分块、Embedding 与向量索引

2026-12-01｜L1候选契约 + 可运行隔离参考程序；不修改旧研时或新GitHub仓库。承接公开仓库规划和03B的实际Document IR。

## 阅读顺序
1. `INTEGRATION.md`：数据所有权、权限、原子性及阻断条件。
2. `features/`：八项独立功能规格；`contracts/`：候选SQL、OpenAPI、manifest Schema和事件规范。
3. `fixtures/`：六份03B原解析输出（均未审核）、四份新合成IR、实际执行结果。`reference/`与`tests/`可复跑。
4. `Handbook.html`：离线互动手册，展示真实测试结果与分块规则；不是正式产品UI。
5. `DELIVERY_QA.md`：实际证据及未完成项。不得将L1设计等同正式实现。

## 运行（Python 3.10+，仅标准库）
```bash
python reference/run_demo.py
python -m unittest discover -s tests -v
```
程序只读自制样例，不下载模型、不访问网络、不发外部请求、不扣YC。字符预算不是Token预算；词法哈希余弦不是神经语义Embedding；不提供生产ACL。严禁把sandbox输出发布成正式知识。生产实现须先完成03A/03B权威版本、02F-R1整改、03G私人版本与ACL等前置条件。
