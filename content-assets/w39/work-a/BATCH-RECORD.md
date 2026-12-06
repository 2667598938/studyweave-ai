# W39-A 批次记录

- 批次编号：W39
- 生产者：StudyWeave Work A
- 基准提交：`b3ac7be472a314a68b0dfd2664f959e5e70d7c11`
- 分支：`content/w39-a-pr04-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w39.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-pr04.md`、`pr04-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `pr04-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w39.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 8；范围内 0；范围外 0。
- 2027 叶子条目 4；大纲关联 8。
- 来源 10；来源映射 8 行。
- 真题来源 3；真题映射 2；真题覆盖 8 行。
- 术语 8；公式线索 7；taxonomy 8 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 4、BIBLIO_VERIFIED 0、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 PR04 8 个候选。
- 建立 9 类来源：2027/2013 大纲、OpenStax 期望、LibreTexts 协方差、Berkeley CLT、MIT 18.05、03A 目录、三卷真题。
- 核对期望/方差/矩/协方差/相关系数/切比雪夫/大数定律/CLT。
- 登记 PR04 跨 2027 四/五两节及极限定理未细分缺口。
- 目检 2025 Q22、2024 Q9，登记 2 道 DIRECT。

## 未完成任务

- Work B 正文、矩、三种大数定律、两种 CLT、相关系数性质未完成。
- 2019 卷未解析。

## 待审核事项

1. PR04 批次边界需在路线表确认。
2. 矩补原点/中心矩。
3. 三种大数定律分别写。
4. 两种 CLT 分别写。
5. 相关系数性质。
6. 2019 卷附件继续解析。
7. Berkeley 许可需核。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B PR04 正文 | PENDING | 矩/极限定理细分不足 |
| 2027 正式原件 | 未取得 | 只能据转载件 |
| 中文教材 | 未取得 | 仅开放教材 |
| 路线表 | 未取得 | PR04定位待确认 |

## GitHub 提交 SHA

- 内容提交：`012aa227282038429b49d67df0fb95285e6de8d3`
- 记录提交：`ee6645009830b81de985669f420d1353ed2c084e`

## 下一批任务

**W40**：PR05 数理统计（03A 14 个候选）。启动前读取 Work B/C 最新提交与交接资料。
