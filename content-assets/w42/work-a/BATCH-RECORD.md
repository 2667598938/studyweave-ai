# W42-A 批次记录

- 批次编号：W42
- 生产者：StudyWeave Work A
- 基准提交：`09ea47f0f9e22337dd85a9b7ecfee1b7f47c8d6b`
- 分支：`content/w42-a-en02-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w42.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-en02.md`、`en02-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `en02-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w42.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 25；范围内 0；范围外 0。
- 2027 叶子条目 6；大纲关联 25。
- 来源 19；来源映射 25 行。
- 真题来源 3；真题映射 3；真题覆盖 25 行。
- 术语 23；公式线索 6；taxonomy 25 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 1、BIBLIO_VERIFIED 1、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 EN02 25 个候选。
- 建立 18 类来源：2013 官方大纲、2027 官方书页、剑桥 13 个语法页、03A 目录、2025/2024/2023 英语一真题。
- 核对句子骨架/谓语/三大从句/非谓语/特殊结构/比较并列指代修饰。
- 登记大纲未单列、时态/虚拟/非谓语专节缺口。
- 目检三卷 Part C，登记 3 道 DIRECT。

## 未完成任务

- Work B 语法正文、时态/虚拟/非谓语专节、插入与同位区分未完成。
- 2027 大纲全文未取得。

## 待审核事项

1. 25 个候选是否过细。
2. 时态/虚拟补专节。
3. 非谓语补专节。
4. 插入/同位区分。
5. 中文语法教材。
6. 剑桥参考许可。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B EN02 语法正文 | PENDING | 专节不足 |
| 2027 英语一大纲全文 | 未取得 | 仅书页 |
| 剑桥语法参考 | 版权材料 | 仅引用 |
| 路线表 | 未取得 | EN02定位待确认 |

## GitHub 提交 SHA

- 内容提交：`bda0338e77587f78c487a5355c59532270d25cb4`
- 记录提交：`9cabbfda479fb3e6e36f48860452c14e20a3fb99`

## 下一批任务

**W43**：EN03 阅读。启动前读取 Work B/C 最新提交与交接资料。
