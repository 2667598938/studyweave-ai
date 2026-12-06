# W47-A 批次记录

- 批次编号：W47
- 生产者：StudyWeave Work A
- 基准提交：`2943df9c8a5872a9f01c22527f5930becfd153a8`
- 分支：`content/w47-a-ct03-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w47.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-ct03.md`、`ct03-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `ct03-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w47.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 19；范围内 0；范围外 0。
- 2027 叶子条目 5；大纲关联 19。
- 来源 8；来源映射 19 行。
- 真题来源 3；真题映射 3；真题覆盖 19 行。
- 术语 20；公式线索 5；taxonomy 19 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 4、BIBLIO_VERIFIED 0、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 CT03 19 个候选，拆 5 组。
- 建立 8 类来源：03A目录、华信 ch3 样章、SWJTU GitHub 课件、清华社教材目录、NJU GitLab 笔记、3份公开课程期末卷。
- 核对一阶/二阶、五项动态指标、Routh 及两种特殊情况、稳态误差/型别/系数。
- 登记无官方考纲、无统考真题、高阶/特例/型别缺口。
- 目检三份课程卷，登记 3 道 DIRECT/ENRICHMENT_ONLY。

## 未完成任务

- Work B 时域分析正文、高阶主导极点、Routh 特例、稳态误差表未完成。
- 2027 控制类官方考纲与统考真题未取得。

## 待审核事项

1. 控制类官方考纲。
2. 统考真题。
3. 高阶主导极点。
4. Routh 零首项/全零行例题。
5. 系统型别与误差表。
6. 许可。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B CT03 正文 | PENDING | 考纲/真题不足 |
| 2027 控制类考纲 | 未取得 | 科目待确认 |
| 统考真题 | 未取得 | 仅课程卷 |
| 路线表 | 未取得 | CT03定位待确认 |

## GitHub 提交 SHA

- 内容提交：`22c8308000b511a20e0f7260bf96dc49de18c93d`
- 记录提交：`19ea9197a2e555a2054ed8dcf1ce77fe7298c3af`

## 下一批任务

**W48**：CT04+CT05 根轨迹与频域分析。启动前读取 Work B/C 最新提交与交接资料。
