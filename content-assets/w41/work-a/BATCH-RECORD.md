# W41-A 批次记录

- 批次编号：W41
- 生产者：StudyWeave Work A
- 基准提交：`a8fc739db8ee3a678177f72b4ff6b9d73439551e`
- 分支：`content/w41-a-en01-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w41.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-en01.md`、`en01-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `en01-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w41.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 12；范围内 0；范围外 0。
- 2027 叶子条目 3；大纲关联 12。
- 来源 10；来源映射 12 行。
- 真题来源 3；真题映射 3；真题覆盖 12 行。
- 术语 12；公式线索 4；taxonomy 12 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 1、BIBLIO_VERIFIED 1、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 EN01 12 个候选（11 考试 + 1 任务）。
- 建立 10 类来源：2013 官方大纲、2027 官方书页、剑桥构词/词义/搭配/短语动词、03A 目录、2025/2024/2023 英语一真题。
- 核对词根词缀/词性/多义/熟词生义/同义/反义/搭配/短语动词/语境/学术词/拼写。
- 登记 2027 全文与词汇附录缺口、任务条目属性。
- 目检三卷 Section I，登记 3 道 DIRECT（块题）。

## 未完成任务

- Work B 词表、词义辨析、反义、学术词表未完成。
- 2027 词汇附录未取得。

## 待审核事项

1. 2027 词汇附录增删词。
2. 反义词补来源。
3. 学术词表 AWL 接入。
4. 熟词生义语料。
5. 剑桥参考书许可。
6. 2013 与 2027 词汇表逐词差异（待全文）。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B EN01 词表 | PENDING | 2027附录缺失 |
| 2027 英语一大纲全文 | 未取得 | 仅书页 |
| 剑桥语法参考 | 版权材料 | 仅引用 |
| 路线表 | 未取得 | EN01定位待确认 |

## GitHub 提交 SHA

- 内容提交：`40874421b1e44969e04fbb1884f64ccb4c780a9b`
- 记录提交：`bc62c521f52a8579dcf25553b28db04e6a7a233e`

## 下一批任务

**W42**：EN02 语法与长难句。启动前读取 Work B/C 最新提交与交接资料。
