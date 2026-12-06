# W40-A 批次记录

- 批次编号：W40
- 生产者：StudyWeave Work A
- 基准提交：`0c2cd5c49135453dc00ad2b7fdede1055294bd5f`
- 分支：`content/w40-a-pr05-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w40.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-pr05.md`、`pr05-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `pr05-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w40.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 14；范围内 0；范围外 0。
- 2027 叶子条目 8；大纲关联 14。
- 来源 13；来源映射 14 行。
- 真题来源 3；真题映射 2；真题覆盖 14 行。
- 术语 15；公式线索 10；taxonomy 14 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 4、BIBLIO_VERIFIED 0、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 PR05 14 个候选。
- 建立 13 类来源：2027/2013 大纲、OpenStax 4 节、LibreTexts χ²/MLE/估计实验、03A 目录、三卷真题。
- 核对总体/样本/统计量/均值/方差/χ²/t/F/抽样/矩/MLE/无偏/有效/一致/区间/检验。
- 登记基本概念、样本方差、分位数、双总体缺口。
- 目检 2025 Q10、2024 Q22，登记 2 道 DIRECT。

## 未完成任务

- Work B 正文、基本概念、S²、分位数表、双总体区间/检验未完成。
- 2019 卷未解析。

## 待审核事项

1. 总体/样本/统计量补正文。
2. S²定义补正文。
3. 上侧分位数查表。
4. 双总体均值差/方差比区间。
5. 双总体假设检验。
6. 2019 卷附件继续解析。
7. OpenStax/LibreTexts 许可边界。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B PR05 正文 | PENDING | 基本概念/双总体不足 |
| 2027 正式原件 | 未取得 | 只能据转载件 |
| 中文教材 | 未取得 | 仅开放教材 |
| 路线表 | 未取得 | PR05定位待确认 |

## GitHub 提交 SHA

- 内容提交：`a239455091722085d03786fb5f6d4a6ce0200bf7`
- 记录提交：`dc02afd4c0085a6e0b09bececb49a29f0893875c`

## 下一批任务

**W41**：工程数学/复变函数（03A 后续章节待读取）。启动前读取 Work B/C 最新提交与交接资料。
