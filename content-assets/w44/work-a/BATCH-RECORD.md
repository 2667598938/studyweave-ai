# W44-A 批次记录

- 批次编号：W44
- 生产者：StudyWeave Work A
- 基准提交：`43a851ae27d8a51c3b27451ecf3a48090e97c7b0`
- 分支：`content/w44-a-en04-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w44.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-en04.md`、`en04-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `en04-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w44.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 16；范围内 0；范围外 0。
- 2027 叶子条目 3；大纲关联 16。
- 来源 8；来源映射 16 行。
- 真题来源 3；真题映射 3；真题覆盖 16 行。
- 术语 16；公式线索 3；taxonomy 16 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 1、BIBLIO_VERIFIED 1、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 EN04 16 个候选。
- 建立 8 类来源：2013 官方大纲、2027 官方书页、剑桥写作/连接词、03A 目录、2025/2024/2023 英语一真题。
- 核对完形衔接/辨析/语法/逻辑/搭配/语境、应用文/书信/通知/语域、段落/论证/连接/纠错/准确/评分。
- 登记 2027 评分标准、通知格式、论证教材缺口。
- 目检三卷完形/写作，登记 3 道 DIRECT。

## 未完成任务

- Work B 完形与写作正文、通知格式、论证、评分维度未完成。
- 2027 大纲全文/评分标准未取得。

## 待审核事项

1. 2027 写作评分标准。
2. 通知/备忘录格式。
3. 论证逻辑教材。
4. 语篇衔接专节。
5. 真题写作评分。
6. 剑桥参考许可。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B EN04 正文 | PENDING | 评分/格式不足 |
| 2027 英语一大纲全文 | 未取得 | 仅书页 |
| 剑桥写作参考 | 版权材料 | 仅引用 |
| 路线表 | 未取得 | EN04定位待确认 |

## GitHub 提交 SHA

- 内容提交：`3d46b7ec8ab8aeaf2748b1ba8fa9612f9f114205`
- 记录提交：`4f2a11c81a6275dcfae0ab0098be7276f90d0b7f`

## 下一批任务

**W45**：EN05+EN06 英语一/二专项。启动前读取 Work B/C 最新提交与交接资料。
