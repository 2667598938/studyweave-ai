# W14-A 批次记录

- 批次编号：W14
- 生产者：StudyWeave Work A
- 基准提交：`1239508fe231710e387afacc6489f2e635011a2e`
- 分支：`content/w14-a-net01-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w14.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-net01.md`、`net01-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `net01-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w14.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 9；范围内 9；范围外 0。
- 2027 叶子条目 6；大纲关联 9。
- 来源 9；来源映射 10 行。
- 真题来源 3；真题映射 1；真题覆盖 9 行。
- 术语 17；公式线索 2；taxonomy 9 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 9、BIBLIO_VERIFIED 0、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 NET01 9 个候选、6 个 2027 叶子条目。
- 建立 9 个来源：2027/2013、GitHub 网络笔记（Apache-2.0）、RFC1122、三卷真题、目录页。
- 核对分类/性能指标/时延/交换/OSI/TCP-IP/协议服务接口。
- 目检 2025 Q33，登记 1 道 DIRECT。

## 未完成任务

- Work B 正文、定义/组成/功能、封装/解封装未完成。
- 教材正文、2027 正式原件未取得；GitHub 笔记仅旁证。

## 待审核事项

1. B01 定义/组成/功能是否补候选。
2. 封装/解封装是否进 2027。
3. GitHub 笔记引用范围。
4. 2024/2019 NET01 题是否遗漏。
5. 9 个来源许可。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B NET01 正文 | PENDING | 定义/封装无法对齐 |
| 2027 正式原件 | 未取得 | 范围只能据转载件 |
| 教材正文 | 未取得 | 性能/分层原文不足 |
| 官方真题答案 | 未取得 | 1 题 NOT_OFFICIAL_VERIFIED |

## GitHub 提交 SHA

- 内容提交：`bb111ea840b9ed45c39fda039c5d1aaf7b01e26f`
- 记录提交：`fc5dcc6d64a04a8d7e083e28b9a8cd87e8c0c66a`

## 下一批任务

**W15**：NET02 物理层（03A NET02 候选；2027 二、物理层）。启动前读取 Work B/C 最新提交与交接资料。
