# 02F-R1审查补充（先读）

阅读`REVIEW_ADDENDUM.md`；原稿与补充冲突时，以补充的阻断和兼容方案为准。HTML为原稿演示，未同步补充。

# Yanshi R3 · 02F 快速开始

## 本批范围
平台AI预算、平台内部工作授权、单次模型调用permit、真实用量证据与结算、Owner统一审批策略/审核/执行器、紧急限制性操作及运营总览。

## 先读顺序
1. `contracts/INTEGRATION.md`：权威数据、锁顺序、permit、审批状态机和生产阻断条件。
2. `features/PAI-B01.md` → `PAI-B02.md`：平台预算与成本账务。
3. `features/PAI-A01.md` → `PAI-A03.md`：授权、permit、证据结算。
4. `features/APR-01.md` → `APR-04.md`：统一审批执行器。
5. `contracts/core_additive.sql`、`openapi.yaml`、`events.schema.json`。
6. `tests/acceptance.csv` 与参考测试。

## 强制开发原则
- 先审计真实源码和生产迁移；本SQL只能在一次性MySQL数据库验证。
- 不得新建学生第二账本、学生第二permit或第二Owner审批申请表。
- 02A探测预算与02F通用平台预算分开；学生YC与平台原币成本分开。
- 生产平台AI外呼在工作负载身份、EgressGuard、平台预算、平台授权、permit和usage结算全链路通过前保持BLOCKED。
- O02高风险审批无独立审核者时不得由创始人自审；不创建虚假第二账号。
- `UNKNOWN`不等于失败、不等于0、不等于可释放；先对账。
- 任何“通过”都必须附真实命令、环境、版本、日志、测试结果和代码SHA。

## 参考测试
```bash
cd tests
python -B test_reference_platform_ai.py
```
仅验证纯逻辑参考模型，不验证MySQL、Redis、mTLS、供应商网络、生产审批或实际账务。
