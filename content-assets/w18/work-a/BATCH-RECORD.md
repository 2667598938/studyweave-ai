# W18-A 批次记录

- 批次编号：W18
- 生产者：StudyWeave Work A
- 基准提交：`58c672000eba49f8b20d3cc4ec662c5b9973c998`
- 分支：`content/w18-a-net05-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w18.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-net05.md`、`net05-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `net05-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w18.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 14；范围内 0；范围外 0。
- 2027 叶子条目 3；大纲关联 14。
- 来源 9；来源映射 14 行。
- 真题来源 3；真题映射 3；真题覆盖 14 行。
- 术语 17；公式线索 2；taxonomy 14 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 9、BIBLIO_VERIFIED 0、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 NET05 14 个候选、3 个 2027 叶子条目。
- 建立 9 个来源：2027/2013、GitHub 第5章、RFC1122、三卷真题、目录页。
- 核对端口/UDP/TCP 连接/可靠/流量/拥塞。
- 目检 2025 Q38、2024 Q38/Q39，登记 3 道 DIRECT。

## 未完成任务

- Work B 正文、传输层功能、UDP 拆分未完成。
- 教材正文、2027 正式原件未取得；GitHub 仅旁证。

## 待审核事项

1. 传输层功能/连接服务补候选。
2. UDP 数据报/校验拆分。
3. GitHub 笔记引用范围。
4. 2019 NET05 题是否遗漏。
5. 9 个来源许可。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B NET05 正文 | PENDING | 功能/UDP 无法对齐 |
| 2027 正式原件 | 未取得 | 范围只能据转载件 |
| 教材正文 | 未取得 | 拥塞控制细节不足 |
| 官方真题答案 | 未取得 | 3 题 NOT_OFFICIAL_VERIFIED |

## GitHub 提交 SHA

- 内容提交：`fd5d5ee8431b2a34c9d2c897b251b533a7aee6b9`
- 记录提交：`6e65afccbac3253e36d52fe37738be5e62774d84`

## 下一批任务

**W19**：NET06 应用层（03A NET06 候选；2027 六、应用层）。启动前读取 Work B/C 最新提交与交接资料。
