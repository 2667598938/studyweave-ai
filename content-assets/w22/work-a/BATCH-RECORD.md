# W22-A 批次记录

- 批次编号：W22
- 生产者：StudyWeave Work A
- 基准提交：`2b577e6193dd18fb75aa65f26673be2ad71825f0`
- 分支：`content/w22-a-ma02-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w22.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-ma02.md`、`ma02-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `ma02-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w22.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 24；范围内 0；范围外 0。
- 2027 叶子条目 13；大纲关联 24。
- 来源 16；来源映射 24 行。
- 真题来源 3；真题映射 1；真题覆盖 24 行。
- 术语 24；公式线索 6；taxonomy 24 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 4、BIBLIO_VERIFIED 0、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 MA02 24 个候选、13 个 2027 叶子。
- 建立 15 类来源：2027/2013 数学一、OpenStax Calculus 8 节、03A 目录、三卷真题。
- 核对导数/微分/中值定理/导数应用。
- 目检 2025 Q1，登记 1 道 DIRECT。

## 未完成任务

- Work B 正文、泰勒余项、曲率/弧微分细节未完成。
- 中文教材、2027 正式原件未取得；GitHub 数学来源未纳。

## 待审核事项

1. 泰勒余项补全。
2. 曲率/弧微分补全。
3. 参数/反函数求导补教材。
4. 2024/2019 MA02 题。
5. OpenStax NC-SA 许可边界。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B MA02 正文 | PENDING | 泰勒/曲率不足 |
| 2027 正式原件 | 未取得 | 只能据转载件 |
| 中文教材 | 未取得 | 仅OpenStax |
| 路线表 | 未取得 | MA02定位待确认 |

## GitHub 提交 SHA

- 内容提交：`b51bb5da61506c06bd5c9aa6d80683a8702a7fa4`
- 记录提交：`a9f374e3b99b1afd4ba42b52ffefccb856cca30b`

## 下一批任务

**W23**：MA03 一元函数积分学（03A MA03 候选；2027 数学一 三、一元函数积分学）。启动前读取 Work B/C 最新提交与交接资料。
