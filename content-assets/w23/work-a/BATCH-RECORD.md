# W23-A 批次记录

- 批次编号：W23
- 生产者：StudyWeave Work A
- 基准提交：`f66fdfc9dec6885441bac051d978986c0ea6c757`
- 分支：`content/w23-a-ma03-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w23.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-ma03.md`、`ma03-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `ma03-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w23.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 20；范围内 0；范围外 0。
- 2027 叶子条目 13；大纲关联 20。
- 来源 18；来源映射 20 行。
- 真题来源 3；真题映射 1；真题覆盖 20 行。
- 术语 14；公式线索 8；taxonomy 20 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 4、BIBLIO_VERIFIED 0、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 MA03 20 个候选、13 个 2027 叶子。
- 建立 17 类来源：2027/2013 数学一、OpenStax Calculus 11 节、03A 目录、三卷真题。
- 核对原函数/换元/分部/定积分/应用。
- 目检 2025 Q17，登记 1 道 DIRECT。

## 未完成任务

- Work B 正文、简单无理/弧长/侧面积/反常判别未完成。
- 中文教材、2027 正式原件未取得；GitHub 数学来源未纳。

## 待审核事项

1. 简单无理/弧长/侧面积补全。
2. 反常收敛判别法补全。
3. 2024/2019 MA03 题。
4. OpenStax NC-SA 许可边界。
5. 17 类来源许可。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B MA03 正文 | PENDING | 无理/弧长不足 |
| 2027 正式原件 | 未取得 | 只能据转载件 |
| 中文教材 | 未取得 | 仅OpenStax |
| 路线表 | 未取得 | MA03定位待确认 |

## GitHub 提交 SHA

- 内容提交：`d08d47a7f8bd6fab4da664e2b8a3847f42768497`
- 记录提交：`bf0667cc44077995ddabcb1bdcfed986ab506366`

## 下一批任务

**W24**：MA04 多元函数微分学（03A MA04 候选；2027 数学一 四、向量代数与空间解析几何 / 五、多元函数微分学）。启动前读取 Work B/C 最新提交与交接资料。
