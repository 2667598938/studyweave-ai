# W46-A 批次记录

- 批次编号：W46
- 生产者：StudyWeave Work A
- 基准提交：`07623d3241afaccd45d70f387595c68e693be5c3`
- 分支：`content/w46-a-ct01-02-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w46.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-ct01+ct02.md`、`ct01+ct02-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `ct01+ct02-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w46.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 20；范围内 0；范围外 0。
- 2027 叶子条目 7；大纲关联 20。
- 来源 12；来源映射 20 行。
- 真题来源 3；真题映射 3；真题覆盖 20 行。
- 术语 20；公式线索 5；taxonomy 20 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 6、BIBLIO_VERIFIED 0、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 CT01 7 + CT02 13 共 20 个候选。
- 建立 8 类来源：03A目录、JUST ch1/ch2 课件、TUP样章、Gongkong ch2、SCUT GitHub Pages ch2、NJU GitLab 控制笔记、Åström & Murray 开放教材、Wikipedia 梅森公式。
- 核对基本控制方式、分类/性能、信号/反馈、微分方程建模、拉氏变换、传递函数/零极点、典型环节、方框图、信号流图/梅森、闭环/扰动。
- 明确登记：无2027控制类官方考纲；仅有3份公开课程期末卷，无统考真题。
- 目检 ch1/ch2 课件与样章，登记 20 条来源映射。

## 未完成任务

- Work B 控制类正文、信号流/反馈符号、零极点、闭环/扰动通道未完成。
- 2027 控制类官方考纲与统考真题未取得。

## 待审核事项

1. 确认控制类考试科目与官方考纲。
2. 统考真题。
3. 信号流/反馈符号专节。
4. 零极点/典型环节定义。
5. 闭环/扰动推导。
6. 许可。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B CT01/CT02 正文 | PENDING | 无考纲/真题 |
| 2027 控制类考纲 | 未取得 | 科目待确认 |
| 统考真题 | 未取得 | 仅课程期末卷 |
| 路线表 | 未取得 | 合并待确认 |

## GitHub 提交 SHA

- 内容提交：`4cf08ad454362d5f888cc9aeed2033bd5ca06f57`
- 记录提交：`a997fb90b853177665782ef5744aac7c2fca9b80`

## 下一批任务

**W47**：CT03 时域分析。启动前读取 Work B/C 最新提交与交接资料。
