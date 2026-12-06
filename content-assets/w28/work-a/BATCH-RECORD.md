# W28-A 批次记录

- 批次编号：W28
- 生产者：StudyWeave Work A
- 基准提交：`6f1abc207da1acec175842daba93942db1757529`
- 分支：`content/w28-a-ma08-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w28.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-ma08.md`、`ma08-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `ma08-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w28.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 14；范围内 0；范围外 0。
- 2027 叶子条目 10；大纲关联 14。
- 来源 17；来源映射 14 行。
- 真题来源 3；真题映射 2；真题覆盖 14 行。
- 术语 14；公式线索 8；taxonomy 14 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 4、BIBLIO_VERIFIED 0、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 MA08 14 个候选。
- 建立 17 类来源：2027/2013 大纲、OpenStax Calculus Vol3 10 节、GitHub 精讲、03A 目录、三卷真题。
- 核对三重积分/柱球坐标/两类曲线/Green/路径/两类曲面/Gauss/Stokes/散度旋度。
- 目检 2025 Q20、2024 Q20，登记 2 道 DIRECT。

## 未完成任务

- Work B 正文、两类积分关系、曲线曲面应用未完成。
- 2019 卷未解析；中文教材未取得。

## 待审核事项

1. 两类曲线/曲面关系补公式。
2. 应用补质量/质心/转动惯量。
3. 三重积分与W25边界。
4. 2019 卷附件继续解析。
5. OpenStax NC-SA 许可边界。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B MA08 正文 | PENDING | 关系/应用不足 |
| W25 三重积分 | PENDING | 本批只登记来源 |
| 2027 正式原件 | 未取得 | 只能据转载件 |
| 路线表 | 未取得 | MA08定位待确认 |

## GitHub 提交 SHA

- 内容提交：`e9b3f12037d93c07ea084110ac39d20be22524be`
- 记录提交：`fb640e343aac87b82a2c6ef9f238a9e253629187`

## 下一批任务

**W29**：MA09 数一无穷级数（03A 13 个候选）。启动前读取 Work B/C 最新提交与交接资料。
