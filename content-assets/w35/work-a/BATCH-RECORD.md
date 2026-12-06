# W35-A 批次记录

- 批次编号：W35
- 生产者：StudyWeave Work A
- 基准提交：`b40343ec4796d219d71e392a99a527cd40bd6b16`
- 分支：`content/w35-a-la06-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w35.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-la06.md`、`la06-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `la06-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w35.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 9；范围内 0；范围外 0。
- 2027 叶子条目 6；大纲关联 9。
- 来源 10；来源映射 9 行。
- 真题来源 3；真题映射 1；真题覆盖 9 行。
- 术语 9；公式线索 7；taxonomy 9 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 4、BIBLIO_VERIFIED 0、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 LA06 9 个候选。
- 建立 11 类来源：2027/2013 大纲、MIT OCW 3 讲、GitHub 线代笔记、03A 目录、三卷真题。
- 核对矩阵表示/合同/标准/规范/惯性/配方/正交/正定/主子式。
- 目检 2025 Q5，登记 1 道 DIRECT。

## 未完成任务

- Work B 正文、二次型秩、合同关系、主子式证明未完成。
- 2019 卷未解析。

## 待审核事项

1. 二次型秩补正文。
2. 合同与坐标变换关系。
3. 主子式证明。
4. 2019 卷附件继续解析。
5. MIT OCW 许可边界。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B LA06 正文 | PENDING | 秩/合同关系不足 |
| 2027 正式原件 | 未取得 | 只能据转载件 |
| 中文教材 | 未取得 | 仅MIT/GitHub |
| 路线表 | 未取得 | LA06定位待确认 |

## GitHub 提交 SHA

- 内容提交：`49a128fce1ad30c2db27b4fb350cbab6d705cd75`
- 记录提交：`903bb87a1ddb13bfdd78a831e21de9fbd7a0b68a`

## 下一批任务

**W36**：PR01 概率基础（03A 10 个候选）。启动前读取 Work B/C 最新提交与交接资料。
