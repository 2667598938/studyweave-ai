# W09-A 批次记录

- 批次编号：W09
- 生产者：Doubao-Work-A
- 基准提交：`b623439ead6f6ceb6b08917f8bb444ec8d9ef601`
- 分支：`content/w09-a-co02-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w09.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-co02.md`、`co02-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `co02-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w09.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 21：CO02 21；范围内 18（16 EXACT + 2 PARTIAL）、范围外 3。
- 2027 叶子条目 9；全部 `EXACT`；大纲关联 18。
- 来源 19；来源映射 38 行。
- 真题来源 3；真题映射 6（全部 DIRECT）；真题覆盖 21 行。
- 术语 44；公式线索 7；taxonomy 21 行；缺口 14 行。
- 五态来源：EXCERPT_VERIFIED 13、BIBLIO_VERIFIED 3、TOC_ONLY 1、LOCATED 2。

## 已完成任务

- 确定 W09 范围：CO02 21 个候选、9 个 2027 叶子条目。
- 逐条读取 2027 二（一）至二（四）与 2013 二、数据的表示和运算，完成 9 条对应与“BCD/字符/校验删除、ALU并入、整数表示新增、对齐/大小端移出”对比。
- 建立 19 个来源：2027 转载件/书目页、2013 存档、清华社第3章运算器样本、加法器节选、NJU 数据表示/ALU 讲义、同济数制讲义、Wei Wang 计算机算术、IEEE 754 标准页、唐朔飞书目页、三卷真题、真题目录页、北交大/清华课程摘要。
- 核对原码/反码/补码/移码、补码加减/溢出、加法器/CLA、乘除、IEEE754、规格化、浮点加减、舍入。
- 目检 2025 Q12-Q14、2024 Q12/Q14/Q15，登记 6 道 DIRECT；2019 未发现 CO02 题。

## 未完成任务

- Work B 正文、编码推导、补码/浮点运算步骤、电路图、例题、题库未完成。
- Work C 动画/实验/视频未开始。
- 唐朔飞第 6 章、IEEE754 标准全文未取得。
- 移位/舍入、标志位未逐项建点。

## 待审核事项

1. 2027 二（二）2 的“标志位”是否包含 ZF/CF/SF/OF。
2. 移位/舍入是否作为 2027 实际考查点，还是仅扩展。
3. 乘法/除法电路结构在 Work B 的图示口径。
4. IEEE754 特殊值/NaN/舍入模式。
5. 2027 删除 BCD/字符/校验后是否保留扩展。
6. 19 个来源的许可状态；Tsinghua 样本仅可引用。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B CO02 正文 | PENDING | 编码/电路/公式无法对齐 |
| 2027 正式大纲原件 | 未取得 | 范围只能据转载件 |
| 唐朔飞第 6 章 | 未取得 | 中文教材原文/页码不足 |
| IEEE754 标准全文 | 未取得 | 特殊值/舍入只能据讲义 |
| 官方真题答案 | 未取得 | 6 题 NOT_OFFICIAL_VERIFIED |

## GitHub 提交 SHA

- 内容提交：`16d7e234d4955a934cdc2d00da4723a9fa72db7f`
- 记录提交：`ca6838ca0cf85daf06d9a23f115e7e51212ef89d`

## 下一批任务

**W10**：CO03 存储系统（03A CO03 候选；2027 三、存储器层次结构）。启动前读取 Work B/C 最新提交与交接资料。
