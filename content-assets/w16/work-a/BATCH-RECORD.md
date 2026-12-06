# W16-A 批次记录

- 批次编号：W16
- 生产者：StudyWeave Work A
- 基准提交：`ce16910433c1c93381847e1fe244bdae5fdbcb2c`
- 分支：`content/w16-a-net03-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w16.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-net03.md`、`net03-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `net03-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w16.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 20；范围内 0；范围外 0。
- 2027 叶子条目 8；大纲关联 20。
- 来源 9；来源映射 20 行。
- 真题来源 3；真题映射 1；真题覆盖 20 行。
- 术语 20；公式线索 3；taxonomy 20 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 9、BIBLIO_VERIFIED 0、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 NET03 20 个候选、8 个 2027 叶子条目。
- 建立 9 个来源：2027/2013、GitHub 第3章、RFC1122、三卷真题、目录页。
- 核对组帧/差错/流量/介质/局域网/广域网。
- 目检 2025 Q34，登记 1 道 DIRECT。

## 未完成任务

- Work B 正文、功能/HDLC/设备未完成。
- 教材正文、2027 正式原件未取得；GitHub 仅旁证。

## 待审核事项

1. 功能/设备是否补候选。
2. HDLC 是否进 2027。
3. GitHub 笔记引用范围。
4. 2024/2019 NET03 题是否遗漏。
5. 9 个来源许可。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B NET03 正文 | PENDING | 功能/HDLC 无法对齐 |
| 2027 正式原件 | 未取得 | 范围只能据转载件 |
| 教材正文 | 未取得 | 协议细节不足 |
| 官方真题答案 | 未取得 | 1 题 NOT_OFFICIAL_VERIFIED |

## GitHub 提交 SHA

- 内容提交：`4b9bd11fe5675f20a5e7d190e9339dd525ec3452`
- 记录提交：`a76114c127f992375172dcd6c21be54b87723b0e`

## 下一批任务

**W17**：NET04 网络层（03A NET04 候选；2027 四、网络层）。启动前读取 Work B/C 最新提交与交接资料。
