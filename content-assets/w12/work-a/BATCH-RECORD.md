# W12-A 批次记录

- 批次编号：W12
- 生产者：StudyWeave Work A
- 基准提交：`df1c022505dc2e4b539d013bc85f91d384df4552`
- 分支：`content/w12-a-co05-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w12.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-co05.md`、`co05-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `co05-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w12.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 17；范围内 17；范围外 0。
- 2027 叶子条目 7；大纲关联 18。
- 来源 14；来源映射 17 行。
- 真题来源 3；真题映射 4；真题覆盖 17 行。
- 术语 22；公式线索 2；taxonomy 17 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 13、BIBLIO_VERIFIED 1、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 CO05 17 个候选、7 个 2027 叶子条目。
- 建立 14 个来源：2027/2013、NJU21-26、唐朔飞书目、三卷真题、目录页。
- 核对数据通路/指令周期/硬布线/微程序/异常/流水线冒险/多处理器。
- 目检 2025 Q19、2024 Q19、2019 Q17-Q18，登记 4 道 DIRECT。

## 未完成任务

- Work B 正文、数据通路图、微程序示例、流水线时空图未完成。
- 异常分类/响应、硬件多线程/向量处理器未建点。
- 唐朔飞CPU章正文、2027 正式原件未取得。

## 待审核事项

1. B05 异常 3 子点是否补候选。
2. B07 硬件多线程/向量处理器是否补候选。
3. 流水线加速比/吞吐率公式口径。
4. 超标量/动态流水线深度。
5. 14 个来源许可。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B CO05 正文 | PENDING | 数据通路/流水线图无法对齐 |
| 2027 正式原件 | 未取得 | 范围只能据转载件 |
| 唐朔飞CPU章 | 未取得 | 中文教材原文不足 |
| 官方真题答案 | 未取得 | 4 题 NOT_OFFICIAL_VERIFIED |

## GitHub 提交 SHA

- 内容提交：`85527aebf26be80437b3df0b4358d873b34bcdda`
- 记录提交：`a81b8a93904d2e072f301bf77ca1cc7dd78e56b5`

## 下一批任务

**W13**：CO06 总线与输入/输出系统（03A CO06 候选；2027 六、总线和输入/输出系统）。启动前读取 Work B/C 最新提交与交接资料。
