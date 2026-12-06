# W24-A 批次记录

- 批次编号：W24
- 生产者：StudyWeave Work A
- 基准提交：`5b764b943425c5d1487c72feca6145bf85c50898`
- 分支：`content/w24-a-ma04-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w24.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-ma04.md`、`ma04-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `ma04-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w24.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 13；范围内 0；范围外 0。
- 2027 叶子条目 8；大纲关联 13。
- 来源 15；来源映射 13 行。
- 真题来源 3；真题映射 1；真题覆盖 13 行。
- 术语 14；公式线索 6；taxonomy 13 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 4、BIBLIO_VERIFIED 0、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 MA04 13 个候选、8 个 2027 叶子。
- 建立 17 类来源：2027/2013 数学一、OpenStax Calculus Vol3 8 节、03A 目录、三卷真题。
- 核对概念/极限/偏导/全微分/复合/隐/极值/条件极值。
- 目检 2025 Q18，登记 1 道 DIRECT。

## 未完成任务

- Work B 正文、方向导数/梯度、切线切平面、二元泰勒未完成。
- 中文教材、2027 正式原件未取得；GitHub 数学来源未纳。

## 待审核事项

1. 方向导数/梯度补候选。
2. 切线切平面/法线补候选。
3. 二元二阶泰勒补候选。
4. 2024/2019 MA04 题。
5. OpenStax NC-SA 许可边界。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B MA04 正文 | PENDING | 三个NO_CANDIDATE |
| 2027 正式原件 | 未取得 | 只能据转载件 |
| 中文教材 | 未取得 | 仅OpenStax |
| 路线表 | 未取得 | MA04定位待确认 |

## GitHub 提交 SHA

- 内容提交：`7c807017fcb84bfe43995653faad6c4c1bd83b3d`
- 记录提交：`aad628a17ee603448851bbac9785f9062f0647bc`

## 下一批任务

**W25**：MA05 重积分公共（03A MA05 候选；2027 数学一 六、多元函数积分学 重积分部分）。启动前读取 Work B/C 最新提交与交接资料。
