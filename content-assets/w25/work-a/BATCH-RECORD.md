# W25-A 批次记录

- 批次编号：W25
- 生产者：StudyWeave Work A
- 基准提交：`fe3f33022a456951cacbbc3174d301473f2f506c`
- 分支：`content/w25-a-ma05-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w25.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-ma05.md`、`ma05-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `ma05-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w25.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 7；范围内 0；范围外 0。
- 2027 叶子条目 7；大纲关联 8。
- 来源 13；来源映射 7 行。
- 真题来源 3；真题映射 1；真题覆盖 7 行。
- 术语 8；公式线索 4；taxonomy 7 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 4、BIBLIO_VERIFIED 0、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 MA05 7 个候选。
- 建立 12 类来源：2027/2013 数学一、OpenStax Calculus Vol3 6 节、03A 目录、三卷真题。
- 核对二重积分概念/直角/极坐标/换序/对称/面积体积。
- 目检 2025 Q4，登记 1 道 DIRECT。

## 未完成任务

- Work B 正文、三重积分、物理应用未完成。
- 中文教材、2027 正式原件未取得；GitHub 数学来源未纳。

## 待审核事项

1. 三重积分补候选。
2. 物理应用补质量/质心/转动惯量。
3. 对称性是否进2027。
4. 2024/2019 MA05 题。
5. OpenStax NC-SA 许可边界。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B MA05 正文 | PENDING | 三重积分缺失 |
| 2027 正式原件 | 未取得 | 只能据转载件 |
| 中文教材 | 未取得 | 仅OpenStax |
| 路线表 | 未取得 | MA05定位待确认 |

## GitHub 提交 SHA

- 内容提交：`0423bde0b76ccac73b0bf9a03223d429577a516b`
- 记录提交：`fe84d16cdfb6627c715a8e29efd4392e1cff0908`

## 下一批任务

**W26**：MA06 常微分方程（03A MA06 候选；2027 数学一 八、常微分方程）。启动前读取 Work B/C 最新提交与交接资料。
