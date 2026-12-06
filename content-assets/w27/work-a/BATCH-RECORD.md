# W27-A 批次记录

- 批次编号：W27
- 生产者：StudyWeave Work A
- 基准提交：`682505ae1ae8d01488e2f9f3abff5864aa29a54c`
- 分支：`content/w27-a-ma07-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w27.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-ma07.md`、`ma07-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `ma07-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w27.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 14；范围内 0；范围外 0。
- 2027 叶子条目 10；大纲关联 14。
- 来源 16；来源映射 15 行。
- 真题来源 3；真题映射 2；真题覆盖 14 行。
- 术语 14；公式线索 8；taxonomy 14 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 4、BIBLIO_VERIFIED 0、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 MA07 14 个候选。
- 建立 16 类来源：2027/2013 大纲、OpenStax Calculus Vol3 9 节、GitHub 精讲、03A 目录、三卷真题。
- 核对向量/数量积/向量积/混合积/平面/直线/夹角距离/曲面/曲线。
- 目检 2024 Q5、2025 Q6，登记 2 道 DIRECT。

## 未完成任务

- Work B 正文、方向余弦、二次曲面细节未完成。
- K11-K14 跨章归属待目录拍板；2019 卷未解析。

## 待审核事项

1. K11-K14 是否迁出 MA07。
2. 方向数与方向余弦补候选。
3. 二次曲面补柱面/旋转面例题。
4. 2019 卷附件继续解析。
5. OpenStax NC-SA 许可边界。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B MA07 正文 | PENDING | 二次曲面细节不足 |
| 2027 正式原件 | 未取得 | 只能据转载件 |
| 中文教材 | 未取得 | 仅OpenStax |
| 路线表 | 未取得 | MA07定位待确认 |

## GitHub 提交 SHA

- 内容提交：`5fd0d1a6c9a3c34d43a53b4f591a06f1d30d6e7e`
- 记录提交：`4f7306c4b5032ff2ebcd8bfda7ce67d989099a71`

## 下一批任务

**W28**：MA08 无穷级数（03A 候选）。启动前读取 Work B/C 最新提交与交接资料。
