# W29-A 批次记录

- 批次编号：W29
- 生产者：StudyWeave Work A
- 基准提交：`9a4bf2b2e6b8c4563b227ba151adbaf74b1bc3ce`
- 分支：`content/w29-a-ma09-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w29.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-ma09.md`、`ma09-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `ma09-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w29.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 13；范围内 0；范围外 0。
- 2027 叶子条目 6；大纲关联 13。
- 来源 18；来源映射 13 行。
- 真题来源 3；真题映射 3；真题覆盖 13 行。
- 术语 13；公式线索 8；taxonomy 13 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 4、BIBLIO_VERIFIED 0、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 MA09 13 个候选。
- 建立 19 类来源：2027/2013 大纲、OpenStax Calculus Vol2 10 节、LibreTexts/Trench Fourier、GitHub 精讲、03A 目录、三卷真题。
- 核对常数项/正项/交错/绝对/幂级数/Taylor/Fourier。
- 目检 2025 Q2、2024 Q3/Q13，登记 3 道 DIRECT。

## 未完成任务

- Work B 正文、Dirichlet 定理、半区间展开、函数项级数未完成。
- 2019 卷未解析；中文教材未取得。

## 待审核事项

1. Dirichlet 定理补正文。
2. [0,l] 正弦/余弦级数补候选。
3. 函数项级数收敛域补候选。
4. 2019 卷附件继续解析。
5. OpenStax/LibreTexts NC-SA 许可边界。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B MA09 正文 | PENDING | Dirichlet/半区间缺失 |
| 2027 正式原件 | 未取得 | 只能据转载件 |
| 中文教材 | 未取得 | 仅OpenStax/LibreTexts |
| 路线表 | 未取得 | MA09定位待确认 |

## GitHub 提交 SHA

- 内容提交：`1e2785b29a028b84acfca282df1e7ce892791804`
- 记录提交：`93c9a61a891d17919aadfff2dfbb566fed7741a1`

## 下一批任务

**W30**：LA01 行列式（03A 7 个候选）。启动前读取 Work B/C 最新提交与交接资料。
