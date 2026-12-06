# W19-A 批次记录

- 批次编号：W19
- 生产者：StudyWeave Work A
- 基准提交：`df24d47987a46ff7763ccfc165db14a403bc0267`
- 分支：`content/w19-a-net06-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w19.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-net06.md`、`net06-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `net06-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w19.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 10；范围内 0；范围外 0。
- 2027 叶子条目 5；大纲关联 10。
- 来源 9；来源映射 10 行。
- 真题来源 3；真题映射 1；真题覆盖 10 行。
- 术语 11；公式线索 1；taxonomy 10 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 9、BIBLIO_VERIFIED 0、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 NET06 10 个候选、5 个 2027 叶子条目。
- 建立 9 个来源：2027/2013、GitHub 第6章、RFC1945、三卷真题、目录页。
- 核对应用模型/DNS/FTP/Email/HTTP。
- 目检 2024 Q40，登记 1 道 DIRECT。

## 未完成任务

- Work B 正文、Email 组成/MIME、DNS 细节未完成。
- RFC1945 已核验；教材正文、2027 正式原件未取得。

## 待审核事项

1. Email/MIME 是否补候选。
2. DNS 细节是否补候选。
3. GitHub 笔记引用范围。
4. RFC1945 与教材 HTTP 细节对照。
5. 9 个来源许可。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B NET06 正文 | PENDING | Email/DNS 无法对齐 |
| 2027 正式原件 | 未取得 | 范围只能据转载件 |
| 教材正文 | 未取得 | 协议细节不足 |
| RFC1945 | 已核验 | 待与教材对照 |

## GitHub 提交 SHA

- 内容提交：`9338ea26f9120ccddac44e01b361a88caeac8da5`
- 记录提交：`dc3b2b2a915e4a0548db8cd1380796526fb80d3f`

## 下一批任务

**W20**：DS08 树与二叉树（03A DS08 候选；2027 数据结构 树与二叉树）。启动前读取 Work B/C 最新提交与交接资料。
