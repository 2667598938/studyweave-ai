# W36-A 批次记录

- 批次编号：W36
- 生产者：StudyWeave Work A
- 基准提交：`23a72ece64ebc818c43758bd4f0b5ca9c3b73a2a`
- 分支：`content/w36-a-pr01-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w36.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-pr01.md`、`pr01-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `pr01-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w36.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 10；范围内 0；范围外 0。
- 2027 叶子条目 5；大纲关联 10。
- 来源 12；来源映射 10 行。
- 真题来源 3；真题映射 2；真题覆盖 10 行。
- 术语 10；公式线索 7；taxonomy 10 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 4、BIBLIO_VERIFIED 0、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 PR01 10 个候选。
- 建立 12 类来源：2027/2013 大纲、OpenStax 4 节、LibreTexts 贝叶斯、MIT 18.05 讲义、03A 目录、三卷真题。
- 核对事件/运算/公理/古典/几何/条件/乘法/全概率/贝叶斯/独立性。
- 目检 2025 Q16、2024 Q16，登记 2 道 DIRECT。

## 未完成任务

- Work B 正文、完备事件组、独立重复试验、几何概型测度定义未完成。
- 2019 卷未解析。

## 待审核事项

1. 完备事件组补正文。
2. 独立重复试验补二项分布。
3. 几何概型补测度定义。
4. 2019 卷附件继续解析。
5. 开放教材许可边界。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B PR01 正文 | PENDING | 完备/独立重复试验不足 |
| 2027 正式原件 | 未取得 | 只能据转载件 |
| 中文教材 | 未取得 | 仅OpenStax/MIT |
| 路线表 | 未取得 | PR01定位待确认 |

## GitHub 提交 SHA

- 内容提交：`90b28f3567e45974bcec3499a1c6f599e589f3aa`
- 记录提交：`59017223887df305daa2dcfbc41ef924c4303b10`

## 下一批任务

**W37**：PR02 随机变量与分布（03A 候选待读取）。启动前读取 Work B/C 最新提交与交接资料。
