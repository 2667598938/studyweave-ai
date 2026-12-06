# W21-A 批次记录

- 批次编号：W21
- 生产者：StudyWeave Work A
- 基准提交：`a74ffc98bf4aa8c81e07b73ede43ef4a261bb045`
- 分支：`content/w21-a-ma01-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w21.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-ma01.md`、`ma01-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `ma01-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w21.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 16；范围内 0；范围外 0。
- 2027 叶子条目 16；大纲关联 16。
- 来源 13；来源映射 16 行。
- 真题来源 3；真题映射 1；真题覆盖 16 行。
- 术语 16；公式线索 6；taxonomy 16 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 4、BIBLIO_VERIFIED 0、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 MA01 16 个候选、16 个 2027 叶子条目。
- 建立 9 类来源：2027/2013 数学一、OpenStax Calculus/Precalculus、03A 目录、三卷真题。
- 核对函数/极限/连续全部叶子。
- 目检 2025 数学一 Q3，登记 1 道 DIRECT。

## 未完成任务

- Work B 正文、函数概念/表示、等价无穷小细节未完成。
- 中文教材、2027 正式原件未取得；GitHub 数学来源未纳。

## 待审核事项

1. 函数概念/表示补候选。
2. 复合/反/隐从MA00转挂。
3. 等价无穷小补中文教材。
4. 2024/2019 MA01 题是否遗漏。
5. OpenStax NC-SA 许可边界。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B MA01 正文 | PENDING | 函数概念/等价无穷小不足 |
| 2027 正式原件 | 未取得 | 只能据转载件 |
| 中文教材 | 未取得 | 仅OpenStax |
| 路线表 | 未取得 | MA01定位待确认 |

## GitHub 提交 SHA

- 内容提交：`0a03da1aea91be1567c233919e8164de9e9ebb23`
- 记录提交：`550bd213533361dc832bc31ef454982060df3aa8`

## 下一批任务

**W22**：MA02 一元函数微分学（03A MA02 候选；2027 数学一 二、一元函数微分学）。启动前读取 Work B/C 最新提交与交接资料。
