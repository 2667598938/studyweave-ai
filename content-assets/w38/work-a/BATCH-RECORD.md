# W38-A 批次记录

- 批次编号：W38
- 生产者：StudyWeave Work A
- 基准提交：`367c5c656c9dfb38956fd375c053c1fb18ddbabf`
- 分支：`content/w38-a-pr03-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w38.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-pr03.md`、`pr03-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `pr03-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w38.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 9；范围内 0；范围外 0。
- 2027 叶子条目 4；大纲关联 9。
- 来源 10；来源映射 9 行。
- 真题来源 3；真题映射 2；真题覆盖 9 行。
- 术语 9；公式线索 7；taxonomy 9 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 4、BIBLIO_VERIFIED 0、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 PR03 9 个候选。
- 建立 9 类来源：2027/2013 大纲、LibreTexts 联合/条件/二维正态、MIT 18.05、03A 目录、三卷真题。
- 核对联合/边缘/条件/独立/二维均匀/二维正态/和/极值/变换。
- 登记不相关性、二维均匀来源缺口。
- 目检 2025 Q8、2024 Q8，登记 2 道 DIRECT。

## 未完成任务

- Work B 正文、不相关候选、二维均匀专节、极值/雅可比未完成。
- 2019 卷未解析。

## 待审核事项

1. 不相关性应补候选。
2. 二维均匀补专节。
3. 极值公式。
4. 雅可比变换。
5. 2019 卷附件继续解析。
6. LibreTexts/MIT 许可边界。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B PR03 正文 | PENDING | 不相关/二维均匀不足 |
| 2027 正式原件 | 未取得 | 只能据转载件 |
| 中文教材 | 未取得 | 仅LibreTexts/MIT |
| 路线表 | 未取得 | PR03定位待确认 |

## GitHub 提交 SHA

- 内容提交：`380c865823ff882bd2dc1c631c172e4100845861`
- 记录提交：`243cbff6484fb14b8d7daa2f3855ead55d0dde23`

## 下一批任务

**W39**：PR04 数字特征（03A 候选待读取）。启动前读取 Work B/C 最新提交与交接资料。
