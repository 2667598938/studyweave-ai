# W20-A 批次记录

- 批次编号：W20
- 生产者：StudyWeave Work A
- 基准提交：`737d588f1e2d624bc34516f641303d78a6e9316b`
- 分支：`content/w20-a-ma00-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w20.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-ma00.md`、`ma00-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `ma00-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w20.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 10；范围内 0；范围外 0。
- 2027 叶子条目 10；大纲关联 10。
- 来源 12；来源映射 10 行。
- 真题来源 3；真题映射 0；真题覆盖 10 行。
- 术语 12；公式线索 9；taxonomy 10 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 4、BIBLIO_VERIFIED 0、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 MA00 10 个候选和“前置包”定位。
- 建立 8 个来源：2027/2013 数学一、OpenStax 三书及许可、03A 目录。
- 核对集合/绝对值/不等式/三角/指数对数/复合/反函数/分解/数列。
- 明确 MA00 不是 2027/2013 正式条目；10 个条目均 PREREQUISITE。

## 未完成任务

- Work B 正文、平面几何补全未完成。
- 2027 正式原件、中文教材未取得；GitHub 数学来源未纳。

## 待审核事项

1. MA00 是否应作为独立批次。
2. 平面几何补三角形/圆。
3. GitHub 数学来源。
4. 2027 正式原件。
5. 8 个来源许可。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B MA00 正文 | PENDING | 几何不足 |
| 2027 正式原件 | 未取得 | 只能据转载件 |
| 中文教材 | 未取得 | 仅OpenStax |
| 路线表 | 未取得 | MA00定位待确认 |

## GitHub 提交 SHA

- 内容提交：`a3a086d76be92b14bc52319d8d7f3fd405fcd1f6`
- 记录提交：`0376f7c76d8ecd6b1d2191cb9853be16505b7174`

## 下一批任务

**W21**：MA01 函数、极限、连续（03A MA01 候选；2027 数学一 一、函数、极限、连续）。启动前读取 Work B/C 最新提交与交接资料。
